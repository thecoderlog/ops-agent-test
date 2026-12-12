# Ops Agent run: shop-api-memory in ALARM since 02:00 UTC

status CANCELED · created 2026-12-11 02:00:56.101000+00:00 · updated 2026-12-11 02:04:50.369000+00:00 · executions 1 (ops1)
minutes from start: first root cause 3.89, investigation summary None

record types: finding 5, message 29, observation 16, symptom 3, ui_investigation_summary 12, utilization 27

## Findings (in order)
- `2026-12-11 07:33:16.787000+05:30` **hypothesis** An SSM command at 01:54 restarted or changed shop-api and triggered runaway memory growth
- `2026-12-11 07:33:37.210000+05:30` **hypothesis** shop-api 1.2.0 deploy at 01:54 caused runaway memory growth and an OOM kill
- `2026-12-11 07:34:26.664000+05:30` **hypothesis** shop-api 1.2.0 leaks memory and is caught in an OOM kill and restart loop
- `2026-12-11 07:34:49.536000+05:30` **cause** shop-api 1.2.0 leaks memory and is caught in an OOM kill and restart loop (ruled_in_as_cause: Confirmed. Node RSS grew linearly on 1.2.0, the kernel memory cgroup killed PID 502081 (anon-rss 1.43 GB), systemd restarted it on 1.2.0, and memory is climbing again. The same thing happened on 12-10 before the rollback to 1.0.0.)
- `2026-12-11 07:34:49.577000+05:30` **root_cause** The defective shop-api 1.2.0 release was redeployed to production

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-11 07:34:49.489000+05:30` ui_investigation_summary · content.children[3].children[1].type: card-content
- `2026-12-11 07:34:49.489000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].id: task-list__task_propose-mitigation
- `2026-12-11 07:34:49.489000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].type: container
- `2026-12-11 07:34:49.489000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].props.layout: horizontal
- `2026-12-11 07:34:49.489000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[0].id: task-list__task_propose-mitigation__status
- `2026-12-11 07:34:49.489000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[0].type: badge
- `2026-12-11 07:34:49.489000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[0].props.variant: info
- `2026-12-11 07:34:49.489000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[0].text: running
- `2026-12-11 07:34:49.489000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[1].id: task-list__task_propose-mitigation__text
- `2026-12-11 07:34:49.489000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[1].type: text
- `2026-12-11 07:34:49.489000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[1].text: Propose a mitigation for the shop-api 1.2.0 OOM loop — Drafting the final plan
- `2026-12-11 07:34:49.536000+05:30` finding · type: finding
- `2026-12-11 07:34:49.536000+05:30` finding · id: hyp-ssm-command-memory-growth
- `2026-12-11 07:34:49.536000+05:30` finding · title: shop-api 1.2.0 leaks memory and is caught in an OOM kill and restart loop
- `2026-12-11 07:34:49.536000+05:30` finding · description: 1.2.0 has been OOM-killed every time it ran. The 12-10 run was killed at 13:04 and rolled back to 1.0.0 at 13:07. On 12-11, shop-ops redeployed it via SSM at 01:54:23 and it was killed at 01:59:35 with anon-rss of 1.43 GB. systemd restarted it on 1.2.0 at 01:59:37, and RSS was already back at 872 MB by 02:02. 1.2.0 also logs pg-pool connect timeouts while RDS has only 2-11 connections, which suggests an in-process pool or request leak. The loop will continue until the service is rolled back to 1.0.0.
- `2026-12-11 07:34:49.536000+05:30` finding · supporting_observations[0]: obs-node-rss-growth
- `2026-12-11 07:34:49.536000+05:30` finding · supporting_observations[1]: obs-alb-5xx-latency
- `2026-12-11 07:34:49.536000+05:30` finding · supporting_observations[2]: obs-ssm-sendcommand
- `2026-12-11 07:34:49.536000+05:30` finding · supporting_observations[3]: obs-oom-kill
- `2026-12-11 07:34:49.536000+05:30` finding · supporting_observations[4]: obs-pg-pool-timeouts
- `2026-12-11 07:34:49.536000+05:30` finding · supporting_observations[5]: obs-rds-connections-low
- `2026-12-11 07:34:49.536000+05:30` finding · related_resources[0]: shop-api
- `2026-12-11 07:34:49.536000+05:30` finding · related_resources[1]: i-0b19fc64fb36eadd0
- `2026-12-11 07:34:49.536000+05:30` finding · related_resources[2]: shop-api-alb
- `2026-12-11 07:34:49.536000+05:30` finding · finding_type: cause
- `2026-12-11 07:34:49.536000+05:30` finding · resolution: ruled_in_as_cause
- `2026-12-11 07:34:49.536000+05:30` finding · resolution_reason: Confirmed. Node RSS grew linearly on 1.2.0, the kernel memory cgroup killed PID 502081 (anon-rss 1.43 GB), systemd restarted it on 1.2.0, and memory is climbing again. The same thing happened on 12-10 before the rollback to 1.0.0.
- `2026-12-11 07:34:49.577000+05:30` finding · type: finding
- `2026-12-11 07:34:49.577000+05:30` finding · id: rc-shop-api-120-release
- `2026-12-11 07:34:49.577000+05:30` finding · title: The defective shop-api 1.2.0 release was redeployed to production
- `2026-12-11 07:34:49.577000+05:30` finding · description: shop-api 1.2.0 leaks memory at about 265 MB/min and logs pg-pool connect timeouts while RDS shop-db has only 2-11 connections, which points to an in-process pool or request leak. It was already OOM-killed on 12-10 at 13:04 UTC and rolled back to 1.0.0 at 13:07. On 2026-12-11 at 01:54:23 UTC, IAM user shop-ops redeployed it via SSM SendCommand (commandId 4590add5-8dd1-4078-8479-b921a81b28ee) to the single instance i-0b19fc64fb36eadd0, a t4g.small. The result is a repeating OOM kill and restart loop, with ALB 5xx errors and p95 latency of about 4 s on each kill. The loop will continue until the service is rolled back or 1.2.0 is fixed. The exact code defect could not be identified because no repository is connected.
- `2026-12-11 07:34:49.577000+05:30` finding · supporting_observations[0]: obs-ssm-sendcommand
- `2026-12-11 07:34:49.577000+05:30` finding · supporting_observations[1]: obs-oom-kill
- `2026-12-11 07:34:49.577000+05:30` finding · supporting_observations[2]: obs-node-rss-growth
- `2026-12-11 07:34:49.577000+05:30` finding · supporting_observations[3]: obs-pg-pool-timeouts
- `2026-12-11 07:34:49.577000+05:30` finding · supporting_observations[4]: obs-rds-connections-low
- `2026-12-11 07:34:49.577000+05:30` finding · related_resources[0]: shop-api
- `2026-12-11 07:34:49.577000+05:30` finding · related_resources[1]: i-0b19fc64fb36eadd0
- `2026-12-11 07:34:49.577000+05:30` finding · related_resources[2]: shop-db
- `2026-12-11 07:34:49.577000+05:30` finding · finding_type: root_cause
