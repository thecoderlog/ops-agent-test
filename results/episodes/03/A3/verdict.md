# Ops Agent run: shop-api-unhealthy-hosts in ALARM since 13:20 UTC

status CANCELED · created 2026-12-10 13:20:14.480000+00:00 · updated 2026-12-10 13:24:28.409000+00:00 · executions 1 (ops1)
minutes from start: first root cause 2.91, investigation summary None

record types: finding 2, message 32, observation 8, preliminary_mitigation_summary 1, preliminary_mitigation_summary_md 1, symptom 3, ui_investigation_summary 12, utilization 28

## Findings (in order)
- `2026-12-10 18:53:08.939000+05:30` **root_cause** Manual health check path change to /healthz, which shop-api 1.0.0 does not serve
- `2026-12-10 18:53:23.398000+05:30` **cause** Maintenance stop of shop-api caused the 11:39–11:51 outage

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].type: accordion-item
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].id: preliminary-mitigation-plan__step_post-validate__trg
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].type: accordion-trigger
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].id: preliminary-mitigation-plan__step_post-validate__row
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].type: container
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].props.layout: horizontal
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].id: preliminary-mitigation-plan__step_post-validate__phase
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].type: badge
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].text: post validate
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[1].id: preliminary-mitigation-plan__step_post-validate__label
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[1].type: text
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[1].text: 4. Verify recovery
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].id: preliminary-mitigation-plan__step_post-validate__body
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].type: accordion-content
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].id: preliminary-mitigation-plan__step_post-validate__md
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].type: markdown
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].text: *Confirm the target is healthy and the alarm has cleared*

About 1–3 min after the change, confirm the target is healthy, UnHealthyHostCount=0 and HealthyHostCount=1 for at least 3 one-minute periods, alarm shop-api-unhealthy-hosts is OK, HTTPCode_Target_2XX is about 1,130/min, and ELB/Target 5XX is 0.
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].id: preliminary-mitigation-plan__step_rollback
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].type: accordion-item
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].id: preliminary-mitigation-plan__step_rollback__trg
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].type: accordion-trigger
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].id: preliminary-mitigation-plan__step_rollback__row
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].type: container
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].props.layout: horizontal
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[0].id: preliminary-mitigation-plan__step_rollback__phase
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[0].type: badge
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[0].text: rollback
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[1].id: preliminary-mitigation-plan__step_rollback__label
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[1].type: text
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[1].text: 5. Revert to /healthz (retry only)
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].id: preliminary-mitigation-plan__step_rollback__body
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].type: accordion-content
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].children[0].id: preliminary-mitigation-plan__step_rollback__md
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].children[0].type: markdown
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].children[0].text: *Restore the prior setting*

```bash
aws elbv2 modify-target-group --target-group-arn arn:aws:elasticloadbalancing:us-west-2:<account>:targetgroup/shop-api-tg/1df6dc1d79cf5e23 --health-check-path /healthz --region us-west-2
```

**Risks:**
- Restores the failing setting and the unhealthy target; use only to retry
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].id: preliminary-mitigation-plan__ccs
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].type: markdown
- `2026-12-10 18:54:00.287000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].text: ### Code change specification

**1. Move the health check to /healthz only through the shop-prod CloudFormation template, and only after a shop-api version that serves /healthz is running on every target.**

Prevent out-of-band health check changes from drifting away from what the app serves.

Acceptance criteria:
- The template's TargetGroup HealthCheckPath matches the path the deployed app version serves, and returns 200 on it
- A drift check on shop-prod shows no drift on TargetGroup
- After any path change, UnHealthyHostCount stays 0
