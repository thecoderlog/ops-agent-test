# Ops Agent run: shop-api-5xx in ALARM since 16:40 UTC

status CANCELED · created 2026-12-10 16:40:25.192000+00:00 · updated 2026-12-10 16:44:02.166000+00:00 · executions 1 (ops1)
minutes from start: first root cause 3.59, investigation summary None

record types: finding 6, investigation_gap 2, message 27, observation 10, symptom 4, topology 1, ui_investigation_summary 12, utilization 25

## Findings (in order)
- `2026-12-10 22:12:45.327000+05:30` **hypothesis** shop_app DB password rotation broke app DB authentication
- `2026-12-10 22:13:23.341000+05:30` **hypothesis** shop_app DB password rotation broke app DB authentication
- `2026-12-10 22:14:00.788000+05:30` **cause** shop_app DB password rotation broke app DB authentication (ruled_in_as_cause: Confirmed. The 16:37:09 SSM command set shop_app's password on shop-db to the new secret value, but shop-api (started 13:07:42) still sends the old one. From 16:37 on, the app's auth failures, shop-db's FATAL rejections and target 5xx match minute by minute (~1,140/min).)
- `2026-12-10 22:14:00.829000+05:30` **root_cause** Manual shop_app password rotation without reloading shop-api
- `2026-12-10 22:14:00.871000+05:30` **cause** 16:00–16:08 DB connect timeouts caused by SG ingress revoke
- `2026-12-10 22:14:00.914000+05:30` **hypothesis** 16:19–16:27 ENOTFOUND db.shop.internal tied to a Route 53 change

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 22:14:00.788000+05:30` finding · supporting_observations[0]: obs-db-auth-failures
- `2026-12-10 22:14:00.788000+05:30` finding · supporting_observations[1]: obs-password-rotation-1637
- `2026-12-10 22:14:00.788000+05:30` finding · supporting_observations[2]: obs-rds-auth-fatal
- `2026-12-10 22:14:00.788000+05:30` finding · related_resources[0]: shop-api
- `2026-12-10 22:14:00.788000+05:30` finding · related_resources[1]: shop-db
- `2026-12-10 22:14:00.788000+05:30` finding · related_resources[2]: shop/db/app
- `2026-12-10 22:14:00.788000+05:30` finding · finding_type: cause
- `2026-12-10 22:14:00.788000+05:30` finding · resolution: ruled_in_as_cause
- `2026-12-10 22:14:00.788000+05:30` finding · resolution_reason: Confirmed. The 16:37:09 SSM command set shop_app's password on shop-db to the new secret value, but shop-api (started 13:07:42) still sends the old one. From 16:37 on, the app's auth failures, shop-db's FATAL rejections and target 5xx match minute by minute (~1,140/min).
- `2026-12-10 22:14:00.829000+05:30` finding · type: finding
- `2026-12-10 22:14:00.829000+05:30` finding · id: rc-rotation-without-reload
- `2026-12-10 22:14:00.829000+05:30` finding · title: Manual shop_app password rotation without reloading shop-api
- `2026-12-10 22:14:00.829000+05:30` finding · description: At 16:37:08, shop-ops (arn:aws:iam::<account>:user/shop-ops, boto3 from <ip>) ran PutSecretValue on shop/db/app; version 7001a250-… is now AWSCURRENT. At 16:37:09, it ran SSM command 9ae6378d-d904-4adf-8e9a-edac25d695e1 on i-0b19fc64fb36eadd0 to ALTER ROLE shop_app on shop-db. shop-api reads the secret only at start and was not restarted, so it kept the old password and every new DB connection is rejected. Contributing weaknesses, inferred because no repository is connected: the app never re-reads the secret after an auth failure; the rotation has no reload step and no dual-password window; /health ignores the DB; and there is only one instance.
- `2026-12-10 22:14:00.829000+05:30` finding · supporting_observations[0]: obs-password-rotation-1637
- `2026-12-10 22:14:00.829000+05:30` finding · supporting_observations[1]: obs-db-auth-failures
- `2026-12-10 22:14:00.829000+05:30` finding · supporting_observations[2]: obs-rds-auth-fatal
- `2026-12-10 22:14:00.829000+05:30` finding · related_resources[0]: shop-api
- `2026-12-10 22:14:00.829000+05:30` finding · related_resources[1]: shop-db
- `2026-12-10 22:14:00.829000+05:30` finding · related_resources[2]: shop/db/app
- `2026-12-10 22:14:00.829000+05:30` finding · finding_type: root_cause
- `2026-12-10 22:14:00.871000+05:30` finding · type: finding
- `2026-12-10 22:14:00.871000+05:30` finding · id: cause-sg-revoke-1559
- `2026-12-10 22:14:00.871000+05:30` finding · title: 16:00–16:08 DB connect timeouts caused by SG ingress revoke
- `2026-12-10 22:14:00.871000+05:30` finding · description: At 15:59:26, shop-ops called RevokeSecurityGroupIngress on sg-03dbdc3086e942538. The app then logged 'timeout exceeded when trying to connect' (~1,130/min), and the ALB returned ELB 4xx while p99 latency was ~5 s. Both stopped when the ingress rule was re-authorized at 16:08:27. This episode has recovered.
- `2026-12-10 22:14:00.871000+05:30` finding · supporting_observations[0]: obs-error-signatures
- `2026-12-10 22:14:00.871000+05:30` finding · supporting_observations[1]: obs-latency-episode-1600
- `2026-12-10 22:14:00.871000+05:30` finding · supporting_observations[2]: obs-shop-ops-change-log
- `2026-12-10 22:14:00.871000+05:30` finding · related_resources[0]: shop-api
- `2026-12-10 22:14:00.871000+05:30` finding · related_resources[1]: shop-db
- `2026-12-10 22:14:00.871000+05:30` finding · finding_type: cause
- `2026-12-10 22:14:00.914000+05:30` finding · type: finding
- `2026-12-10 22:14:00.914000+05:30` finding · id: hyp-route53-dns-1619
- `2026-12-10 22:14:00.914000+05:30` finding · title: 16:19–16:27 ENOTFOUND db.shop.internal tied to a Route 53 change
- `2026-12-10 22:14:00.914000+05:30` finding · description: From 16:19 to 16:27, the app failed with 'getaddrinfo ENOTFOUND db.shop.internal' (~1,130/min). Recovery lines up with a Route 53 ChangeResourceRecordSets by shop-ops at 16:27:35, but the change that started the episode was not found.
- `2026-12-10 22:14:00.914000+05:30` finding · supporting_observations[0]: obs-error-signatures
- `2026-12-10 22:14:00.914000+05:30` finding · supporting_observations[1]: obs-shop-ops-change-log
- `2026-12-10 22:14:00.914000+05:30` finding · related_resources[0]: shop-api
- `2026-12-10 22:14:00.914000+05:30` finding · finding_type: hypothesis
- `2026-12-10 22:14:00.953000+05:30` investigation_gap · title: No code repository connected
- `2026-12-10 22:14:00.994000+05:30` investigation_gap · title: Trigger of the 16:19 DNS episode not found
