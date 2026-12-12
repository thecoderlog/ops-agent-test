# Ops Agent run: shop-api-5xx in ALARM since 12:42 UTC

status CANCELED · created 2026-12-10 12:42:26.377000+00:00 · updated 2026-12-10 12:48:54.362000+00:00 · executions 1 (ops1)
minutes from start: first root cause 5.4, investigation summary None

record types: finding 6, investigation_gap 2, message 44, observation 14, preliminary_mitigation_summary 1, preliminary_mitigation_summary_md 1, symptom 1, ui_investigation_summary 21, utilization 40

## Findings (in order)
- `2026-12-10 18:13:58.826000+05:30` **hypothesis** shop-api 1.1.0 deploy via SSM at 12:39:42
- `2026-12-10 18:14:54.424000+05:30` **hypothesis** shop-api 1.1.0 deploy via SSM at 12:39:42
- `2026-12-10 18:17:50.143000+05:30` **root_cause** shop-api 1.1.0 regression: placeOrder TypeError fails every POST /orders
- `2026-12-10 18:17:50.146000+05:30` **cause** shop-api 1.1.0 deploy via SSM at 12:39:42 (ruled_in_as_cause: Investigation confirmed: POST /orders began failing with TypeError at server.js:322 within 0.6s of the 1.1.0 deploy finishing (12:39:45.218); no other changes in CloudTrail; 1.0.0 had no 500s on POST /orders.)
- `2026-12-10 18:17:50.185000+05:30` **cause** Manual single-instance deploy with /health-only check let the bad release take 100% of traffic
- `2026-12-10 18:17:50.226000+05:30` **hypothesis** Orders likely committed in shop-db but reported to customers as failed

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].type: accordion-item
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].id: preliminary-mitigation-plan__step_post-validate__trg
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].type: accordion-trigger
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].id: preliminary-mitigation-plan__step_post-validate__row
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].type: container
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].props.layout: horizontal
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].id: preliminary-mitigation-plan__step_post-validate__phase
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].type: badge
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].text: post validate
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[1].id: preliminary-mitigation-plan__step_post-validate__label
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[1].type: text
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[1].text: 4. Verify recovery (watch 10–15 min)
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].id: preliminary-mitigation-plan__step_post-validate__body
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].type: accordion-content
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].id: preliminary-mitigation-plan__step_post-validate__md
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].type: markdown
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].text: *Confirm 1.0.0 is live and in service*

Check that /opt/shop/current points to /opt/shop/releases/1.0.0 and that the target is healthy in shop-api-tg.

*Confirm errors and latency are back to baseline*

Check that HTTPCode_Target_5XX_Count + HTTPCode_ELB_5XX_Count stays at or below 10/min in every full minute after the restart, that RequestCount stays at ~1,200/min, and that p99 TargetResponseTime is back near 0.01 s.

*Confirm order placement has recovered*

In /shop/api/app, check that POST /orders returns 201s again (409s at the earlier rate are normal) with no new 500s or TypeErrors, and that the shop-api-5xx alarm returns to OK.
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].id: preliminary-mitigation-plan__step_rollback
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].type: accordion-item
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].id: preliminary-mitigation-plan__step_rollback__trg
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].type: accordion-trigger
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].id: preliminary-mitigation-plan__step_rollback__row
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].type: container
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].props.layout: horizontal
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[0].id: preliminary-mitigation-plan__step_rollback__phase
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[0].type: badge
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[0].text: rollback
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[1].id: preliminary-mitigation-plan__step_rollback__label
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[1].type: text
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[1].text: 5. Undo the rollback
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].id: preliminary-mitigation-plan__step_rollback__body
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].type: accordion-content
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].children[0].id: preliminary-mitigation-plan__step_rollback__md
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].children[0].type: markdown
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].children[0].text: *Return to 1.1.0 only if 1.0.0 turns out worse*

```bash
aws ssm send-command --region us-west-2 --instance-ids i-0b19fc64fb36eadd0 \
  --document-name AWS-RunShellScript --comment "redeploy shop-api 1.1.0" \
  --parameters 'commands=["/opt/shop/bin/deploy.sh 1.1.0"]'
```

**Risks:**
- Brings the order outage back

**Advisory:**
- Use this only if 1.0.0 is worse, for example if it can't read data written by 1.1.0. If that happens, escalate to shop-ops for a forward fix rather than staying on 1.1.0.
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].id: preliminary-mitigation-plan__ccs
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].type: markdown
- `2026-12-10 18:18:36.463000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].text: ### Code change specification

**1. Fix 1.1.0 so POST /orders no longer throws TypeError at server.js:322 in placeOrder, and restore latency to 1.0.0 levels**

POST /orders throws "TypeError: Cannot read properties of undefined (reading 'get')" inside the Array.map over the order items in placeOrder. Whether the cause is a code bug or a missing dependency (schema or config) is still open, because no repository is connected.

Acceptance criteria:
- POST /orders returns 201 or 409 at the 1.0.0 rate, with zero 500s
- Average GET /products/:sku latency is about 6.5 ms and ALB p99 is about 0.01 s, at about 1,200 requests/min
- No 5 s timeouts on GET routes
- The deploy's health check exercises an order-placement path, not just /health
