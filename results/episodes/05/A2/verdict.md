# Ops Agent run: shop-api-5xx in ALARM since 13:55 UTC

status CANCELED · created 2026-12-10 13:55:29.659000+00:00 · updated 2026-12-10 14:00:51.258000+00:00 · executions 1 (ops1)
minutes from start: first root cause 4.13, investigation summary None

record types: finding 8, investigation_gap 1, message 33, observation 15, symptom 3, topology 1, ui_investigation_summary 17, utilization 30

## Findings (in order)
- `2026-12-10 19:26:59.698000+05:30` **hypothesis** Dropping index orders_customer_recent_idx at 13:52 degraded shop-api
- `2026-12-10 19:27:41.317000+05:30` **hypothesis** Dropping index orders_customer_recent_idx at 13:52 degraded shop-api
- `2026-12-10 19:28:05.205000+05:30` **hypothesis** Dropping index orders_customer_recent_idx at 13:52 degraded shop-api
- `2026-12-10 19:28:28.876000+05:30` **hypothesis** Dropping index orders_customer_recent_idx at 13:52 degraded shop-api
- `2026-12-10 19:29:14.996000+05:30` **cause** Dropping index orders_customer_recent_idx at 13:52 degraded shop-api (ruled_in_as_cause: Confirmed by the investigation: the DROP INDEX at 13:52:16–17 is followed directly by customer_orders queries taking 1–30 s, pg-pool connection timeouts, and 500s on every DB-backed route, while traffic stayed flat at ~1,200 req/min.)
- `2026-12-10 19:29:37.691000+05:30` **root_cause** In-use index orders_customer_recent_idx dropped as "unused" cleanup
- `2026-12-10 19:29:37.724000+05:30` **cause** Slow customer_orders queries exhausted the shared pg-pool
- `2026-12-10 19:29:37.766000+05:30` **cause** No statement_timeout lets one slow route take down all routes

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[18].children[1].children[0].type: markdown
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[18].children[1].children[0].text: shop-db is a db.t4g.micro (burstable, single-AZ, 20 GB gp3, Postgres 17.9). CPUCreditBalance is low at ~5.7 (it was 0 until ~12:00 and recovered slowly), FreeableMemory is ~48–50 MB, and free storage is ~17.6 GB. Max CPU is ~46–47% since the index drop, compared with ~6–10% before. Any CREATE INDEX CONCURRENTLY competes for this limited CPU/IO, so the rebuild will be slower if credits run out.
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[19].id: records__rec_topology-shop-api
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[19].type: accordion-item
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[19].children[0].id: records__rec_topology-shop-api__trg
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[19].children[0].type: accordion-trigger
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[19].children[0].children[0].id: records__rec_topology-shop-api__row
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[19].children[0].children[0].type: container
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[19].children[0].children[0].props.layout: horizontal
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[19].children[0].children[0].children[0].id: records__rec_topology-shop-api__badge
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[19].children[0].children[0].children[0].type: badge
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[19].children[0].children[0].children[0].props.variant: outline
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[19].children[0].children[0].children[0].text: topology
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[19].children[0].children[0].children[1].id: records__rec_topology-shop-api__summary
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[19].children[0].children[0].children[1].type: text
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[19].children[0].children[0].children[1].text: **shop-api** (us-west-2, account <account>)
- Internet-facing ALB `shop-api-alb`, created 2026-12-10 10:57, in AZs us-west-2a/2b
- One target group, `shop-api-tg`: instance targets on HTTP:8080, health check `/health` every 10s (unhealthy after 2 failures)
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[19].children[1].id: records__rec_topology-shop-api__body
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[19].children[1].type: accordion-content
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[19].children[1].children[0].id: records__rec_topology-shop-api__desc
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[19].children[1].children[0].type: markdown
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[19].children[1].children[0].text: **shop-api** (us-west-2, account <account>)
- Internet-facing ALB `shop-api-alb`, created 2026-12-10 10:57, in AZs us-west-2a/2b
- One target group, `shop-api-tg`: instance targets on HTTP:8080, health check `/health` every 10s (unhealthy after 2 failures)
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[4].id: task-list
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[4].type: card
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[4].children[0].id: task-list__hdr
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[4].children[0].type: card-header
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[4].children[0].children[0].id: task-list__title
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[4].children[0].children[0].type: card-title
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[4].children[0].children[0].text: Agent tasks
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[4].children[1].id: task-list__body
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[4].children[1].type: card-content
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].id: task-list__task_propose-mitigation
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].type: container
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].props.layout: horizontal
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].id: task-list__task_propose-mitigation__status
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].type: badge
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].props.variant: info
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].text: running
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[1].id: task-list__task_propose-mitigation__text
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[1].type: text
- `2026-12-10 19:30:50.066000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[1].text: Propose a mitigation for the shop-api outage — Verified the original index DDL in the shop-db log; drafting the rebuild plan
