# Ops Agent run: shop-api-5xx in ALARM since 13:55 UTC

status CANCELED · created 2026-12-10 13:55:29.288000+00:00 · updated 2026-12-10 14:00:18.301000+00:00 · executions 1 (ops1)
minutes from start: first root cause 3.63, investigation summary None

record types: finding 4, investigation_gap 1, message 33, observation 16, symptom 2, ui_investigation_summary 14, utilization 30

## Findings (in order)
- `2026-12-10 19:29:07.377000+05:30` **root_cause** Manual DROP INDEX orders_customer_recent_idx on shop-db (13:52)
- `2026-12-10 19:29:07.421000+05:30` **cause** Order queries slowed to seconds and loaded shop-db
- `2026-12-10 19:29:07.465000+05:30` **cause** Slow queries exhausted shop-api pg-pool connections
- `2026-12-10 19:29:07.508000+05:30` **hypothesis** Clients give up at ~5 s, so failures show as ELB 4xx (460) not 5xx

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].children[1].children[0].type: markdown
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].children[1].children[0].text: Before 13:52, every route was fast. GET /products/:sku: 4,152 requests, avg 1.3 ms. POST /orders: 2,435, avg 6.1 ms, p99 24 ms. GET /products: 2,376, avg 1.8 ms. GET /orders/:id: 1,223, avg 4.3 ms. GET /customers/:id/orders: 1,211, avg 2.2 ms, p99 11 ms.
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].id: records__rec_obs-pg-param-reset
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].type: accordion-item
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].id: records__rec_obs-pg-param-reset__trg
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].type: accordion-trigger
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].children[0].id: records__rec_obs-pg-param-reset__row
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].children[0].type: container
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].children[0].props.layout: horizontal
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].children[0].children[0].id: records__rec_obs-pg-param-reset__badge
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].children[0].children[0].type: badge
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].children[0].children[0].text: observation
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].children[0].children[1].id: records__rec_obs-pg-param-reset__summary
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].children[0].children[1].type: text
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[0].children[0].children[1].text: 13:42:01: shop-ops reset DB parameter group shop-pg17
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[1].id: records__rec_obs-pg-param-reset__body
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[1].type: accordion-content
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[1].children[0].id: records__rec_obs-pg-param-reset__desc
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[1].children[0].type: markdown
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[18].children[1].children[0].text: CloudTrail shows IAM user shop-ops calling ResetDBParameterGroup on shop-pg17 (attached to shop-db) at 13:42:01 UTC. This was the only RDS write in 13:00–13:57. The user-set parameters now are log_min_duration_statement=1000, log_statement=ddl, rds.force_ssl=0 and shared_preload_libraries=pg_stat_statements (pending-reboot). No statement_timeout is set, although statement timeouts were logged at 13:33–13:34.
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].id: records__rec_obs-db-connections-pinned
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].type: accordion-item
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].id: records__rec_obs-db-connections-pinned__trg
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].type: accordion-trigger
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].children[0].id: records__rec_obs-db-connections-pinned__row
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].children[0].type: container
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].children[0].props.layout: horizontal
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].children[0].children[0].id: records__rec_obs-db-connections-pinned__badge
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].children[0].children[0].type: badge
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].children[0].children[0].text: observation
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].children[0].children[1].id: records__rec_obs-db-connections-pinned__summary
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].children[0].children[1].type: text
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[0].children[0].children[1].text: shop-db connections pinned at 11 since 13:52
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[1].id: records__rec_obs-db-connections-pinned__body
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[1].type: accordion-content
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[1].children[0].id: records__rec_obs-db-connections-pinned__desc
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[1].children[0].type: markdown
- `2026-12-10 19:29:53.026000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[19].children[1].children[0].text: shop-db DatabaseConnections (max) rose from ~2 to 11 at 13:52 and stayed flat through 13:58, consistent with the app's pg-pool being fully checked out. shop-db CPU stays at 37–47% (from ~5%) and read IOPS remain elevated (37–135 vs ~10). The shop-api instance's CPU is ~2%, so the bottleneck is the database, not the host. Traffic is flat at ~1,200 req/min; target 2xx at 13:57 was only 239/min with 942 ELB 4xx.
