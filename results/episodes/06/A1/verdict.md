# Ops Agent run: shop-api-cpu in ALARM since 15:48 UTC

status CANCELED · created 2026-12-10 15:48:43.275000+00:00 · updated 2026-12-10 15:51:08.068000+00:00 · executions 1 (ops1)
minutes from start: first root cause 2.19, investigation summary None

record types: finding 1, message 23, observation 6, symptom 1, ui_investigation_summary 7, utilization 20

## Findings (in order)
- `2026-12-10 21:20:54.717000+05:30` **root_cause** Every-minute cron job installed via SSM keeps 2 CPU-bound gzip loops running on shop-api-1

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[6].children[0].children[0].children[0].type: badge
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[6].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[6].children[0].children[0].children[0].text: observation
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[6].children[0].children[0].children[1].id: records__rec_obs-credit-mode-alarms__summary
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[6].children[0].children[0].children[1].type: text
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[6].children[0].children[0].children[1].text: Instance runs in unlimited credit mode; the other shop alarms are OK
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[6].children[1].id: records__rec_obs-credit-mode-alarms__body
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[6].children[1].type: accordion-content
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[6].children[1].children[0].id: records__rec_obs-credit-mode-alarms__desc
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[6].children[1].children[0].type: markdown
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[6].children[1].children[0].text: describe_instance_credit_specifications reports CpuCredits=unlimited for i-0b19fc64fb36eadd0, so the burst is not throttled but sustained CPU can incur surplus credit charges. shop-api-5xx, shop-api-latency-p95, shop-api-memory, shop-api-unhealthy-hosts and shop-db-cpu are all OK; only shop-api-cpu is in ALARM. The SSM agent on the instance is Online (last ping 15:48:27 UTC). CWAgent publishes procstat_cpu_usage for the node process, so per-process CPU can be checked.
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[4].id: task-list
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[4].type: card
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[4].children[0].id: task-list__hdr
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[4].children[0].type: card-header
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[4].children[0].children[0].id: task-list__title
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[4].children[0].children[0].type: card-title
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[4].children[0].children[0].text: Agent tasks
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[4].children[1].id: task-list__body
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[4].children[1].type: card-content
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].id: task-list__task_propose-mitigation
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].type: container
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].props.layout: horizontal
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].id: task-list__task_propose-mitigation__status
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].type: badge
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].props.variant: info
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].text: running
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[1].id: task-list__task_propose-mitigation__text
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[1].type: text
- `2026-12-10 21:20:54.665000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[1].text: Propose a preliminary mitigation for the shop-api CPU alarm — Checking SSM agent status and credit mode (agent Online, credits unlimited)
- `2026-12-10 21:20:54.717000+05:30` finding · type: finding
- `2026-12-10 21:20:54.717000+05:30` finding · id: finding-cron-cpu-burner
- `2026-12-10 21:20:54.717000+05:30` finding · title: Every-minute cron job installed via SSM keeps 2 CPU-bound gzip loops running on shop-api-1
- `2026-12-10 21:20:54.717000+05:30` finding · description: At 15:44:45 UTC, IAM user shop-ops ran SSM command 2b27e4cf-c8df-4355-b718-32bbdaddea89. It installed /etc/cron.d/search-reindex (`* * * * * root /usr/local/bin/search-reindex`). Each run starts 2 parallel 55-second loops of `gzip -9` over /opt/shop/current/src/*.js. On a 2-vCPU t4g.small this keeps both cores busy almost all the time. CPU went from ~2% to ~90% in the minute after the command, while request volume, network and latency stayed flat. No other change happened in the window, so the investigation treats the cron job as the confirmed source of the CPU load.
- `2026-12-10 21:20:54.717000+05:30` finding · supporting_observations[0]: obs-ssm-sendcommand-1544
- `2026-12-10 21:20:54.717000+05:30` finding · supporting_observations[1]: obs-cpu-spike-no-traffic
- `2026-12-10 21:20:54.717000+05:30` finding · supporting_observations[2]: obs-ssm-history
- `2026-12-10 21:20:54.717000+05:30` finding · related_resources[0]: shop-api
- `2026-12-10 21:20:54.717000+05:30` finding · finding_type: root_cause
- `2026-12-10 21:20:54.796000+05:30` observation · title: Instance runs in unlimited credit mode; the other shop alarms are OK
