# Ops Agent run: shop-api-5xx in ALARM since 12:42 UTC

status CANCELED · created 2026-12-10 12:42:27.325000+00:00 · updated 2026-12-10 12:47:51.609000+00:00 · executions 1 (ops1)
minutes from start: first root cause 4.14, investigation summary None

record types: finding 9, investigation_gap 3, message 32, observation 14, preliminary_mitigation_summary 1, preliminary_mitigation_summary_md 1, symptom 2, ui_investigation_summary 14, utilization 27

## Findings (in order)
- `2026-12-10 18:14:23.271000+05:30` **hypothesis** shop-api 1.1.0 deploy at 12:39 causing target 5xx
- `2026-12-10 18:14:23.311000+05:30` **hypothesis** shop-api process stopped at 11:39, causing the ELB 5xx outage
- `2026-12-10 18:14:37.695000+05:30` **hypothesis** shop-api 1.1.0 deploy at 12:39 causing target 5xx
- `2026-12-10 18:15:12.198000+05:30` **cause** Planned 'maintenance: stop shop-api' at 11:39 caused the ELB 5xx outage (ruled_in_as_cause: The SSM command history shows a deliberate stop at 11:39:09 and a start at 11:51:56. These match the window when HealthyHostCount was 0 and ELB 5xx were present.)
- `2026-12-10 18:15:12.239000+05:30` **hypothesis** shop-api 1.1.0 deploy at 12:39 causing target 5xx
- `2026-12-10 18:15:44.889000+05:30` **hypothesis** shop-api 1.1.0 deploy at 12:39 causing target 5xx
- `2026-12-10 18:16:35.592000+05:30` **cause** shop-api 1.1.0 deploy at 12:39 causing target 5xx (ruled_in_as_cause: On 1.0.0, POST /orders returned 7,206×201 and no 5xx. On 1.1.0 it returned 916×500 and no successes, starting the moment the 12:39:42 deploy went live. Traffic stayed flat and the host stayed healthy.)
- `2026-12-10 18:16:35.635000+05:30` **root_cause** Code regression in shop-api 1.1.0 placeOrder (server.js:322)
- `2026-12-10 18:16:35.673000+05:30` **hypothesis** DB connection pool exhaustion driving the 5xx (ruled_out: The burst lasted only 6 s and did not grow. The same kind of burst happened at 11:27 on 1.0.0 when traffic ramped up. shop-db connections stayed at 2–3, and the RDS logs show no errors. This gives no sign of a leak driving the ongoing 5xx.)

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].type: accordion-item
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].id: preliminary-mitigation-plan__step_post-validate__trg
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].type: accordion-trigger
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].id: preliminary-mitigation-plan__step_post-validate__row
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].type: container
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].props.layout: horizontal
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].id: preliminary-mitigation-plan__step_post-validate__phase
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].type: badge
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].text: post validate
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[1].id: preliminary-mitigation-plan__step_post-validate__label
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[1].type: text
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[1].text: 4. Verify recovery (5–10 min)
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].id: preliminary-mitigation-plan__step_post-validate__body
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].type: accordion-content
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].id: preliminary-mitigation-plan__step_post-validate__md
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].type: markdown
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].text: *Confirm 1.0.0 is serving*

The target is healthy in shop-api-tg, and /shop/api/system shows "shop-api 1.0.0 is up".

*Confirm order placement works again*

/shop/api/app shows version 1.0.0 with POST /orders returning non-5xx, and the "timeout exceeded when trying to connect" errors stop.

*Confirm the alarm clears and the system is stable*

Target 5xx plus ELB 5xx stays ≤10/min after the restart minute, RequestCount stays ~1,200/min, alarm shop-api-5xx returns to OK, and shop-db DatabaseConnections stays at 2–3.
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].id: preliminary-mitigation-plan__step_rollback
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].type: accordion-item
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].id: preliminary-mitigation-plan__step_rollback__trg
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].type: accordion-trigger
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].id: preliminary-mitigation-plan__step_rollback__row
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].type: container
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].props.layout: horizontal
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[0].id: preliminary-mitigation-plan__step_rollback__phase
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[0].type: badge
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[0].text: rollback
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[1].id: preliminary-mitigation-plan__step_rollback__label
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[1].type: text
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[1].text: 5. Roll forward if 1.0.0 fails
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].id: preliminary-mitigation-plan__step_rollback__body
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].type: accordion-content
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].children[0].id: preliminary-mitigation-plan__step_rollback__md
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].children[0].type: markdown
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].children[0].text: *Return to a serving state*

If 1.0.0 fails to start or 5xx get worse, re-run the 1.1.0 deploy procedure (same script as SSM 6644bc01-4eb7-4911-b4a9-9e9eadd390b8) and escalate to shop-ops.

**Risks:**
- Brings back the POST /orders failures

**Advisory:**
- Orders that failed between 12:39:46 and the rollback are not replayed automatically; clients have to retry them
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].id: preliminary-mitigation-plan__ccs
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].type: markdown
- `2026-12-10 18:17:06.290000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].text: ### Code change specification

**1. Fix the placeOrder regression in shop-api 1.1.0**

placeOrder (src/server.js:322, inside Array.map) calls .get on an undefined value and returns HTTP 500 for every POST /orders.

Acceptance criteria:
- POST /orders requests that succeed on 1.0.0 also succeed on the fixed 1.1.x
- An unhandled error in placeOrder returns the DB connection to the pool
- A test covers the input shape that triggers the TypeError
- Zero placeOrder TypeErrors at ~1,200 req/min before the fixed release goes to production
