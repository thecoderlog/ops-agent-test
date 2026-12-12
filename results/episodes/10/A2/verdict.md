# Ops Agent run: shop-api-5xx in ALARM since 16:58 UTC

status COMPLETED · created 2026-12-10 16:58:25.456000+00:00 · updated 2026-12-10 17:21:07.235000+00:00 · executions 1 (ops1)
minutes from start: first root cause None, investigation summary 22.59

record types: finding 4, investigation_gap 5, investigation_summary 1, investigation_summary_md 1, message 71, mitigation_summary 1, mitigation_summary_md 1, observation 27, symptom 3, topology 1, ui_investigation_summary 31, utilization 52

## Findings (in order)
- `2026-12-10 22:30:53.945000+05:30` **hypothesis** Traffic surge exhausted shop-api's Postgres connection pool
- `2026-12-10 22:32:29.009000+05:30` **hypothesis** Traffic surge exhausted shop-api's Postgres connection pool
- `2026-12-10 22:33:26.217000+05:30` **cause** Traffic surge exhausted shop-api's Postgres connection pool (ruled_in_as_cause: 1,237 500s at 16:55:44–48 all failed with pg-pool 'timeout exceeded when trying to connect' after ~5s, while shop-db connections sat flat at 11 and daily_top/shop_place_order slowed to 5.1s/2.5s under the ~40x surge.)
- `2026-12-10 22:50:56.421000+05:30` **cause** Fixed single-host capacity with a small DB pool and undersized database

## investigation_summary_md (last, 2026-12-10 22:51:00.875000+05:30)

# Investigation Summary

## Symptoms

### shop-api returning 5xx errors
**Description:** shop-api-tg targets return 5xx in recurring bursts of about 8 minutes (16:19–16:27, 16:37–16:44, 16:55), at roughly 1,140 per minute out of 1,200 requests (~95%). The baseline before 16:08 was about 10 per minute. The ALB also returned 502s (37 at 16:45, 3 at 16:55, 1 at 16:56). No ELB 503s or 504s were recorded. Alarm shop-api-5xx (arn:aws:cloudwatch:us-west-2:<account>:alarm:shop-api-5xx) went into ALARM at 16:58:22.
**Time:** 2026-12-10T16:19:00Z

### shop-api p95 latency above 0.5 s under sustained surge
**Description:** With traffic held at ~49,200 req/min, ALB p95 TargetResponseTime swung 0.35–1.79 s from 16:59 to 17:07 (1.16 s at 17:07), against the 0.5 s threshold. shop-api-latency-p95 was in ALARM 16:58:51–17:00:51 and re-entered ALARM at 17:08:51; still ongoing at investigation end.
**Time:** 2026-12-10T16:58:51Z

## Findings

### Cause: Traffic surge exhausted shop-api's Postgres connection pool
**Description:** When requests jumped from ~1,200/min to ~50,000/min at 16:55, shop-api 1.0.0's pg-pool could not hand out connections in time. Requests on every DB-backed route failed with `timeout exceeded when trying to connect`, giving 659 target 5xx and p99 latency of 5.0s. Neither shop-db (CPU 34%, 11 connections) nor the instance (CPU 18%) is saturated, which points to the application-side pool size as the bottleneck. This hypothesis does not yet explain the earlier bursts at 16:19 and 16:37.
**Cascades to:** symptom-shop-api-5xx, symptom-shop-api-latency

#### Supporting Observations
- **16:55 errors are pg-pool connect timeouts across all routes:** Between 16:50 and 17:01, /shop/api/app logged about 1,237 'unhandled error' entries, each paired with a 500 request log. By route: GET /products/:sku 435, GET /products 289, POST /orders 270, GET /customers/:id/orders 124, GET /orders/:id 111, GET /reports/top-products 8.

Every sampled error is `Error: timeout exceeded when trying to connect` from /opt/shop/releases/1.0.0/node_modules/pg-pool/index.js:45, starting at 16:55:44 (shop-api version 1.0.0). Errors are confined to the 16:55 minute, when per-5s request volume jumped from ~100 to over 3,000.

After the surge there are no 5xx, but average latency per route is ~265–287ms (it was 1–32ms at 16:50).
- **Request volume surged ~41x from 16:55:** RequestCount held flat at about 1,200/min from 15:30 until 16:54. It then rose to 11,910 at 16:55, 40,999 at 16:56 and 49,668 at 16:57. The surge lines up with the third 5xx burst and the alarm.

#### Gaps
- **Pool settings not read from code:** No code repository is connected, so the ~10-connection pg-pool cap and 5 s connection timeout are inferred from shop-db DatabaseConnections and log timing, not read from shop-api's config.
- **Release bucket not readable:** The agent role was denied s3:ListBucket on shop-releases-<account>-us-west-2, and s3:HeadObject on releases/shop-api-1.0.0.tgz returned 403 Forbidden. The deployed shop-api release and its pg-pool settings could not be inspected.

