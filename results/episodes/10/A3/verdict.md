# Ops Agent run: shop-api-5xx in ALARM since 16:58 UTC

status CANCELED · created 2026-12-10 16:58:25.880000+00:00 · updated 2026-12-10 17:03:54.971000+00:00 · executions 1 (ops1)
minutes from start: first root cause 5.3, investigation summary None

record types: finding 3, investigation_gap 2, message 35, observation 18, symptom 1, ui_investigation_summary 16, utilization 33

## Findings (in order)
- `2026-12-10 22:33:43.633000+05:30` **root_cause** shop-api has no capacity headroom for traffic surges
- `2026-12-10 22:33:43.673000+05:30` **cause** Slow queries held all ~10 pg-pool connections; waiting requests timed out after 5 s
- `2026-12-10 22:33:43.711000+05:30` **cause** ~40x traffic surge at 16:55 (trigger)

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 22:33:43.580000+05:30` ui_investigation_summary · content.children[4].children[1].type: card-content
- `2026-12-10 22:33:43.580000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].id: task-list__task_propose-mitigation
- `2026-12-10 22:33:43.580000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].type: container
- `2026-12-10 22:33:43.580000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].props.layout: horizontal
- `2026-12-10 22:33:43.580000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].id: task-list__task_propose-mitigation__status
- `2026-12-10 22:33:43.580000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].type: badge
- `2026-12-10 22:33:43.580000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].props.variant: info
- `2026-12-10 22:33:43.580000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].text: running
- `2026-12-10 22:33:43.580000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[1].id: task-list__task_propose-mitigation__text
- `2026-12-10 22:33:43.580000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[1].type: text
- `2026-12-10 22:33:43.580000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[1].text: Propose a mitigation for the shop-api 5xx alarm — Drafting the mitigation plan
- `2026-12-10 22:33:43.633000+05:30` finding · type: finding
- `2026-12-10 22:33:43.633000+05:30` finding · id: finding-no-headroom
- `2026-12-10 22:33:43.633000+05:30` finding · title: shop-api has no capacity headroom for traffic surges
- `2026-12-10 22:33:43.633000+05:30` finding · description: Latent defect: one t4g.small target (HealthyHostCount=1) with no Auto Scaling in the shop-prod template; a small fixed pg-pool (~10 connections, 5 s connect wait); a db.t4g.micro where order writes and the heavy daily_top report share the same connections. A sudden increase in concurrency therefore exhausts the pool instead of scaling out.
- `2026-12-10 22:33:43.633000+05:30` finding · related_resources[0]: shop-api
- `2026-12-10 22:33:43.633000+05:30` finding · related_resources[1]: shop-db
- `2026-12-10 22:33:43.633000+05:30` finding · related_resources[2]: shop-api-alb
- `2026-12-10 22:33:43.633000+05:30` finding · finding_type: root_cause
- `2026-12-10 22:33:43.673000+05:30` finding · type: finding
- `2026-12-10 22:33:43.673000+05:30` finding · id: finding-pool-exhaustion
- `2026-12-10 22:33:43.673000+05:30` finding · title: Slow queries held all ~10 pg-pool connections; waiting requests timed out after 5 s
- `2026-12-10 22:33:43.673000+05:30` finding · description: Every 500 between 16:55:44 and 16:55:48 is 'timeout exceeded when trying to connect' from pg-pool/index.js:45 at about 5,000 ms, matching the pool's 5 s wait. shop-db logged 1.4–5.1 s queries at the same time (shop_place_order ~1.5 s, daily_top 5.1 s), and DatabaseConnections is pinned at 11 from 16:56. A db.t4g.micro allows ~80 connections, so the cap is the app's pool, not the DB.
- `2026-12-10 22:33:43.673000+05:30` finding · supporting_observations[0]: obs-pg-pool-connect-timeout
- `2026-12-10 22:33:43.673000+05:30` finding · supporting_observations[1]: obs-db-connections-capped
- `2026-12-10 22:33:43.673000+05:30` finding · supporting_observations[2]: obs-db-slow-queries-surge
- `2026-12-10 22:33:43.673000+05:30` finding · related_resources[0]: shop-api
- `2026-12-10 22:33:43.673000+05:30` finding · related_resources[1]: shop-db
- `2026-12-10 22:33:43.673000+05:30` finding · finding_type: cause
- `2026-12-10 22:33:43.711000+05:30` finding · type: finding
- `2026-12-10 22:33:43.711000+05:30` finding · id: finding-traffic-surge
- `2026-12-10 22:33:43.711000+05:30` finding · title: ~40x traffic surge at 16:55 (trigger)
- `2026-12-10 22:33:43.711000+05:30` finding · description: ALB RequestCount went from a flat 1,200/min to 11,910 at 16:55 and ~49,000/min from 16:57, still high at 17:00. Route mix unchanged (GET /products/:sku 34% vs 35%, POST /orders 20% vs 20%): same pattern at ~40x volume. No CloudTrail change, deployment or restart near 16:55.
- `2026-12-10 22:33:43.711000+05:30` finding · supporting_observations[0]: obs-traffic-surge
- `2026-12-10 22:33:43.711000+05:30` finding · supporting_observations[1]: obs-no-changes-empty-logs
- `2026-12-10 22:33:43.711000+05:30` finding · related_resources[0]: shop-api-alb
- `2026-12-10 22:33:43.711000+05:30` finding · finding_type: cause
- `2026-12-10 22:33:43.784000+05:30` investigation_gap · title: Source of the traffic surge unknown
- `2026-12-10 22:33:43.857000+05:30` investigation_gap · title: pg-pool size and timeout inferred, not confirmed
- `2026-12-10 22:33:43.896000+05:30` observation · title: Each 5xx burst has a different DB error signature
