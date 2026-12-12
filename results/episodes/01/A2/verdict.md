# Ops Agent run: shop-api-5xx in ALARM since 12:42 UTC

status CANCELED · created 2026-12-10 12:42:26.863000+00:00 · updated 2026-12-10 12:47:34.436000+00:00 · executions 1 (ops1)
minutes from start: first root cause 3.89, investigation summary None

record types: finding 5, investigation_gap 2, message 36, observation 9, preliminary_mitigation_summary 1, preliminary_mitigation_summary_md 1, symptom 1, topology 1, ui_investigation_summary 15, utilization 32

## Findings (in order)
- `2026-12-10 18:14:08.111000+05:30` **hypothesis** shop-api 1.1.0 deploy caused the 12:39 5xx spike
- `2026-12-10 18:14:23.107000+05:30` **hypothesis** shop-api 1.1.0 deploy caused the 12:39 5xx spike
- `2026-12-10 18:16:20.053000+05:30` **cause** shop-api 1.1.0 deploy caused the 12:39 5xx spike (ruled_in_as_cause: On POST /orders, 1.0.0 returned 1708×201 and 0×500. Since 12:39:46, 1.1.0 has returned 0×201 and 746×500, each tied to the placeOrder TypeError. Traffic stayed flat at ~1200/min, and CloudTrail shows no other change.)
- `2026-12-10 18:16:20.093000+05:30` **root_cause** shop-api 1.1.0 placeOrder TypeError breaks order placement
- `2026-12-10 18:16:20.135000+05:30` **cause** A single in-place target and a shallow /health check let the bad release take all traffic

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[11].children[1].children[0].type: markdown
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[11].children[1].children[0].text: Across 12:30–12:44, shop-db's DatabaseConnections held at 2–3 and its CPU stayed around 5–8%, apart from a brief 17% at 12:40 that matches the 12:40 connection-timeout burst. The database shows no sign of saturation.
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[12].id: records__rec_obs-orders-status-by-version
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[12].type: accordion-item
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[12].children[0].id: records__rec_obs-orders-status-by-version__trg
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[12].children[0].type: accordion-trigger
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[12].children[0].children[0].id: records__rec_obs-orders-status-by-version__row
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[12].children[0].children[0].type: container
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[12].children[0].children[0].props.layout: horizontal
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[12].children[0].children[0].children[0].id: records__rec_obs-orders-status-by-version__badge
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[12].children[0].children[0].children[0].type: badge
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[12].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[12].children[0].children[0].children[0].text: observation
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[12].children[0].children[0].children[1].id: records__rec_obs-orders-status-by-version__summary
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[12].children[0].children[0].children[1].type: text
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[12].children[0].children[0].children[1].text: POST /orders: 1.0.0 had 0×500, 1.1.0 has 0×201
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[12].children[1].id: records__rec_obs-orders-status-by-version__body
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[12].children[1].type: accordion-content
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[12].children[1].children[0].id: records__rec_obs-orders-status-by-version__desc
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[12].children[1].children[0].type: markdown
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[12].children[1].children[0].text: POST /orders responses by version:
- 1.0.0 (12:30–12:39): 1708×201, 624×409, 0×500.
- 1.1.0 (since 12:39:46): 0×201, 267×409, 746×500.

Other routes on 1.1.0 had 500s only during the 12:40:01–07 connection-timeout burst.
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].id: records__rec_topology-shop-api
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].type: accordion-item
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[0].id: records__rec_topology-shop-api__trg
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[0].type: accordion-trigger
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[0].children[0].id: records__rec_topology-shop-api__row
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[0].children[0].type: container
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[0].children[0].props.layout: horizontal
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[0].children[0].children[0].id: records__rec_topology-shop-api__badge
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[0].children[0].children[0].type: badge
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[0].children[0].children[0].props.variant: outline
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[0].children[0].children[0].text: topology
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[0].children[0].children[1].id: records__rec_topology-shop-api__summary
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[0].children[0].children[1].type: text
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[0].children[0].children[1].text: **shop-api** (account <account>, us-west-2), created 2026-12-10 10:57 UTC — not yet in the agent space's learned topology.

- `shop-api-alb`: internet-facing ALB in vpc-0aad9d8cdbe924b61, us-west-2a/2b
- Listener: HTTP:80 → forwards to `shop-api-tg`
- `shop-api-tg`: instance targets on HTTP:8080, health check `/health` (expects 200, every 10s, unhealthy after 2 failures)
- Alarm `shop-api-5xx` → SNS `shop-alerts`
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[1].id: records__rec_topology-shop-api__body
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[1].type: accordion-content
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[1].children[0].id: records__rec_topology-shop-api__desc
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[1].children[0].type: markdown
- `2026-12-10 18:17:02.913000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[1].children[0].text: **shop-api** (account <account>, us-west-2), created 2026-12-10 10:57 UTC — not yet in the agent space's learned topology.

- `shop-api-alb`: internet-facing ALB in vpc-0aad9d8cdbe924b61, us-west-2a/2b
- Listener: HTTP:80 → forwards to `shop-api-tg`
- `shop-api-tg`: instance targets on HTTP:8080, health check `/health` (expects 200, every 10s, unhealthy after 2 failures)
- Alarm `shop-api-5xx` → SNS `shop-alerts`
