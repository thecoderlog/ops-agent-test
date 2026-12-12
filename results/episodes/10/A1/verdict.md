# Ops Agent run: shop-api-5xx in ALARM since 16:58 UTC

status CANCELED · created 2026-12-10 16:58:24.937000+00:00 · updated 2026-12-10 17:03:35.168000+00:00 · executions 1 (ops1)
minutes from start: first root cause 4.91, investigation summary None

record types: finding 6, investigation_gap 3, message 35, observation 19, symptom 4, ui_investigation_summary 17, utilization 32

## Findings (in order)
- `2026-12-10 22:30:27.069000+05:30` **hypothesis** Postgres connection pool exhaustion against shop-db
- `2026-12-10 22:30:42.728000+05:30` **hypothesis** Postgres connection pool exhaustion against shop-db
- `2026-12-10 22:31:20.423000+05:30` **hypothesis** Postgres connection pool exhaustion against shop-db
- `2026-12-10 22:33:19.743000+05:30` **cause** pg-pool connection exhaustion during the traffic ramp (ruled_in_as_cause: The error signature, timing and the 2–3 → 11 connection growth directly explain the 659 target 5xx in the 16:55 minute. CPU was 18% on EC2 and 33% on RDS, which rules out saturation.)
- `2026-12-10 22:33:19.792000+05:30` **cause** ~40x traffic surge on shop-api-alb at 16:55:35
- `2026-12-10 22:33:19.834000+05:30` **root_cause** Single instance with a small idle DB pool and a 5 s acquire timeout cannot absorb a traffic step

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[21].children[1].children[1].props.series[0].key: value
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[21].children[1].children[1].props.series[0].label: requests
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[21].children[1].children[1].props.data[0].timestamp: 2026-12-10T16:56:00Z
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[21].children[1].children[1].props.data[1].timestamp: 2026-12-10T16:57:00Z
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[21].children[1].children[1].props.data[2].timestamp: 2026-12-10T16:58:00Z
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[21].children[1].children[1].props.data[3].timestamp: 2026-12-10T16:59:00Z
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[21].children[1].children[1].props.data[4].timestamp: 2026-12-10T17:00:00Z
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[21].children[1].children[1].props.data[5].timestamp: 2026-12-10T17:01:00Z
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[21].children[1].children[2].id: records__rec_obs-post-surge-health__sig_1
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[21].children[1].children[2].type: chart
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[21].children[1].children[2].props.chartType: line
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[21].children[1].children[2].props.xType: time
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[21].children[1].children[2].props.xKey: timestamp
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[21].children[1].children[2].props.series[0].key: value
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[21].children[1].children[2].props.series[0].label: p99
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[21].children[1].children[2].props.data[0].timestamp: 2026-12-10T16:56:00Z
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[21].children[1].children[2].props.data[1].timestamp: 2026-12-10T16:57:00Z
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[21].children[1].children[2].props.data[2].timestamp: 2026-12-10T16:58:00Z
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[21].children[1].children[2].props.data[3].timestamp: 2026-12-10T16:59:00Z
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[21].children[1].children[2].props.data[4].timestamp: 2026-12-10T17:00:00Z
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[21].children[1].children[2].props.data[5].timestamp: 2026-12-10T17:01:00Z
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[4].id: task-list
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[4].type: card
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[4].children[0].id: task-list__hdr
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[4].children[0].type: card-header
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[4].children[0].children[0].id: task-list__title
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[4].children[0].children[0].type: card-title
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[4].children[0].children[0].text: Agent tasks
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[4].children[1].id: task-list__body
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[4].children[1].type: card-content
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].id: task-list__task_propose-mitigation
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].type: container
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].props.layout: horizontal
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].id: task-list__task_propose-mitigation__status
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].type: badge
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].props.variant: info
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].text: running
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[1].id: task-list__task_propose-mitigation__text
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[1].type: text
- `2026-12-10 22:33:27.190000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[1].text: Propose a mitigation for the pg-pool and single-instance defect — Checking shop-pg17 connection parameters
