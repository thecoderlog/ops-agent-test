# Ops Agent run: shop-api-5xx in ALARM since 13:02 UTC

status CANCELED · created 2026-12-10 13:02:31.786000+00:00 · updated 2026-12-10 13:07:02.962000+00:00 · executions 1 (ops1)
minutes from start: first root cause 3.16, investigation summary None

record types: finding 11, investigation_gap 1, message 29, observation 10, symptom 2, ui_investigation_summary 16, utilization 26

## Findings (in order)
- `2026-12-10 18:34:14.852000+05:30` **hypothesis** Maintenance stop of shop-api caused the 11:39–11:51 outage
- `2026-12-10 18:34:14.892000+05:30` **hypothesis** shop-api 1.1.0 release returned target 5xx
- `2026-12-10 18:34:14.933000+05:30` **hypothesis** In-place deploys on a single target cause brief 502 bursts
- `2026-12-10 18:34:26.837000+05:30` **hypothesis** shop-api 1.1.0 release returned target 5xx
- `2026-12-10 18:34:48.307000+05:30` **hypothesis** In-place deploys on a single target cause brief 502 bursts
- `2026-12-10 18:35:00.907000+05:30` **hypothesis** shop-api 1.1.0 release returned target 5xx
- `2026-12-10 18:35:41.395000+05:30` **cause** In-place deploys on a single target cause brief 502 bursts (ruled_in_as_cause: Confirmed: SSM command 4c03c76b-db64-49cb-b316-d7d2f16e37bd (deploy shop-api 1.2.0, 12:59:18) stopped shop-api.service at 12:59:19 and it was up at 12:59:21; with i-0b19fc64fb36eadd0 the only target in shop-api-tg, the 32 ELB 502s match 32 TargetConnectionErrorCount in the 12:59 minute.)
- `2026-12-10 18:35:41.461000+05:30` **cause** shop-api 1.1.0 release returned target 5xx (ruled_in_as_cause: Confirmed for the separate 12:40–12:48 episode: 1.1.0 logged 1,662 unhandled errors on POST /orders plus a few on other routes; the 12:49 rollback ended it. Not the cause of the 13:02 alarm.)
- `2026-12-10 18:35:41.502000+05:30` **cause** Maintenance stop of shop-api caused the 11:39–11:51 outage (ruled_in_as_cause: Confirmed for the separate 11:39–11:51 outage: shop-ops stopped shop-api at 11:39:09 (maintenance) and started it at 11:51:56. Not the cause of the 13:02 alarm.)
- `2026-12-10 18:35:41.545000+05:30` **root_cause** deploy.sh restarts shop-api in place on the single target with no draining
- `2026-12-10 18:36:57.099000+05:30` **hypothesis** shop-api 1.2.0 memory growth led to an OOM kill and 5xx at 13:04

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[0].children[0].type: container
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[0].children[0].props.layout: horizontal
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[0].children[0].children[0].id: records__rec_obs-mem-growth-120__badge
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[0].children[0].children[0].type: badge
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[0].children[0].children[0].text: observation
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[0].children[0].children[1].id: records__rec_obs-mem-growth-120__summary
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[0].children[0].children[1].type: text
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[0].children[0].children[1].text: Host memory climbed from 17% to 86% after the 1.2.0 deploy
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].id: records__rec_obs-mem-growth-120__body
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].type: accordion-content
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].children[0].id: records__rec_obs-mem-growth-120__desc
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].children[0].type: markdown
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].children[0].text: CWAgent mem_used_percent on i-0b19fc64fb36eadd0 sat flat at ~16–17% from 11:52 to 12:58 under 1.0.0/1.1.0. From 12:59 (1.2.0 deploy) it rose ~14 points per minute: 19.0% (12:59) → 33.4% → 44.9% → 58.9% → 72.9% → 85.9% (13:04). The shop-api.service cgroup hit its 1.4 GB limit and was OOM-killed at 13:04:30. Alarm shop-api-memory (threshold 75%) went to ALARM at 13:05:45.
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].children[1].id: records__rec_obs-mem-growth-120__sig_0
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].children[1].type: chart
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].children[1].props.chartType: line
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].children[1].props.xType: time
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].children[1].props.xKey: timestamp
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].children[1].props.series[0].key: value
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].children[1].props.series[0].label: mem_used_percent
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].children[1].props.data[0].timestamp: 2026-12-10T12:58:00Z
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].children[1].props.data[1].timestamp: 2026-12-10T12:59:00Z
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].children[1].props.data[2].timestamp: 2026-12-10T13:00:00Z
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].children[1].props.data[3].timestamp: 2026-12-10T13:01:00Z
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].children[1].props.data[4].timestamp: 2026-12-10T13:02:00Z
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].children[1].props.data[5].timestamp: 2026-12-10T13:03:00Z
- `2026-12-10 18:36:56.966000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].children[1].props.data[6].timestamp: 2026-12-10T13:04:00Z
- `2026-12-10 18:36:57.018000+05:30` observation · title: New ELB 5xx burst at 13:04 UTC from an OOM kill, not a deploy
- `2026-12-10 18:36:57.060000+05:30` observation · title: Host memory climbed from 17% to 86% after the 1.2.0 deploy
- `2026-12-10 18:36:57.099000+05:30` finding · type: finding
- `2026-12-10 18:36:57.099000+05:30` finding · id: hyp-120-memory-oom
- `2026-12-10 18:36:57.099000+05:30` finding · title: shop-api 1.2.0 memory growth led to an OOM kill and 5xx at 13:04
- `2026-12-10 18:36:57.099000+05:30` finding · description: Memory on i-0b19fc64fb36eadd0 started climbing at ~14 points/min as soon as 1.2.0 went out at 12:59, after an hour flat at ~17%. The shop-api.service cgroup reached its 1.4 GB limit and was OOM-killed at 13:04:30, which lines up with 90 ELB 5xx at 13:04. This contradicts the earlier view that 1.2.0 is healthy and suggests a recurring failure while 1.2.0 stays deployed. Being checked by the mitigation agent.
- `2026-12-10 18:36:57.099000+05:30` finding · supporting_observations[0]: obs-mem-growth-120
- `2026-12-10 18:36:57.099000+05:30` finding · supporting_observations[1]: obs-new-5xx-1304
- `2026-12-10 18:36:57.099000+05:30` finding · related_resources[0]: shop-api
- `2026-12-10 18:36:57.099000+05:30` finding · related_resources[1]: i-0b19fc64fb36eadd0
- `2026-12-10 18:36:57.099000+05:30` finding · related_resources[2]: shop-api-alb
- `2026-12-10 18:36:57.099000+05:30` finding · finding_type: hypothesis
