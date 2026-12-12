# Ops Agent run: shop-api-5xx in ALARM since 16:22 UTC

status CANCELED · created 2026-12-10 16:22:27.451000+00:00 · updated 2026-12-10 16:26:22.703000+00:00 · executions 1 (ops1)
minutes from start: first root cause 3.65, investigation summary None

record types: finding 4, investigation_gap 3, message 31, observation 12, preliminary_mitigation_summary 1, preliminary_mitigation_summary_md 1, symptom 3, ui_investigation_summary 11, utilization 28

## Findings (in order)
- `2026-12-10 21:54:25.576000+05:30` **hypothesis** db.shop.internal CNAME repointed to the nonexistent shop-db-2024
- `2026-12-10 21:54:37.364000+05:30` **hypothesis** db.shop.internal CNAME repointed to the nonexistent shop-db-2024
- `2026-12-10 21:55:40.895000+05:30` **cause** db.shop.internal CNAME repointed to the nonexistent shop-db-2024 (ruled_in_as_cause: The investigation confirmed it. The 16:18:43 manual UPSERT points db.shop.internal at a nonexistent RDS endpoint. ENOTFOUND errors began at 16:19:14, and every DB-backed route returns 500.)
- `2026-12-10 21:56:06.587000+05:30` **root_cause** Manual, unreviewed Route 53 change by shop-ops, out of step with the shop-prod stack

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].type: accordion-content
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].id: preliminary-mitigation-plan__step_post-validate__md
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].type: markdown
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[3].children[1].children[0].text: *Confirm the API has recovered and the database is healthy*

Watch for each of these:
- ALB target 5xx back near the baseline of about 10/min.
- Request count steady at about 1,200/min.
- ENOTFOUND errors in /shop/api/app stop.
- shop-db DatabaseConnections and CPU stay normal.
- Latency near normal (about 5 ms; a small rise is expected).
- The shop-api-5xx alarm returns to OK.
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].id: preliminary-mitigation-plan__step_rollback
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].type: accordion-item
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].id: preliminary-mitigation-plan__step_rollback__trg
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].type: accordion-trigger
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].id: preliminary-mitigation-plan__step_rollback__row
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].type: container
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].props.layout: horizontal
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[0].id: preliminary-mitigation-plan__step_rollback__phase
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[0].type: badge
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[0].text: rollback
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[1].id: preliminary-mitigation-plan__step_rollback__label
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[1].type: text
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[0].children[0].children[1].text: 5. Restore the previous record if needed
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].id: preliminary-mitigation-plan__step_rollback__body
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].type: accordion-content
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].children[0].id: preliminary-mitigation-plan__step_rollback__md
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].children[0].type: markdown
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[1].children[4].children[1].children[0].text: *Undo the revert if pointing at shop-db causes worse harm*

Run the same UPSERT with value shop-db-2024.cz6kmguew3yh.us-west-2.rds.amazonaws.com, TTL 60.

**Risks:**
- This brings the outage back. Use it only if pointing at shop-db causes worse harm, such as the database overloading.
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].id: preliminary-mitigation-plan__ccs
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].type: markdown
- `2026-12-10 21:56:06.544000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].text: ### Code change specification

**1. Manage the shop.internal private zone records in IaC**

The defect is in configuration, not code. Manage db.shop.internal in IaC, set to shop-db.cz6kmguew3yh.us-west-2.rds.amazonaws.com.

Acceptance criteria:
- Running the IaC brings back that value if someone changes it by hand.
- Any change to the record goes through review.
- The pipeline fails a change whose CNAME target does not resolve to an existing RDS endpoint.
- `2026-12-10 21:56:06.587000+05:30` finding · type: finding
- `2026-12-10 21:56:06.587000+05:30` finding · id: finding-manual-dns-change-out-of-band
- `2026-12-10 21:56:06.587000+05:30` finding · title: Manual, unreviewed Route 53 change by shop-ops, out of step with the shop-prod stack
- `2026-12-10 21:56:06.587000+05:30` finding · description: At 16:18:43 UTC the IAM user shop-ops (arn:aws:iam::<account>:user/shop-ops) made the change by hand. It was a ChangeResourceRecordSets call from boto3 on macOS at <ip>, with the comment 'point db.shop.internal at shop-db-2024'. It moved db.shop.internal in zone Z09056839F6DSSSSI1RD away from the value that CloudFormation stack shop-prod (DbRecord) created at 11:05:30: shop-db.cz6kmguew3yh.us-west-2.rds.amazonaws.com. The new target, shop-db-2024, was never created. No ticket or note explains the change.
- `2026-12-10 21:56:06.587000+05:30` finding · related_resources[0]: db.shop.internal
- `2026-12-10 21:56:06.587000+05:30` finding · related_resources[1]: shop.internal
- `2026-12-10 21:56:06.587000+05:30` finding · related_resources[2]: shop-prod
- `2026-12-10 21:56:06.587000+05:30` finding · related_resources[3]: shop-ops
- `2026-12-10 21:56:06.587000+05:30` finding · finding_type: root_cause
- `2026-12-10 21:56:06.628000+05:30` investigation_gap · title: Intent behind the shop-db-2024 change is unknown
- `2026-12-10 21:56:06.668000+05:30` investigation_gap · title: Name lookup not checked from the instance
- `2026-12-10 21:56:06.707000+05:30` investigation_gap · title: Earlier alarm episodes not investigated
- `2026-12-10 21:56:06.747000+05:30` observation · title: shop-prod stack created db.shop.internal pointing at shop-db
- `2026-12-10 21:56:06.788000+05:30` observation · title: shop-db has plenty of capacity for reconnects
