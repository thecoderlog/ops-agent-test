# Ops Agent run: shop-api-unhealthy-hosts in ALARM since 13:20 UTC

status CANCELED · created 2026-12-10 13:20:13.636000+00:00 · updated 2026-12-10 13:24:45.135000+00:00 · executions 1 (ops1)
minutes from start: first root cause 3.32, investigation summary None

record types: finding 6, message 34, observation 9, preliminary_mitigation_summary 1, preliminary_mitigation_summary_md 1, symptom 4, ui_investigation_summary 15, utilization 30

## Findings (in order)
- `2026-12-10 18:51:04.998000+05:30` **hypothesis** Change to health-check path or app routes broke /healthz
- `2026-12-10 18:51:17.455000+05:30` **hypothesis** Health-check path changed to /healthz, which the app does not serve
- `2026-12-10 18:51:30.981000+05:30` **hypothesis** Health-check path changed to /healthz, which the app does not serve
- `2026-12-10 18:53:32.643000+05:30` **cause** Health-check path changed to /healthz, which the app does not serve (ruled_in_as_cause: Confirmed: /health checks returned 200 until 13:17:22. From 13:17:25 /healthz returned 404 about 12 times a minute, matching the health check rate. No shop-api version has a /healthz route, so the target was marked unhealthy (Target.ResponseCodeMismatch) and UnHealthyHostCount went from 0 to 1 at 13)
- `2026-12-10 18:53:32.678000+05:30` **root_cause** Unreviewed manual change to shop-api-tg health check path by shop-ops (ruled_in_as_cause: CloudTrail shows the change at 13:17:14, which matches the 13:17 UnHealthyHostCount transition.)
- `2026-12-10 18:53:32.747000+05:30` **cause** shop-api.service stopped at 11:39:09, causing the 11:39–11:51 outage

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[1].children[1].children[0].type: markdown
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[1].children[1].children[0].text: *Point the health check back at the route the app serves*

```bash
aws elbv2 modify-target-group --target-group-arn arn:aws:elasticloadbalancing:us-west-2:<account>:targetgroup/shop-api-tg/1df6dc1d79cf5e23 --health-check-path /health --region us-west-2
```
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].id: preliminary-mitigation-plan__step_post-validate
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].type: accordion-item
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].id: preliminary-mitigation-plan__step_post-validate__trg
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].type: accordion-trigger
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].children[0].id: preliminary-mitigation-plan__step_post-validate__row
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].children[0].type: container
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].children[0].props.layout: horizontal
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].children[0].children[0].id: preliminary-mitigation-plan__step_post-validate__phase
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].children[0].children[0].type: badge
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].children[0].children[0].text: post validate
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].children[0].children[1].id: preliminary-mitigation-plan__step_post-validate__label
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].children[0].children[1].type: text
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].children[0].children[1].text: 3. Verify recovery (watch about 5 min)
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[1].id: preliminary-mitigation-plan__step_post-validate__body
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[1].type: accordion-content
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[1].children[0].id: preliminary-mitigation-plan__step_post-validate__md
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[1].children[0].type: markdown
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[1].children[0].text: *Confirm the change applied and the target passes*

Confirm HealthCheckPath reads /health and describe-target-health shows the target healthy.

*Confirm the alarm clears*

Confirm HealthyHostCount is 1 and UnHealthyHostCount is 0 for at least 2 one-minute periods, and that alarm shop-api-unhealthy-hosts returns to OK.

*Confirm traffic is unaffected*

Confirm RequestCount stays at its normal level and ELB and target 5XX stay at 0.
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].id: preliminary-mitigation-plan__step_rollback
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].type: accordion-item
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].id: preliminary-mitigation-plan__step_rollback__trg
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].type: accordion-trigger
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].id: preliminary-mitigation-plan__step_rollback__row
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].type: container
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].props.layout: horizontal
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].id: preliminary-mitigation-plan__step_rollback__phase
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].type: badge
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].text: rollback
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[1].id: preliminary-mitigation-plan__step_rollback__label
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[1].type: text
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[1].text: 4. Revert to /healthz
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].id: preliminary-mitigation-plan__step_rollback__body
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].type: accordion-content
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].id: preliminary-mitigation-plan__step_rollback__md
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].type: markdown
- `2026-12-10 18:54:20.959000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].text: *Undo the change if /health checks cause unexpected harm*

```bash
aws elbv2 modify-target-group --target-group-arn arn:aws:elasticloadbalancing:us-west-2:<account>:targetgroup/shop-api-tg/1df6dc1d79cf5e23 --health-check-path /healthz --region us-west-2
```

**Risks:**
- Brings the unhealthy target and the alarm back
