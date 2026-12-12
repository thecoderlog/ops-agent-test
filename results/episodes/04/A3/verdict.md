# Ops Agent run: shop-api-5xx in ALARM since 13:37 UTC

status CANCELED · created 2026-12-10 13:37:25.242000+00:00 · updated 2026-12-10 13:41:38.823000+00:00 · executions 1 (ops1)
minutes from start: first root cause 2.99, investigation summary None

record types: finding 5, investigation_gap 3, message 25, observation 12, symptom 4, ui_investigation_summary 11, utilization 22

## Findings (in order)
- `2026-12-10 19:10:24.401000+05:30` **root_cause** Manual change set statement_timeout=5 ms on shop-pg17, so shop-db cancels queries
- `2026-12-10 19:10:24.448000+05:30` **cause** shop-api returns HTTP 500 on cancelled queries in POST /orders and GET /orders/:id
- `2026-12-10 19:10:24.493000+05:30` **hypothesis** Traffic surge (ruled_out: Traffic stayed flat at about 1,200 req/min.)
- `2026-12-10 19:10:24.530000+05:30` **hypothesis** Unhealthy shop-api instance (ruled_out: The target is healthy, and the errors come from the database timeout.)
- `2026-12-10 19:10:24.566000+05:30` **hypothesis** 13:24:51 ModifyTargetGroup on shop-api-tg (ruled_out: The change lines up with no new errors. The 5xx began only after the 13:33:40 parameter change.)

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].children[1].children[0].type: markdown
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].children[1].children[0].text: The alarm went to ALARM at 11:42, 12:42, 13:02, 13:07, 13:10 and 13:37 UTC, and back to OK at 11:55, 12:53, 13:03, 13:08 and 13:11. The 13:37 transition is still open.
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].id: records__rec_obs-first-timeout-errors
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].type: accordion-item
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].id: records__rec_obs-first-timeout-errors__trg
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].type: accordion-trigger
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].children[0].id: records__rec_obs-first-timeout-errors__row
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].children[0].type: container
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].children[0].props.layout: horizontal
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].children[0].children[0].id: records__rec_obs-first-timeout-errors__badge
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].children[0].children[0].type: badge
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].children[0].children[0].text: observation
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].children[0].children[1].id: records__rec_obs-first-timeout-errors__summary
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].children[0].children[1].type: text
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].children[0].children[1].text: First statement-timeout 500s logged at 13:33:47 on POST /orders and GET /orders/:id
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[1].id: records__rec_obs-first-timeout-errors__body
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[1].type: accordion-content
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[1].children[0].id: records__rec_obs-first-timeout-errors__desc
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[1].children[0].type: markdown
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[1].children[0].text: The earliest matching entry in /shop/api/app is at 13:33:47.681 UTC, 7 seconds after the parameter change. shop-api release 1.0.0 logs level=error 'unhandled error' with 'canceling statement due to statement timeout' thrown from pg-pool (node_modules/pg-pool/index.js:45). The affected paths are placeOrder (server.js:310) on POST /orders and loadOrder/getOrder (server.js:270/334) on GET /orders/:id. The errors are unhandled, so they surface as HTTP 500s. 94 such lines appeared in the queried window.
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].id: records__rec_obs-shop-db-health
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].type: accordion-item
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].id: records__rec_obs-shop-db-health__trg
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].type: accordion-trigger
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].children[0].id: records__rec_obs-shop-db-health__row
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].children[0].type: container
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].children[0].props.layout: horizontal
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].children[0].children[0].id: records__rec_obs-shop-db-health__badge
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].children[0].children[0].type: badge
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].children[0].children[0].text: observation
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].children[0].children[1].id: records__rec_obs-shop-db-health__summary
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].children[0].children[1].type: text
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].children[0].children[1].text: shop-db is otherwise healthy: low CPU and few connections
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[1].id: records__rec_obs-shop-db-health__body
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[1].type: accordion-content
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[1].children[0].id: records__rec_obs-shop-db-health__desc
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[1].children[0].type: markdown
- `2026-12-10 19:11:38.518000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[1].children[0].text: From 12:00 to 13:40 UTC, shop-db (db.t4g.micro) maximum CPU was 6 to 17%. DatabaseConnections peaked at 7 and is 2 now. CPUCreditBalance is rising (about 6.6). The database is not under resource pressure, so reverting statement_timeout is low risk. The other alarms (shop-api-cpu, shop-api-latency-p95, shop-api-memory, shop-api-unhealthy-hosts, shop-db-cpu) are all OK.
