# Ops Agent run: shop-api-5xx in ALARM since 16:22 UTC

status CANCELED · created 2026-12-10 16:22:26.625000+00:00 · updated 2026-12-10 16:26:39.543000+00:00 · executions 1 (ops1)
minutes from start: first root cause 4.05, investigation summary None

record types: finding 8, investigation_gap 1, message 40, observation 9, preliminary_mitigation_summary 1, preliminary_mitigation_summary_md 1, symptom 4, ui_investigation_summary 10, utilization 36

## Findings (in order)
- `2026-12-10 21:53:58.234000+05:30` **hypothesis** DB security group ingress revoke cut shop-api off from PostgreSQL
- `2026-12-10 21:54:24.544000+05:30` **hypothesis** shop-api cannot resolve its database host db.shop.internal
- `2026-12-10 21:54:24.584000+05:30` **hypothesis** DB security group ingress revoke cut shop-api off from PostgreSQL
- `2026-12-10 21:54:49.372000+05:30` **hypothesis** shop-api cannot resolve its database host db.shop.internal
- `2026-12-10 21:55:20.663000+05:30` **hypothesis** shop-api cannot resolve its database host db.shop.internal
- `2026-12-10 21:56:29.394000+05:30` **cause** shop-api cannot resolve its database host db.shop.internal (ruled_in_as_cause: App logs show getaddrinfo ENOTFOUND db.shop.internal on every DB route from 16:19, right after the 60s TTL of the 16:18:43 change expired. The record still points at a non-existent instance, while shop-db is available.)
- `2026-12-10 21:56:29.440000+05:30` **cause** DB security group ingress revoke cut shop-api off from PostgreSQL (ruled_in_as_cause: The pg connection-timeout 500s ran exactly from 16:00 (after the 15:59:26 revoke) until the 16:08:27 re-authorize. The rule is in place now.)
- `2026-12-10 21:56:29.491000+05:30` **root_cause** Manual Route 53 change pointed db.shop.internal at non-existent shop-db-2024

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 21:56:29.394000+05:30` finding · title: shop-api cannot resolve its database host db.shop.internal
- `2026-12-10 21:56:29.394000+05:30` finding · description: From 16:19, every DB-backed request fails with getaddrinfo ENOTFOUND db.shop.internal and returns HTTP 500, while RDS shop-db is available. The 16:18:43 Route 53 UPSERT repointed db.shop.internal to shop-db-2024, which does not exist. The record still points there.
- `2026-12-10 21:56:29.394000+05:30` finding · supporting_observations[0]: obs-enotfound-db-host
- `2026-12-10 21:56:29.394000+05:30` finding · supporting_observations[1]: obs-db-available
- `2026-12-10 21:56:29.394000+05:30` finding · supporting_observations[2]: obs-5xx-target-only
- `2026-12-10 21:56:29.394000+05:30` finding · supporting_observations[3]: obs-route53-cname-change
- `2026-12-10 21:56:29.394000+05:30` finding · supporting_observations[4]: obs-intended-db-record
- `2026-12-10 21:56:29.394000+05:30` finding · related_resources[0]: shop-api-1
- `2026-12-10 21:56:29.394000+05:30` finding · related_resources[1]: shop-db
- `2026-12-10 21:56:29.394000+05:30` finding · related_resources[2]: db.shop.internal
- `2026-12-10 21:56:29.394000+05:30` finding · related_resources[3]: shop.internal
- `2026-12-10 21:56:29.394000+05:30` finding · finding_type: cause
- `2026-12-10 21:56:29.394000+05:30` finding · resolution: ruled_in_as_cause
- `2026-12-10 21:56:29.394000+05:30` finding · resolution_reason: App logs show getaddrinfo ENOTFOUND db.shop.internal on every DB route from 16:19, right after the 60s TTL of the 16:18:43 change expired. The record still points at a non-existent instance, while shop-db is available.
- `2026-12-10 21:56:29.440000+05:30` finding · type: finding
- `2026-12-10 21:56:29.440000+05:30` finding · id: hyp-db-sg-revoke
- `2026-12-10 21:56:29.440000+05:30` finding · title: DB security group ingress revoke cut shop-api off from PostgreSQL
- `2026-12-10 21:56:29.440000+05:30` finding · description: The 15:59:26 RevokeSecurityGroupIngress on shop-db-sg (removing shop-app-sg access on 5432) lines up with the 16:00–16:08 window of pg 'connection timeout' 500s. The 16:08:27 re-authorize lines up with the recovery. This explains the earlier episode only, not the 16:19 spike.
- `2026-12-10 21:56:29.440000+05:30` finding · supporting_observations[0]: obs-sg-changes
- `2026-12-10 21:56:29.440000+05:30` finding · supporting_observations[1]: obs-enotfound-db-host
- `2026-12-10 21:56:29.440000+05:30` finding · related_resources[0]: shop-db-sg
- `2026-12-10 21:56:29.440000+05:30` finding · related_resources[1]: shop-app-sg
- `2026-12-10 21:56:29.440000+05:30` finding · related_resources[2]: shop-api-1
- `2026-12-10 21:56:29.440000+05:30` finding · finding_type: cause
- `2026-12-10 21:56:29.440000+05:30` finding · resolution: ruled_in_as_cause
- `2026-12-10 21:56:29.440000+05:30` finding · resolution_reason: The pg connection-timeout 500s ran exactly from 16:00 (after the 15:59:26 revoke) until the 16:08:27 re-authorize. The rule is in place now.
- `2026-12-10 21:56:29.491000+05:30` finding · type: finding
- `2026-12-10 21:56:29.491000+05:30` finding · id: rc-manual-route53-change
- `2026-12-10 21:56:29.491000+05:30` finding · title: Manual Route 53 change pointed db.shop.internal at non-existent shop-db-2024
- `2026-12-10 21:56:29.491000+05:30` finding · description: At 2026-12-10T16:18:43Z, IAM user shop-ops (arn:aws:iam::<account>:user/shop-ops) ran a manual ChangeResourceRecordSets UPSERT (change C04701801MPK4H89620M6, comment 'point db.shop.internal at shop-db-2024'). It set the stack-managed CNAME db.shop.internal (zone shop.internal, Z09056839F6DSSSSI1RD) to shop-db-2024.cz6kmguew3yh.us-west-2.rds.amazonaws.com. That RDS instance does not exist. The record was created by stack shop-prod (DbRecord) at 11:05:30 pointing at shop-db.cz6kmguew3yh.us-west-2.rds.amazonaws.com, and it still holds the bad value.
- `2026-12-10 21:56:29.491000+05:30` finding · supporting_observations[0]: obs-route53-cname-change
- `2026-12-10 21:56:29.491000+05:30` finding · supporting_observations[1]: obs-intended-db-record
- `2026-12-10 21:56:29.491000+05:30` finding · supporting_observations[2]: obs-enotfound-db-host
- `2026-12-10 21:56:29.491000+05:30` finding · related_resources[0]: db.shop.internal
- `2026-12-10 21:56:29.491000+05:30` finding · related_resources[1]: shop.internal
- `2026-12-10 21:56:29.491000+05:30` finding · related_resources[2]: shop-db
- `2026-12-10 21:56:29.491000+05:30` finding · related_resources[3]: shop-prod
- `2026-12-10 21:56:29.491000+05:30` finding · finding_type: root_cause
- `2026-12-10 21:56:29.530000+05:30` observation · title: ALB health check does not cover the database
- `2026-12-10 21:56:29.567000+05:30` observation · title: shop-db baseline: ~2 connections, ~6% CPU at 1,200 req/min
