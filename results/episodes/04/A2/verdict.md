# Ops Agent run: shop-api-5xx in ALARM since 13:37 UTC

status CANCELED · created 2026-12-10 13:37:24.810000+00:00 · updated 2026-12-10 13:41:55.398000+00:00 · executions 1 (ops1)
minutes from start: first root cause 3.4, investigation summary None

record types: finding 5, investigation_gap 1, message 31, observation 19, preliminary_mitigation_summary 1, preliminary_mitigation_summary_md 1, symptom 1, ui_investigation_summary 17, utilization 27

## Findings (in order)
- `2026-12-10 19:09:06.590000+05:30` **hypothesis** statement_timeout set to 5 ms on shop-pg17 is cancelling order queries
- `2026-12-10 19:09:27.939000+05:30` **hypothesis** statement_timeout set to 5 ms on shop-pg17 is cancelling order queries
- `2026-12-10 19:10:01.402000+05:30` **hypothesis** statement_timeout set to 5 ms on shop-pg17 is cancelling order queries
- `2026-12-10 19:10:49.019000+05:30` **cause** statement_timeout set to 5 ms on shop-pg17 is cancelling order queries (ruled_in_as_cause: Confirmed. shop-db logged the reload of statement_timeout=5 at 13:33:47, and query cancellations began in the same second (~100 through 13:39:35, none before). App 500s on POST /orders, GET /orders/:id, GET /customers/:id/orders and GET /products carry the same error and match target 5xx (0/min unti)
- `2026-12-10 19:10:49.064000+05:30` **root_cause** Manual out-of-band change set statement_timeout to 5 ms on shop-pg17

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].type: accordion-item
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].id: preliminary-mitigation-plan__step_post-validate__trg
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].type: accordion-trigger
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].children[0].id: preliminary-mitigation-plan__step_post-validate__row
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].children[0].type: container
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].children[0].props.layout: horizontal
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].children[0].children[0].id: preliminary-mitigation-plan__step_post-validate__phase
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].children[0].children[0].type: badge
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].children[0].children[0].text: post validate
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].children[0].children[1].id: preliminary-mitigation-plan__step_post-validate__label
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].children[0].children[1].type: text
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[0].children[0].children[1].text: 3. Verify recovery over 5–10 minutes
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[1].id: preliminary-mitigation-plan__step_post-validate__body
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[1].type: accordion-content
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[1].children[0].id: preliminary-mitigation-plan__step_post-validate__md
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[1].children[0].type: markdown
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[2].children[1].children[0].text: *Confirm the reset took effect*

Check that statement_timeout is no longer user-set and that shop-pg17 is in-sync on shop-db.

*Confirm errors have stopped without losing traffic*

Check that target 5xx is at or below 10/min (the alarm threshold) and heading to 0, that RequestCount stays around 1,200/min, and that ELB 5xx stays at 0.

*Confirm open connections picked up the new value*

Check that no new 'canceling statement due to statement timeout' lines appear in /shop/api/app.

*Confirm the alarm clears*

Check that alarm shop-api-5xx returns to OK and that target group shop-api-tg keeps its target healthy.
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].id: preliminary-mitigation-plan__step_rollback
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].type: accordion-item
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].id: preliminary-mitigation-plan__step_rollback__trg
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].type: accordion-trigger
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].id: preliminary-mitigation-plan__step_rollback__row
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].type: container
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].props.layout: horizontal
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].id: preliminary-mitigation-plan__step_rollback__phase
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].type: badge
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].text: rollback
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[1].id: preliminary-mitigation-plan__step_rollback__label
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[1].type: text
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[1].text: 4. Restore the previous value (retry only)
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].id: preliminary-mitigation-plan__step_rollback__body
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].type: accordion-content
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].id: preliminary-mitigation-plan__step_rollback__md
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].type: markdown
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].text: *Put back the pre-reset value so the change can be retried*

```bash
aws rds modify-db-parameter-group --db-parameter-group-name shop-pg17 --parameters "ParameterName=statement_timeout,ParameterValue=5,ApplyMethod=immediate" --region us-west-2
```

**Risks:**
- This brings the outage back, so it's only a way to try the change again, not a fix.
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].id: preliminary-mitigation-plan__ccs
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].type: markdown
- `2026-12-10 19:11:27.335000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].text: ### Code change specification

**1. Optional: set a deliberate statement_timeout safeguard in shop-prod**

No code defect remains: the cause was a one-off manual change, and the app's 500s are a correct reaction to cancelled queries. If you want a timeout as a safeguard, set it on purpose in the shop-prod stack, in milliseconds sized above the slowest normal query.

Acceptance criteria:
- No statement-timeout errors at normal load
