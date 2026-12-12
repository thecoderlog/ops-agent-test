# Ops Agent run: shop-api-5xx in ALARM since 16:40 UTC

status CANCELED · created 2026-12-10 16:40:24.792000+00:00 · updated 2026-12-10 16:43:42.928000+00:00 · executions 1 (ops1)
minutes from start: first root cause 3.15, investigation summary None

record types: finding 4, investigation_gap 2, message 27, observation 13, symptom 2, ui_investigation_summary 12, utilization 25

## Findings (in order)
- `2026-12-10 22:13:33.606000+05:30` **root_cause** DB password rotated without restarting or reloading shop-api
- `2026-12-10 22:13:33.645000+05:30` **cause** shop-api still uses the old DB password, so every DB call fails auth
- `2026-12-10 22:13:33.683000+05:30` **hypothesis** 16:00–16:08 ~5 s latency during security-group rule change (ruled_out: Earlier episode that recovered at 16:08; not a cause of the current shop-api-5xx alarm.)
- `2026-12-10 22:13:33.720000+05:30` **hypothesis** 16:19–16:27 errors: getaddrinfo ENOTFOUND db.shop.internal (ruled_out: Earlier episode that recovered at 16:28; the current errors are password authentication failures, not DNS.)

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[15].children[1].children[0].text: In /aws/rds/instance/shop-db/postgresql, one ALTER ROLE statement was logged at 16:37:11. From 16:37:31 to 16:42:00 there were 4,737 'password authentication failed' entries. This matches the failures shop-api logs from 16:37:31.
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[16].id: records__rec_obs-secret-read-at-start
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[16].type: accordion-item
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[16].children[0].id: records__rec_obs-secret-read-at-start__trg
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[16].children[0].type: accordion-trigger
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[16].children[0].children[0].id: records__rec_obs-secret-read-at-start__row
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[16].children[0].children[0].type: container
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[16].children[0].children[0].props.layout: horizontal
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[16].children[0].children[0].children[0].id: records__rec_obs-secret-read-at-start__badge
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[16].children[0].children[0].children[0].type: badge
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[16].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[16].children[0].children[0].children[0].text: observation
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[16].children[0].children[0].children[1].id: records__rec_obs-secret-read-at-start__summary
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[16].children[0].children[0].children[1].type: text
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[16].children[0].children[0].children[1].text: shop/db/app is read only at startup; process not restarted since 13:07
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[16].children[1].id: records__rec_obs-secret-read-at-start__body
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[16].children[1].type: accordion-content
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[16].children[1].children[0].id: records__rec_obs-secret-read-at-start__desc
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[16].children[1].children[0].type: markdown
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[16].children[1].children[0].text: Secret arn:aws:secretsmanager:us-west-2:<account>:secret:shop/db/app-Zmd3q4 (CloudFormation stack shop-prod, DbAppSecret) is described as "shop-api's database login (read by the app at start)". It was last changed at 16:37:08, and the new version is AWSCURRENT. The last 'shop-api starting' entry in /shop/api/app is 13:07:42 (1.0.0, pid 31696), and there has been no restart since, so the running process still uses the credential it read at 13:07.
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].id: records__rec_obs-start-script-reads-secret-once
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].type: accordion-item
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].children[0].id: records__rec_obs-start-script-reads-secret-once__trg
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].children[0].type: accordion-trigger
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].children[0].children[0].id: records__rec_obs-start-script-reads-secret-once__row
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].children[0].children[0].type: container
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].children[0].children[0].props.layout: horizontal
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].children[0].children[0].children[0].id: records__rec_obs-start-script-reads-secret-once__badge
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].children[0].children[0].children[0].type: badge
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].children[0].children[0].children[0].text: observation
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].children[0].children[0].children[1].id: records__rec_obs-start-script-reads-secret-once__summary
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].children[0].children[0].children[1].type: text
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].children[0].children[0].children[1].text: start.sh reads shop/db/app once, at process start
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].children[1].id: records__rec_obs-start-script-reads-secret-once__body
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].children[1].type: accordion-content
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].children[1].children[0].id: records__rec_obs-start-script-reads-secret-once__desc
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].children[1].children[0].type: markdown
- `2026-12-10 22:13:40.188000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[17].children[1].children[0].text: The shop-prod CloudFormation template's UserData defines /opt/shop/bin/start.sh. It calls get-secret-value for shop/db/app, builds DATABASE_URL, then execs node. The shop-api systemd unit (Restart=always) runs start.sh, so only a restart (systemctl restart shop-api or deploy.sh) picks up a new password. This confirms the 'read at startup' behaviour from infrastructure code.
- `2026-12-10 22:13:40.224000+05:30` observation · title: start.sh reads shop/db/app once, at process start
