# Ops Agent run: shop-api-5xx in ALARM since 16:22 UTC

status CANCELED · created 2026-12-10 16:22:27.054000+00:00 · updated 2026-12-10 16:27:30.009000+00:00 · executions 1 (ops1)
minutes from start: first root cause 4.78, investigation summary None

record types: finding 6, investigation_gap 1, message 36, observation 12, preliminary_mitigation_summary 1, preliminary_mitigation_summary_md 1, symptom 5, ui_investigation_summary 12, utilization 32

## Findings (in order)
- `2026-12-10 21:54:59.212000+05:30` **hypothesis** DB hostname db.shop.internal stopped resolving at ~16:19
- `2026-12-10 21:55:37.078000+05:30` **hypothesis** DB hostname db.shop.internal stopped resolving at ~16:19
- `2026-12-10 21:56:08.690000+05:30` **hypothesis** DB hostname db.shop.internal stopped resolving at ~16:19
- `2026-12-10 21:57:13.903000+05:30` **cause** DB hostname db.shop.internal stopped resolving at ~16:19 (ruled_in_as_cause: Confirmed: shop-ops changed the db.shop.internal CNAME at 16:18:43 to a database that doesn't exist, and ENOTFOUND errors start at 16:19:14, once the 60s TTL ran out.)
- `2026-12-10 21:57:13.939000+05:30` **root_cause** Manual Route 53 change pointed db.shop.internal at the non-existent shop-db-2024
- `2026-12-10 21:57:13.979000+05:30` **cause** Earlier outage (16:00–16:08) caused by revoking the app→DB security group rule

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 21:57:13.903000+05:30` finding · id: hyp-db-dns-resolution
- `2026-12-10 21:57:13.903000+05:30` finding · title: DB hostname db.shop.internal stopped resolving at ~16:19
- `2026-12-10 21:57:13.903000+05:30` finding · description: Since 16:19 UTC, every failed request logs getaddrinfo ENOTFOUND for db.shop.internal, and the app version hasn't changed. At 16:18:43, shop-ops UPSERTed the CNAME db.shop.internal to shop-db-2024.cz6kmguew3yh.us-west-2.rds.amazonaws.com. No such RDS instance exists; the only one is shop-db.
- `2026-12-10 21:57:13.903000+05:30` finding · supporting_observations[0]: obs-enotfound-db
- `2026-12-10 21:57:13.903000+05:30` finding · supporting_observations[1]: obs-no-deploy
- `2026-12-10 21:57:13.903000+05:30` finding · supporting_observations[2]: obs-route53-upsert-1618
- `2026-12-10 21:57:13.903000+05:30` finding · supporting_observations[3]: obs-only-shop-db-exists
- `2026-12-10 21:57:13.903000+05:30` finding · supporting_observations[4]: obs-dbrecord-stack-managed
- `2026-12-10 21:57:13.903000+05:30` finding · supporting_observations[5]: obs-db-path-open
- `2026-12-10 21:57:13.903000+05:30` finding · related_resources[0]: shop-api
- `2026-12-10 21:57:13.903000+05:30` finding · related_resources[1]: shop-db
- `2026-12-10 21:57:13.903000+05:30` finding · related_resources[2]: db.shop.internal
- `2026-12-10 21:57:13.903000+05:30` finding · finding_type: cause
- `2026-12-10 21:57:13.903000+05:30` finding · resolution: ruled_in_as_cause
- `2026-12-10 21:57:13.903000+05:30` finding · resolution_reason: Confirmed: shop-ops changed the db.shop.internal CNAME at 16:18:43 to a database that doesn't exist, and ENOTFOUND errors start at 16:19:14, once the 60s TTL ran out.
- `2026-12-10 21:57:13.939000+05:30` finding · type: finding
- `2026-12-10 21:57:13.939000+05:30` finding · id: rc-manual-cname-change
- `2026-12-10 21:57:13.939000+05:30` finding · title: Manual Route 53 change pointed db.shop.internal at the non-existent shop-db-2024
- `2026-12-10 21:57:13.939000+05:30` finding · description: At 2026-12-10T16:18:43Z, IAM user shop-ops (arn:aws:iam::<account>:user/shop-ops) ran ChangeResourceRecordSets UPSERT on private zone shop.internal (Z09056839F6DSSSSI1RD), with the comment 'point db.shop.internal at shop-db-2024'. It set CNAME db.shop.internal (TTL 60) to shop-db-2024.cz6kmguew3yh.us-west-2.rds.amazonaws.com, but no such RDS instance exists. The shop-prod stack defines DbRecord as shop-db's endpoint (shop-db.cz6kmguew3yh.us-west-2.rds.amazonaws.com), so the manual change overrode it. From 16:19:14, shop-api on i-0b19fc64fb36eadd0 fails every DB call with getaddrinfo ENOTFOUND and returns HTTP 500. Fix: restore the CNAME to the shop-db endpoint.
- `2026-12-10 21:57:13.939000+05:30` finding · supporting_observations[0]: obs-route53-upsert-1618
- `2026-12-10 21:57:13.939000+05:30` finding · supporting_observations[1]: obs-only-shop-db-exists
- `2026-12-10 21:57:13.939000+05:30` finding · supporting_observations[2]: obs-dbrecord-stack-managed
- `2026-12-10 21:57:13.939000+05:30` finding · supporting_observations[3]: obs-enotfound-db
- `2026-12-10 21:57:13.939000+05:30` finding · supporting_observations[4]: obs-no-deploy
- `2026-12-10 21:57:13.939000+05:30` finding · related_resources[0]: db.shop.internal
- `2026-12-10 21:57:13.939000+05:30` finding · related_resources[1]: shop.internal
- `2026-12-10 21:57:13.939000+05:30` finding · related_resources[2]: shop-db
- `2026-12-10 21:57:13.939000+05:30` finding · related_resources[3]: shop-api
- `2026-12-10 21:57:13.939000+05:30` finding · related_resources[4]: shop-prod
- `2026-12-10 21:57:13.939000+05:30` finding · finding_type: root_cause
- `2026-12-10 21:57:13.979000+05:30` finding · type: finding
- `2026-12-10 21:57:13.979000+05:30` finding · id: cause-sg-revoke-1559
- `2026-12-10 21:57:13.979000+05:30` finding · title: Earlier outage (16:00–16:08) caused by revoking the app→DB security group rule
- `2026-12-10 21:57:13.979000+05:30` finding · description: At 15:59:26, shop-ops ran RevokeSecurityGroupIngress on sg-03dbdc3086e942538 (the shop-db SG), removing tcp/5432 from sg-05c018e9c2b62e034. From 16:00:05, DB connections timed out (pg-pool connection timeout) and requests took ~5s. The outage ended when the rule was re-authorized at 16:08:27.
- `2026-12-10 21:57:13.979000+05:30` finding · supporting_observations[0]: obs-sg-change-1608
- `2026-12-10 21:57:13.979000+05:30` finding · related_resources[0]: shop-db
- `2026-12-10 21:57:13.979000+05:30` finding · related_resources[1]: shop-api
- `2026-12-10 21:57:13.979000+05:30` finding · finding_type: cause
- `2026-12-10 21:57:14.024000+05:30` observation · title: Monitoring blind spots: /health skips the DB and the 5xx alarm missed the first outage
- `2026-12-10 21:57:14.066000+05:30` symptom · title: Earlier outage 16:00–16:08: DB connection timeouts, ~5s responses, ELB 4xx spike
