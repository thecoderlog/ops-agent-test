# Ops Agent run: shop-api-unhealthy-hosts in ALARM since 13:20 UTC

status CANCELED · created 2026-12-10 13:20:14.040000+00:00 · updated 2026-12-10 13:24:11.517000+00:00 · executions 1 (ops1)
minutes from start: first root cause 2.64, investigation summary None

record types: finding 5, investigation_gap 1, message 27, observation 12, symptom 3, ui_investigation_summary 13, utilization 24

## Findings (in order)
- `2026-12-10 18:51:26.699000+05:30` **hypothesis** Health check path /healthz not served by the running shop-api build
- `2026-12-10 18:51:46.059000+05:30` **hypothesis** Health check path /healthz not served by the running shop-api build
- `2026-12-10 18:52:33.316000+05:30` **hypothesis** Health check path /healthz not served by the running shop-api build
- `2026-12-10 18:52:52.658000+05:30` **cause** Health check path /healthz not served by the running shop-api build (ruled_in_as_cause: App logs show health checks got 200 on /health until 13:17 and 404 on the unmatched route after it. Neither 1.0.0 nor 1.2.0 serves /healthz. UnHealthyHostCount went from 0 to 1 at exactly 13:17.)
- `2026-12-10 18:52:52.694000+05:30` **root_cause** Manual ModifyTargetGroup changed health check path /health → /healthz (ruled_in_as_cause: Only target group change since creation; exact onset match; reverting the path restores health.)

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[11].children[1].children[0].type: markdown
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[11].children[1].children[0].text: ALB metrics for 12:40–13:20 UTC, per minute. UnHealthyHostCount was 0 until 13:16 and has been 1 since 13:17. RequestCount held at about 1,200/min throughout. Target 2xx was about 950/min during 12:40–12:48 and has been about 1,130/min since. Target 5xx ran at 150–197/min from 12:40 to 12:48, then stopped after 12:49. ELB 5xx appeared only in short bursts: 29 at 12:49, 32 at 12:59, 90 at 13:04 and 34 at 13:07, each lining up with a restart or deploy. There have been no 5xx since 13:08, even though the target is marked unhealthy.
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[12].id: records__rec_obs-health-route-logs
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[12].type: accordion-item
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[12].children[0].id: records__rec_obs-health-route-logs__trg
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[12].children[0].type: accordion-trigger
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[12].children[0].children[0].id: records__rec_obs-health-route-logs__row
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[12].children[0].children[0].type: container
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[12].children[0].children[0].props.layout: horizontal
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[12].children[0].children[0].children[0].id: records__rec_obs-health-route-logs__badge
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[12].children[0].children[0].children[0].type: badge
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[12].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[12].children[0].children[0].children[0].text: observation
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[12].children[0].children[0].children[1].id: records__rec_obs-health-route-logs__summary
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[12].children[0].children[0].children[1].type: text
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[12].children[0].children[0].children[1].text: App logs: /health got 200 until 13:15, then health check requests got 404
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[12].children[1].id: records__rec_obs-health-route-logs__body
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[12].children[1].type: accordion-content
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[12].children[1].children[0].id: records__rec_obs-health-route-logs__desc
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[12].children[1].children[0].type: markdown
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[12].children[1].children[0].text: App logs in /shop/api/app, counted in 5-minute bins. GET /health returned 200 throughout: on 1.1.0 at 12:40, on 1.0.0 from 12:45, on 1.2.0 around 13:00–13:05, and on 1.0.0 again from 13:05 to 13:15. In the 13:15 bin the app logged 29 /health→200 alongside 31 unmatched-route ('GET other') 404s, and in the 13:20 bin 19 'GET other' 404s with no /health requests. This shows the health checker switched to an unknown path (/healthz) around 13:17, and that path returns 404 on shop-api 1.0.0.
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].id: records__rec_obs-earlier-episodes-separate
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].type: accordion-item
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[0].id: records__rec_obs-earlier-episodes-separate__trg
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[0].type: accordion-trigger
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[0].children[0].id: records__rec_obs-earlier-episodes-separate__row
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[0].children[0].type: container
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[0].children[0].props.layout: horizontal
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[0].children[0].children[0].id: records__rec_obs-earlier-episodes-separate__badge
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[0].children[0].children[0].type: badge
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[0].children[0].children[0].text: observation
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[0].children[0].children[1].id: records__rec_obs-earlier-episodes-separate__summary
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[0].children[0].children[1].type: text
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[0].children[0].children[1].text: Earlier 5xx/latency and unhealthy-host alarms are unrelated
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].id: records__rec_obs-earlier-episodes-separate__body
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].type: accordion-content
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].children[0].id: records__rec_obs-earlier-episodes-separate__desc
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].children[0].type: markdown
- `2026-12-10 18:53:46.910000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[13].children[1].children[0].text: The 5xx and latency alarms between 12:40 and 13:07 were a separate problem. Version 1.1.0 returned server errors, and 1.2.0 was killed for running out of memory at 13:04:30. Rollbacks to 1.0.0 at 12:49 and 13:07 fixed both. The earlier unhealthy-host alarms (11:04–11:15 and 11:42–11:55) weren't caused by target group changes, since the 13:17 call is the only ModifyTargetGroup since the stack created the group.
