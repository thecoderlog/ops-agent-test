# Ops Agent run: shop-api-5xx in ALARM since 13:37 UTC

status CANCELED · created 2026-12-10 13:37:24.413000+00:00 · updated 2026-12-10 13:41:37.324000+00:00 · executions 1 (ops1)
minutes from start: first root cause 2.89, investigation summary None

record types: finding 3, investigation_gap 1, message 27, observation 11, symptom 2, ui_investigation_summary 11, utilization 24

## Findings (in order)
- `2026-12-10 19:10:18.054000+05:30` **root_cause** Manual statement_timeout=5 (5 ms) on shop-pg17 cancels shop-api queries
- `2026-12-10 19:10:18.097000+05:30` **cause** shop-api 1.0.0 returns a bare 500 on DB statement-timeout errors
- `2026-12-10 19:10:18.137000+05:30` **hypothesis** Health check path change on shop-api-tg (ruled_out: There were no 5xx errors during the unhealthy window or for 9 minutes after the revert. The 5xx began at 13:33, together with the statement_timeout change.)

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[1].children[0].type: markdown
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[1].children[0].text: The target group shop-api-tg has one target, i-0b19fc64fb36eadd0:8080. shop-ops changed the health check path to /healthz at 13:17:14 and reverted it to /health at 13:24:51. HealthyHostCount was 0 from 13:17 to 13:24, and the target recovered right after the revert. There were no 5xx in that window.
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].id: records__rec_obs-alarm-flapping
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].type: accordion-item
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].id: records__rec_obs-alarm-flapping__trg
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].type: accordion-trigger
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].children[0].id: records__rec_obs-alarm-flapping__row
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].children[0].type: container
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].children[0].props.layout: horizontal
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].children[0].children[0].id: records__rec_obs-alarm-flapping__badge
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].children[0].children[0].type: badge
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].children[0].children[0].text: observation
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].children[0].children[1].id: records__rec_obs-alarm-flapping__summary
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].children[0].children[1].type: text
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].children[0].children[1].text: Earlier alarm episodes since 11:04 UTC
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[1].id: records__rec_obs-alarm-flapping__body
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[1].type: accordion-content
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[1].children[0].id: records__rec_obs-alarm-flapping__desc
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[1].children[0].type: markdown
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[1].children[0].text: Alarm history shows earlier episodes. unhealthy-hosts was in ALARM 11:04–11:15, 11:42–11:55 and 13:20–13:28. shop-api-5xx was in ALARM 11:42–11:55 and from 12:42 to 13:11, with flapping. latency-p95 spiked as high as 3.4 s at 12:40. These come before the 13:33 parameter change.
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[10].id: records__rec_obs-shop-db-healthy-load
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[10].type: accordion-item
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[10].children[0].id: records__rec_obs-shop-db-healthy-load__trg
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[10].children[0].type: accordion-trigger
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[10].children[0].children[0].id: records__rec_obs-shop-db-healthy-load__row
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[10].children[0].children[0].type: container
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[10].children[0].children[0].props.layout: horizontal
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[10].children[0].children[0].children[0].id: records__rec_obs-shop-db-healthy-load__badge
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[10].children[0].children[0].children[0].type: badge
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[10].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[10].children[0].children[0].children[0].text: observation
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[10].children[0].children[0].children[1].id: records__rec_obs-shop-db-healthy-load__summary
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[10].children[0].children[0].children[1].type: text
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[10].children[0].children[0].children[1].text: shop-db is not under load: CPU ~5%, 2–3 connections
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[10].children[1].id: records__rec_obs-shop-db-healthy-load__body
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[10].children[1].type: accordion-content
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[10].children[1].children[0].id: records__rec_obs-shop-db-healthy-load__desc
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[10].children[1].children[0].type: markdown
- `2026-12-10 19:11:21.587000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[10].children[1].children[0].text: shop-db (db.t4g.micro, single-AZ, no replicas) ran at ~5–7% CPU max during 13:33–13:38 UTC, with 2–3 connections. Traffic stayed flat at ~1,200 req/min and p95 latency at ~5 ms. This confirms the 5xx come from a misconfiguration, not database load or capacity. Reverting statement_timeout is low risk.
