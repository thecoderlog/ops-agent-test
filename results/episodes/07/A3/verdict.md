# Ops Agent run: shop-api-5xx in ALARM since 16:03 UTC

status CANCELED · created 2026-12-10 16:03:32.744000+00:00 · updated 2026-12-10 16:08:22.226000+00:00 · executions 1 (ops1)
minutes from start: first root cause 4.57, investigation summary None

record types: finding 2, investigation_gap 1, message 32, observation 17, preliminary_mitigation_summary 1, preliminary_mitigation_summary_md 1, symptom 3, ui_investigation_summary 13, utilization 28

## Findings (in order)
- `2026-12-10 21:38:07.051000+05:30` **root_cause** shop-ops revoked shop-db-sg's only inbound rule (tcp/5432 from shop-app-sg) out of band at 15:59:26 UTC
- `2026-12-10 21:38:07.095000+05:30` **cause** pg-pool cannot connect to shop-db; DB-backed routes return 500 after the 5 s connect timeout

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[18].children[0].children[0].children[1].id: records__rec_obs-app-cpu-1545__summary
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[18].children[0].children[0].children[1].type: text
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[18].children[0].children[0].children[1].text: shop-api-1 CPU at ~90% from 15:45 to 15:52 UTC, back to ~2% after the search-reindex removal
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[18].children[1].id: records__rec_obs-app-cpu-1545__body
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[18].children[1].type: accordion-content
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[18].children[1].children[0].id: records__rec_obs-app-cpu-1545__desc
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[18].children[1].children[0].type: markdown
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[18].children[1].children[0].text: EC2 CPUUtilization (max) on i-0b19fc64fb36eadd0 rose to 50% at 15:45 and stayed at 89–92% until 15:52. It dropped to ~2% from 15:53, right after the 15:52:21 SSM command removed the search-reindex job (and close to the 15:44:45 SSM command). Request success was unaffected in that window. Memory held at ~16% and shop-db CPU at 4–8% throughout.
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[18].children[1].children[1].id: records__rec_obs-app-cpu-1545__sig_0
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[18].children[1].children[1].type: chart
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[18].children[1].children[1].props.chartType: line
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[18].children[1].children[1].props.xType: time
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[18].children[1].children[1].props.xKey: timestamp
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[18].children[1].children[1].props.series[0].key: value
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[18].children[1].children[1].props.series[0].label: CPUUtilization (max)
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[18].children[1].children[1].props.data[0].timestamp: 2026-12-10T15:44:00Z
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[18].children[1].children[1].props.data[1].timestamp: 2026-12-10T15:45:00Z
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[18].children[1].children[1].props.data[2].timestamp: 2026-12-10T15:48:00Z
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[18].children[1].children[1].props.data[3].timestamp: 2026-12-10T15:51:00Z
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[18].children[1].children[1].props.data[4].timestamp: 2026-12-10T15:52:00Z
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[18].children[1].children[1].props.data[5].timestamp: 2026-12-10T15:53:00Z
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[19].id: records__rec_obs-no-eventbridge-rules
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[19].type: accordion-item
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[19].children[0].id: records__rec_obs-no-eventbridge-rules__trg
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[19].children[0].type: accordion-trigger
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[19].children[0].children[0].id: records__rec_obs-no-eventbridge-rules__row
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[19].children[0].children[0].type: container
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[19].children[0].children[0].props.layout: horizontal
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[19].children[0].children[0].children[0].id: records__rec_obs-no-eventbridge-rules__badge
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[19].children[0].children[0].children[0].type: badge
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[19].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[19].children[0].children[0].children[0].text: observation
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[19].children[0].children[0].children[1].id: records__rec_obs-no-eventbridge-rules__summary
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[19].children[0].children[0].children[1].type: text
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[19].children[0].children[0].children[1].text: No EventBridge rules in the account/region
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[19].children[1].id: records__rec_obs-no-eventbridge-rules__body
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[19].children[1].type: accordion-content
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[19].children[1].children[0].id: records__rec_obs-no-eventbridge-rules__desc
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[19].children[1].children[0].type: markdown
- `2026-12-10 21:38:20.138000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[19].children[1].children[0].text: events:ListRules in <account> / us-west-2 returned no rules. No scheduled EventBridge automation was found that could remove the shop-db-sg rule again after it is restored. A re-revoke from the shop-ops script itself is still possible.