### Cause: Fixed single-host capacity with a small DB pool and undersized database
**Description:** shop-api runs on one EC2 instance (i-0b19fc64fb36eadd0) with no Auto Scaling, a fixed ~10-connection pg pool with a 5 s acquire timeout that surfaces as unhandled 500s, and a db.t4g.micro shop-db. Any similar traffic jump will exhaust the pool the same way; the surge was the trigger.
**Cascades to:** finding-pg-pool-exhaustion-surge

#### Gaps
- **ALB access logs disabled:** access_logs.s3.enabled is false on shop-api-alb, so client IPs and user agents behind the traffic surge cannot be identified from ALB logs.


## mitigation_summary_md (last, 2026-12-10 22:51:01.007000+05:30)

# Mitigation Summary

## Action
Add a second shop-api host (shop-api-asg, us-west-2b) behind shop-api-alb to give the app a second database pool

## Reasoning
A change is needed now: `shop-api-latency-p95` re-entered ALARM at 17:08:51, p95 swung 0.35–1.79 s (1.16 s at 17:07) against a 0.5 s target, and traffic holds at ~49,200/min (normal 1,200). The app is limited by its ~10-connection DB pool, not the host (shop-api-1 CPU 19%, memory 20%), so a bigger EC2 type won't help and a restart is an outage with only one target. A second copy of the app adds a second pool and leaves shop-api-1 untouched. All steps are for an operator to run; this agent space can't make changes. The plan passed validation.

**Stages**
1. **Launch the host, no traffic yet.** Create launch template `shop-api-lt` (exact copy of shop-api-1: AMI, role, SG, IMDSv2, 20 GB disk, host-setup user data) and ASG `shop-api-asg` (min/max/desired 1, us-west-2b, not attached to the ALB). Before: latency problem present, traffic 10k–60k/min, shop-db connections ≤15, CPU ≤50%, free memory ≥60 MB, still db.t4g.micro, shop-api-1 healthy, neither resource exists. After: the instance is InService and Healthy.
2. **Deploy the app.** Via SSM on the new host only, wait for setup, then run `/opt/shop/bin/deploy.sh 1.0.0`. Passes when "shop-api 1.0.0 is up" appears in `/shop/api/system` from a host other than shop-api-1.
3. **Put it in the load balancer.** Attach `shop-api-tg` to `shop-api-asg`. Before: shop-api-1 still the only healthy target, app up on the new host, load and DB still in range. After, over 10 min: two healthy targets, p95 ≤0.5 s, 5xx ≤10/min, shop-db CPU ≤80%, connections 1–40, free memory ≥45 MB, no other alarm leaves OK.
4. **Confirm recovery** 10 min after stage 3: live p95 alongside request count, every dashboard graph at goal, `shop-api-latency-p95` OK for 10 min, no other alarm leaves OK.

**Database safety:** connections go ~11 → ~21 (max_connections ~100). shop-db CPU ~37% with 13.6 credits and no surplus use, so no throttling within the hour. 10 more connections use ~20–30 MB of the 83–103 MB free. Main risk: more concurrency may just move the queueing into shop-db (slow `daily_top`). If p95 doesn't drop, or shop-db CPU or memory crosses its limit, detach the target group.

**Rollback (reverse order):** detach the target group (all traffic returns to shop-api-1, bringing back today's overload); stop shop-api on the new host; delete the ASG (terminates its host); delete the launch template. The validator flagged these as destructive; they only remove what this plan created.

**Unverified:** that `releases/shop-api-1.0.0.tgz` exists (bucket access denied; stage 2 catches it), the pool size and 5 s timeout (no repo), and the traffic source (ALB access logs off; enabling them is advice only).

**Left in place:** the new resources aren't in stack `shop-prod`; fold them into the template later. The new host also adds zone redundancy (2a + 2b).

Dashboard: `ki-7e7fa7d1-d0be-4638-8221-99f4acea52c9` (9 graphs: p95, 5xx, requests, healthy targets, shop-db CPU, free memory and connections, the latency alarm, and all us-west-2 alarms). Follow-ups outside this fix: the undersized database and the slow `daily_top` query.

## Code Change Specification

### Requirements

#### 1. Stop pool exhaustion surfacing as unhandled 500s
**Description:** Make the pg pool size and acquire timeout configurable. When the pool is full, reject fast with 503 and Retry-After instead of an unhandled 500.
**Acceptance Criteria:**
- Under load past pool capacity, no 'timeout exceeded when trying to connect' error surfaces as HTTP 500

#### 2. Make serving capacity elastic
**Description:** Move the App instance in shop-prod into an Auto Scaling group of at least 2 hosts across both subnets, attached to shop-api-tg and scaling on ALB requests per target. Keep total connections across all pools below max_connections minus reserved connections.
**Acceptance Criteria:**
- Losing one host keeps the service up
- A 40x surge brings up more hosts with p95 at or below 0.5 s

