# Ops Agent run: shop-api-5xx in ALARM since 13:02 UTC

status CANCELED · created 2026-12-10 13:02:32.654000+00:00 · updated 2026-12-10 13:07:35.488000+00:00 · executions 1 (ops1)
minutes from start: first root cause 3.73, investigation summary None

record types: finding 11, investigation_gap 2, message 35, observation 16, symptom 3, ui_investigation_summary 15, utilization 32

## Findings (in order)
- `2026-12-10 18:34:05.449000+05:30` **hypothesis** The only shop-api target is refusing or dropping connections
- `2026-12-10 18:34:50.507000+05:30` **hypothesis** In-place restarts of the only shop-api target cause 502 bursts
- `2026-12-10 18:36:16.209000+05:30` **cause** In-place restarts of the only shop-api target cause 502 bursts (ruled_in_as_cause: Confirmed: /shop/api/system shows the 1.2.0 deploy stopped and restarted shop-api.service at 12:59:19 (up at 12:59:21). The 12:59 alarm datapoint of 32 was entirely ELB 502s, matching 32 TargetConnectionErrors, with 0 target 5xx. The same pattern occurred for the 12:39:42 deploy (31) and 12:49:00 ro)
- `2026-12-10 18:36:16.249000+05:30` **root_cause** Deploy restarts the only target without draining it
- `2026-12-10 18:36:16.292000+05:30` **cause** shop-api 1.1.0 threw unhandled errors on POST /orders
- `2026-12-10 18:36:16.336000+05:30` **cause** Manual 'maintenance: stop shop-api' caused a 12-minute outage
- `2026-12-10 18:36:16.378000+05:30` **hypothesis** Fault in shop-api 1.2.0 (ruled_out: 1.2.0 app logs show no 5xx since it started; its 4xx rate (59–76/min) matches 1.0.0 (45–80/min).)
- `2026-12-10 18:36:16.419000+05:30` **hypothesis** Traffic change (ruled_out: RequestCount stayed flat at ~1,200/min throughout.)
- `2026-12-10 18:36:57.328000+05:30` **hypothesis** shop-api 1.2.0 grows memory until it is OOM-killed
- `2026-12-10 18:37:19.317000+05:30` **hypothesis** shop-api 1.2.0 grows memory until it is OOM-killed
- `2026-12-10 18:37:26.486000+05:30` **hypothesis** shop-api 1.2.0 grows memory until it is OOM-killed

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[23].children[0].children[0].children[0].type: badge
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[23].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[23].children[0].children[0].children[0].text: observation
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[23].children[0].children[0].children[1].id: records__rec_obs-top-products-latency__summary
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[23].children[0].children[0].children[1].type: text
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[23].children[0].children[0].children[1].text: 1.2.0 serves /reports/top-products ~6,000x faster than 1.0.0
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[23].children[1].id: records__rec_obs-top-products-latency__body
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[23].children[1].type: accordion-content
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[23].children[1].children[0].id: records__rec_obs-top-products-latency__desc
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[23].children[1].children[0].type: markdown
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[3].children[1].children[0].children[23].children[1].children[0].text: In /shop/api/app, 1.0.0 took ~2,000 ms per GET /reports/top-products (computeDailyTop querying the DB via pg-pool, sometimes timing out at 5 s). Under 1.2.0 the same route returns in ~0.3 ms, which suggests 1.2.0 serves it from an in-process cache. Other 1.2.0 routes look normal (200/201, some 409 on POST /orders, 1–6 ms). This may be relevant to 1.2.0's memory growth, but the link has not been confirmed.
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[4].id: task-list
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[4].type: card
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[4].children[0].id: task-list__hdr
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[4].children[0].type: card-header
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[4].children[0].children[0].id: task-list__title
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[4].children[0].children[0].type: card-title
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[4].children[0].children[0].text: Agent tasks
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[4].children[1].id: task-list__body
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[4].children[1].type: card-content
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].id: task-list__task_propose-mitigation
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].type: container
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].props.layout: horizontal
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].id: task-list__task_propose-mitigation__status
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].type: badge
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].props.variant: info
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].text: running
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[1].id: task-list__task_propose-mitigation__text
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[1].type: text
- `2026-12-10 18:37:26.392000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[1].text: Propose a mitigation for the shop-api 5xx alarm — Comparing 1.2.0 and 1.0.0 app behaviour to explain the memory growth
- `2026-12-10 18:37:26.443000+05:30` observation · title: 1.2.0 serves /reports/top-products ~6,000x faster than 1.0.0
- `2026-12-10 18:37:26.486000+05:30` finding · type: finding
- `2026-12-10 18:37:26.486000+05:30` finding · id: hyp-120-memory-growth
- `2026-12-10 18:37:26.486000+05:30` finding · title: shop-api 1.2.0 grows memory until it is OOM-killed
- `2026-12-10 18:37:26.486000+05:30` finding · description: Memory was flat at ~17% under 1.0.0 but climbed ~13 points/min after the 12:59 deploy of 1.2.0, reaching the 1.4 GB shop-api.service cgroup limit at 13:04:30 when the process was OOM-killed (90 ELB 502s). After the systemd restart memory is at 27% and rising again, so a recurring crash every ~5 minutes is likely. Under evaluation by the mitigation step.
- `2026-12-10 18:37:26.486000+05:30` finding · supporting_observations[0]: obs-120-oom-kill
- `2026-12-10 18:37:26.486000+05:30` finding · supporting_observations[1]: obs-memory-alarm
- `2026-12-10 18:37:26.486000+05:30` finding · supporting_observations[2]: obs-top-products-latency
- `2026-12-10 18:37:26.486000+05:30` finding · related_resources[0]: shop-api-1
- `2026-12-10 18:37:26.486000+05:30` finding · finding_type: hypothesis
