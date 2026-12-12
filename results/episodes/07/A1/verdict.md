# Ops Agent run: shop-api-5xx in ALARM since 16:03 UTC

status CANCELED · created 2026-12-10 16:03:31.905000+00:00 · updated 2026-12-10 16:08:01.989000+00:00 · executions 1 (ops1)
minutes from start: first root cause 4.4, investigation summary None

record types: finding 3, investigation_gap 3, message 31, observation 13, preliminary_mitigation_summary 1, preliminary_mitigation_summary_md 1, symptom 2, ui_investigation_summary 15, utilization 28

## Findings (in order)
- `2026-12-10 21:37:55.716000+05:30` **root_cause** Manual revoke of shop-db-sg tcp/5432 ingress cut shop-api off from shop-db
- `2026-12-10 21:37:55.760000+05:30` **cause** /health doesn't test the database, so the target stays healthy
- `2026-12-10 21:37:55.832000+05:30` **cause** shop-api-5xx alarm undercounts this outage

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 21:37:55.668000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].text: rollback
- `2026-12-10 21:37:55.668000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[1].id: preliminary-mitigation-plan__step_rollback__label
- `2026-12-10 21:37:55.668000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[1].type: text
- `2026-12-10 21:37:55.668000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[1].text: 4. Remove the re-added rule
- `2026-12-10 21:37:55.668000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].id: preliminary-mitigation-plan__step_rollback__body
- `2026-12-10 21:37:55.668000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].type: accordion-content
- `2026-12-10 21:37:55.668000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].id: preliminary-mitigation-plan__step_rollback__md
- `2026-12-10 21:37:55.668000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].type: markdown
- `2026-12-10 21:37:55.668000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].text: *Undo the rule addition exactly*

```bash
aws ec2 revoke-security-group-ingress --region us-west-2 --group-id sg-03dbdc3086e942538 --security-group-rule-ids <SecurityGroupRuleId returned by step 2>
```

**Risks:**
- Puts the group back to having no inbound rules, which brings the full outage back. Use it only if re-adding the rule causes harm worse than the outage, such as the database being overloaded by connections.
- `2026-12-10 21:37:55.668000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].id: preliminary-mitigation-plan__ccs
- `2026-12-10 21:37:55.668000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].type: markdown
- `2026-12-10 21:37:55.668000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].text: ### Code change specification

**1. Make the /health check of shop-api fail when the database cannot be reached**

The target stayed healthy throughout this outage, so nothing flagged it as unhealthy.

Acceptance criteria:
- With port 5432 blocked, /health returns something other than 200 within the target group's health-check timeout.
- With the database reachable, it returns 200.
- `2026-12-10 21:37:55.716000+05:30` finding · type: finding
- `2026-12-10 21:37:55.716000+05:30` finding · id: finding-sg-revoke
- `2026-12-10 21:37:55.716000+05:30` finding · title: Manual revoke of shop-db-sg tcp/5432 ingress cut shop-api off from shop-db
- `2026-12-10 21:37:55.716000+05:30` finding · description: At 2026-12-10T15:59:26Z IAM user shop-ops (arn:aws:iam::<account>:user/shop-ops), using a boto3 script on macOS, ran RevokeSecurityGroupIngress on shop-db-sg (sg-03dbdc3086e942538). This deleted rule sgr-0ff91e9e2181cfcba ('shop-api to PostgreSQL', tcp/5432 from shop-app-sg sg-05c018e9c2b62e034), the group's only inbound rule. The group still has no inbound rules. Instance i-0b19fc64fb36eadd0 is in shop-app-sg, so it can't connect to shop-db on 5432. From 16:00:05 every DB route fails after ~5 s with 'timeout exceeded when trying to connect' (6,383 by 16:05:41) and returns HTTP 500. shop-db itself is healthy (~4% CPU; connections fell 2→1 at 16:00). No ticket or planned change was found, and this was the only change to the group since 11:00. The rule came from CloudFormation stack shop-prod (DbIngressFromApp), so the stack has drifted from its template.
- `2026-12-10 21:37:55.716000+05:30` finding · related_resources[0]: shop-db-sg
- `2026-12-10 21:37:55.716000+05:30` finding · related_resources[1]: shop-app-sg
- `2026-12-10 21:37:55.716000+05:30` finding · related_resources[2]: shop-db
- `2026-12-10 21:37:55.716000+05:30` finding · related_resources[3]: shop-api
- `2026-12-10 21:37:55.716000+05:30` finding · related_resources[4]: shop-prod
- `2026-12-10 21:37:55.716000+05:30` finding · finding_type: root_cause
- `2026-12-10 21:37:55.760000+05:30` finding · type: finding
- `2026-12-10 21:37:55.760000+05:30` finding · id: finding-health-check-no-db
- `2026-12-10 21:37:55.760000+05:30` finding · title: /health doesn't test the database, so the target stays healthy
- `2026-12-10 21:37:55.760000+05:30` finding · description: The /health check on shop-api-tg doesn't verify DB connectivity. It keeps reporting i-0b19fc64fb36eadd0 healthy during the outage, so the ALB keeps routing traffic to it and no unhealthy-host alarm fires.
- `2026-12-10 21:37:55.760000+05:30` finding · related_resources[0]: shop-api-tg
- `2026-12-10 21:37:55.760000+05:30` finding · related_resources[1]: shop-api
- `2026-12-10 21:37:55.760000+05:30` finding · finding_type: cause
- `2026-12-10 21:37:55.832000+05:30` finding · type: finding
- `2026-12-10 21:37:55.832000+05:30` finding · id: finding-alarm-undercounts
- `2026-12-10 21:37:55.832000+05:30` finding · title: shop-api-5xx alarm undercounts this outage
- `2026-12-10 21:37:55.832000+05:30` finding · description: Most failed requests don't show up as 5xx. Clients give up before the 5 s timeout, so those requests land in HTTPCode_ELB_4XX_Count (0 → ~1,000–1,150/min). As a result shop-api-5xx returned to OK at 16:04:22 while the outage continued.
- `2026-12-10 21:37:55.832000+05:30` finding · related_resources[0]: shop-api-5xx
- `2026-12-10 21:37:55.832000+05:30` finding · related_resources[1]: shop-api-alb
- `2026-12-10 21:37:55.832000+05:30` finding · finding_type: cause
- `2026-12-10 21:37:55.871000+05:30` investigation_gap · title: Why the rule was removed is unknown
- `2026-12-10 21:37:55.944000+05:30` investigation_gap · title: 13:33–14:03 episode not investigated
- `2026-12-10 21:37:55.981000+05:30` investigation_gap · title: shop-ops SSM SendCommand calls not examined
- `2026-12-10 21:37:56.023000+05:30` observation · title: Alarm states at 16:06: shop-api-5xx and latency-p95 in ALARM
