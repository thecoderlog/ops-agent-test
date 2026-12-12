# Ops Agent run: shop-api-5xx in ALARM since 13:55 UTC

status CANCELED · created 2026-12-10 13:55:30.052000+00:00 · updated 2026-12-10 14:01:23.671000+00:00 · executions 1 (ops1)
minutes from start: first root cause 4.75, investigation summary None

record types: finding 2, investigation_gap 4, message 35, observation 18, preliminary_mitigation_summary 1, preliminary_mitigation_summary_md 1, symptom 3, ui_investigation_summary 12, utilization 31

## Findings (in order)
- `2026-12-10 19:30:15.199000+05:30` **root_cause** Manual DROP of orders_customer_recent_idx on shop-db at 13:52:16
- `2026-12-10 19:30:15.244000+05:30` **cause** shop-api DB connection pool exhausted, so every route times out after 5 s

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].id: preliminary-mitigation-plan__step_post-validate__trg
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].type: accordion-trigger
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].id: preliminary-mitigation-plan__step_post-validate__row
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].type: container
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].props.layout: horizontal
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].id: preliminary-mitigation-plan__step_post-validate__phase
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].type: badge
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[0].text: post validate
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[1].id: preliminary-mitigation-plan__step_post-validate__label
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[1].type: text
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[0].children[0].children[1].text: 4. Confirm the index is valid and the service has recovered
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].id: preliminary-mitigation-plan__step_post-validate__body
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].type: accordion-content
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].id: preliminary-mitigation-plan__step_post-validate__md
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].type: markdown
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].text: *Confirm the rebuilt index is valid*

```bash
SELECT indisvalid FROM pg_index WHERE indexrelid='orders_customer_recent_idx'::regclass;
```

*Verify that the queries use the index and the service recovers*

Check that EXPLAIN of the customer_orders query uses an Index Scan on orders_customer_recent_idx. Over the 10 minutes after the index turns valid, check that: shop-db connections drop back to about 2, CPU to about 5–10% and ReadIOPS to about 10–15; target 2xx returns to about 1,140/min; ELB 4xx and 5xx return to about 0; p99 latency is below 0.1 s; and alarm shop-api-5xx is OK.

*Clear a stuck connection pool if 500s continue*

```bash
systemctl restart shop-api
```

**Risks:**
- It is the only target, so the restart causes a short outage of a few seconds.

**Advisory:**
- Run it only if shop-db has recovered but shop-api still returns 500s after 5 minutes.
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].id: preliminary-mitigation-plan__step_rollback
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].type: accordion-item
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].id: preliminary-mitigation-plan__step_rollback__trg
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].type: accordion-trigger
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].id: preliminary-mitigation-plan__step_rollback__row
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].type: container
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].props.layout: horizontal
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[0].id: preliminary-mitigation-plan__step_rollback__phase
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[0].type: badge
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[0].text: rollback
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[1].id: preliminary-mitigation-plan__step_rollback__label
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[1].type: text
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[1].text: 5. Drop the index if the build causes new harm
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].id: preliminary-mitigation-plan__step_rollback__body
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].type: accordion-content
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].children[0].id: preliminary-mitigation-plan__step_rollback__md
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].children[0].type: markdown
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].children[0].text: *Remove the index if the build harms shop-db*

```bash
DROP INDEX CONCURRENTLY IF EXISTS orders_customer_recent_idx;
```

**Risks:**
- Dropping the index brings the current outage back.

**Advisory:**
- Use it only if the build causes new harm, such as running out of storage or memory. If the build fails, drop the INVALID index the same way and retry.
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].id: preliminary-mitigation-plan__ccs
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].type: markdown
- `2026-12-10 19:30:49.043000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].text: ### Code change specification

**1. Declare orders_customer_recent_idx in versioned schema migrations and stop ad-hoc DDL against shop-db**

Schema changes should go through reviewed migrations, not manual SSM commands.

Acceptance criteria:
- Schema drops go through a reviewed migration, and the check names the queries that use the index.
- The shop-ops SSM path no longer runs raw DDL.

**2. Make the shop-api alarm see this kind of outage**

The current 5xx alarm misses failures that show at the ALB as ELB 4xx.

Acceptance criteria:
- An alarm on successful-request ratio or p99 latency (or one that includes HTTPCode_ELB_4XX_Count) fires within 2 minutes when about 90% of requests time out at about 5 s.
- `2026-12-10 19:30:49.091000+05:30` observation · title: Incident still ongoing at 13:58–13:59
