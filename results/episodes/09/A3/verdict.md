# Ops Agent run: shop-api-5xx in ALARM since 16:40 UTC

status CANCELED · created 2026-12-10 16:40:25.622000+00:00 · updated 2026-12-10 16:44:03.946000+00:00 · executions 1 (ops1)
minutes from start: first root cause 3.56, investigation summary None

record types: finding 2, investigation_gap 1, message 27, observation 12, symptom 3, ui_investigation_summary 10, utilization 25

## Findings (in order)
- `2026-12-10 22:13:59.341000+05:30` **root_cause** Password rotation left shop-api using the old shop_app password
- `2026-12-10 22:13:59.381000+05:30` **cause** /health check does not test the database, so the ALB keeps routing to the failing target

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 22:13:59.302000+05:30` ui_investigation_summary · content.children[4].children[0].children[0].text: Agent tasks
- `2026-12-10 22:13:59.302000+05:30` ui_investigation_summary · content.children[4].children[1].id: task-list__body
- `2026-12-10 22:13:59.302000+05:30` ui_investigation_summary · content.children[4].children[1].type: card-content
- `2026-12-10 22:13:59.302000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].id: task-list__task_propose-mitigation
- `2026-12-10 22:13:59.302000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].type: container
- `2026-12-10 22:13:59.302000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].props.layout: horizontal
- `2026-12-10 22:13:59.302000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].id: task-list__task_propose-mitigation__status
- `2026-12-10 22:13:59.302000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].type: badge
- `2026-12-10 22:13:59.302000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].props.variant: info
- `2026-12-10 22:13:59.302000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[0].text: running
- `2026-12-10 22:13:59.302000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[1].id: task-list__task_propose-mitigation__text
- `2026-12-10 22:13:59.302000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[1].type: text
- `2026-12-10 22:13:59.302000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[1].text: Propose a mitigation for the shop-api-5xx alarm — Reviewed SSM history and secret versions; drafting the plan
- `2026-12-10 22:13:59.341000+05:30` finding · type: finding
- `2026-12-10 22:13:59.341000+05:30` finding · id: finding-stale-db-credential
- `2026-12-10 22:13:59.341000+05:30` finding · title: Password rotation left shop-api using the old shop_app password
- `2026-12-10 22:13:59.341000+05:30` finding · description: At 16:37:08 UTC IAM user shop-ops put a new password in secret `shop/db/app`. At 16:37:09 SSM command 9ae6378d-d904-4adf-8e9a-edac25d695e1 ("rotate shop_app database password") ran on i-0b19fc64fb36eadd0 and applied it to the shop_app role on RDS shop-db (ALTER ROLE logged at 16:37:11, status Success). shop-api reads `shop/db/app` only at start. It last started at 13:07:42 and was not restarted after the rotation, so it still uses the old password. From 16:37:32 every DB-backed request fails with `password authentication failed for user "shop_app"` and returns HTTP 500. The rotation procedure has no restart or reload step, and the app does not re-read the secret when a login fails.
- `2026-12-10 22:13:59.341000+05:30` finding · supporting_observations[0]: obs-ssm-sendcommand-1637
- `2026-12-10 22:13:59.341000+05:30` finding · supporting_observations[1]: obs-rds-alter-role
- `2026-12-10 22:13:59.341000+05:30` finding · supporting_observations[2]: obs-app-db-auth-failures
- `2026-12-10 22:13:59.341000+05:30` finding · supporting_observations[3]: obs-app-last-start
- `2026-12-10 22:13:59.341000+05:30` finding · supporting_observations[4]: obs-ssm-command-history
- `2026-12-10 22:13:59.341000+05:30` finding · supporting_observations[5]: obs-error-breakdown-by-window
- `2026-12-10 22:13:59.341000+05:30` finding · related_resources[0]: shop-api
- `2026-12-10 22:13:59.341000+05:30` finding · related_resources[1]: shop-db
- `2026-12-10 22:13:59.341000+05:30` finding · related_resources[2]: shop/db/app
- `2026-12-10 22:13:59.341000+05:30` finding · related_resources[3]: shop-api-1
- `2026-12-10 22:13:59.341000+05:30` finding · finding_type: root_cause
- `2026-12-10 22:13:59.381000+05:30` finding · type: finding
- `2026-12-10 22:13:59.381000+05:30` finding · id: finding-health-check-not-db-aware
- `2026-12-10 22:13:59.381000+05:30` finding · title: /health check does not test the database, so the ALB keeps routing to the failing target
- `2026-12-10 22:13:59.381000+05:30` finding · description: The shop-api-tg health check (/health, HTTP 200) does not touch the database. The only target, i-0b19fc64fb36eadd0:8080, stays healthy while it returns 500 on ~95% of requests, so the ALB never takes it out of service and returns no 5xx of its own.
- `2026-12-10 22:13:59.381000+05:30` finding · supporting_observations[0]: obs-single-target-healthy
- `2026-12-10 22:13:59.381000+05:30` finding · related_resources[0]: shop-api-alb
- `2026-12-10 22:13:59.381000+05:30` finding · related_resources[1]: shop-api-tg
- `2026-12-10 22:13:59.381000+05:30` finding · related_resources[2]: shop-api-1
- `2026-12-10 22:13:59.381000+05:30` finding · finding_type: cause
- `2026-12-10 22:13:59.423000+05:30` observation · title: Security: new shop_app password logged in plain text in the RDS log
- `2026-12-10 22:13:59.466000+05:30` investigation_gap · title: Cause of the 16:19–16:27 DNS failures not investigated
- `2026-12-10 22:13:59.499000+05:30` symptom · title: shop-api returning 5xx errors
