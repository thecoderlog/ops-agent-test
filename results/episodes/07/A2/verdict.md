# Ops Agent run: shop-api-5xx in ALARM since 16:03 UTC

status CANCELED · created 2026-12-10 16:03:32.365000+00:00 · updated 2026-12-10 16:08:03.855000+00:00 · executions 1 (ops1)
minutes from start: first root cause 4.24, investigation summary None

record types: finding 3, investigation_gap 3, message 31, observation 11, preliminary_mitigation_summary 1, preliminary_mitigation_summary_md 1, symptom 5, ui_investigation_summary 8, utilization 26

## Findings (in order)
- `2026-12-10 21:37:46.907000+05:30` **root_cause** shop-ops removed the only shop-db-sg ingress rule (tcp/5432 from shop-app-sg)
- `2026-12-10 21:37:46.948000+05:30` **cause** DB-backed routes wait out the 5 s pg-pool connect timeout, then return HTTP 500
- `2026-12-10 21:37:46.980000+05:30` **hypothesis** Callers drop the connection before the 5 s error, so the ALB logs 4xx rather than 5xx

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 21:37:46.861000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[0].children[0].children[0].text: observation
- `2026-12-10 21:37:46.861000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[0].children[0].children[1].id: records__rec_obs-health-check-db-blind__summary
- `2026-12-10 21:37:46.861000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[0].children[0].children[1].type: text
- `2026-12-10 21:37:46.861000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[0].children[0].children[1].text: ALB health check (/health) stays green during the DB outage
- `2026-12-10 21:37:46.861000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[1].id: records__rec_obs-health-check-db-blind__body
- `2026-12-10 21:37:46.861000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[1].type: accordion-content
- `2026-12-10 21:37:46.861000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[1].children[0].id: records__rec_obs-health-check-db-blind__desc
- `2026-12-10 21:37:46.861000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[1].children[0].type: markdown
- `2026-12-10 21:37:46.861000+05:30` ui_investigation_summary · content.children[5].children[1].children[0].children[13].children[1].children[0].text: On shop-api-tg the health check hits /health on the traffic port every 10 s and expects HTTP 200. The only target, i-0b19fc64fb36eadd0, has stayed healthy, and the unhealthy-hosts alarm stayed OK. /health evidently does not check database connectivity, so the ALB keeps routing traffic to a target that cannot serve it.
- `2026-12-10 21:37:46.907000+05:30` finding · type: finding
- `2026-12-10 21:37:46.907000+05:30` finding · id: finding-sg-rule-revoked
- `2026-12-10 21:37:46.907000+05:30` finding · title: shop-ops removed the only shop-db-sg ingress rule (tcp/5432 from shop-app-sg)
- `2026-12-10 21:37:46.907000+05:30` finding · description: At 15:59:26 UTC IAM user shop-ops (arn:aws:iam::<account>:user/shop-ops) called RevokeSecurityGroupIngress from a laptop Boto3 client (source IP <ip>). The call removed rule sgr-0ff91e9e2181cfcba ("shop-api to PostgreSQL", tcp 5432 from sg-05c018e9c2b62e034 shop-app-sg) from sg-03dbdc3086e942538 (shop-db-sg). shop-db-sg is the only security group on RDS shop-db and now has no inbound rules, so shop-api-1 (i-0b19fc64fb36eadd0) cannot open new DB connections. No ticket or change record shows the removal was intended. As of ~16:08 UTC the rule is still missing.
- `2026-12-10 21:37:46.907000+05:30` finding · supporting_observations[0]: obs-sg-ingress-revoked
- `2026-12-10 21:37:46.907000+05:30` finding · supporting_observations[1]: obs-rds-connections
- `2026-12-10 21:37:46.907000+05:30` finding · related_resources[0]: shop-db-sg
- `2026-12-10 21:37:46.907000+05:30` finding · related_resources[1]: shop-app-sg
- `2026-12-10 21:37:46.907000+05:30` finding · related_resources[2]: shop-db
- `2026-12-10 21:37:46.907000+05:30` finding · related_resources[3]: shop-api
- `2026-12-10 21:37:46.907000+05:30` finding · finding_type: root_cause
- `2026-12-10 21:37:46.948000+05:30` finding · type: finding
- `2026-12-10 21:37:46.948000+05:30` finding · id: finding-db-connect-timeouts
- `2026-12-10 21:37:46.948000+05:30` finding · title: DB-backed routes wait out the 5 s pg-pool connect timeout, then return HTTP 500
- `2026-12-10 21:37:46.948000+05:30` finding · description: With port 5432 blocked, GET /products, GET /products/:sku and POST /orders wait the full 5 s pg-pool connection timeout and fail with "timeout exceeded when trying to connect". The app returns ~1,030–1,160 500s/min out of ~1,200 req/min, and p95 TargetResponseTime rises from ~0.005 s to ~4.89 s.
- `2026-12-10 21:37:46.948000+05:30` finding · supporting_observations[0]: obs-app-pg-timeouts
- `2026-12-10 21:37:46.948000+05:30` finding · supporting_observations[1]: obs-rds-connections
- `2026-12-10 21:37:46.948000+05:30` finding · related_resources[0]: shop-api
- `2026-12-10 21:37:46.948000+05:30` finding · related_resources[1]: shop-db
- `2026-12-10 21:37:46.948000+05:30` finding · finding_type: cause
- `2026-12-10 21:37:46.980000+05:30` finding · type: finding
- `2026-12-10 21:37:46.980000+05:30` finding · id: hyp-client-disconnect-460
- `2026-12-10 21:37:46.980000+05:30` finding · title: Callers drop the connection before the 5 s error, so the ALB logs 4xx rather than 5xx
- `2026-12-10 21:37:46.980000+05:30` finding · description: ALB target 5xx is only 7–15/min while ELB 4xx jumped from 0 to ~1,025–1,150/min, matching the app's 500 count. The shop-api-5xx alarm therefore sees only ~1% of failures. The investigation suspects clients close the connection before the app responds (ALB 460), but this is unconfirmed and ALB access logs would settle it.
- `2026-12-10 21:37:46.980000+05:30` finding · related_resources[0]: shop-api-alb
- `2026-12-10 21:37:46.980000+05:30` finding · related_resources[1]: shop-api-5xx
- `2026-12-10 21:37:46.980000+05:30` finding · finding_type: hypothesis
- `2026-12-10 21:37:47.024000+05:30` investigation_gap · title: ALB access logs not checked for 460 responses
- `2026-12-10 21:37:47.097000+05:30` investigation_gap · title: Earlier alarm episodes (11:04–14:07 UTC) not investigated
- `2026-12-10 21:37:47.141000+05:30` investigation_gap · title: Intent of the shop-ops revoke unconfirmed
- `2026-12-10 21:37:47.173000+05:30` observation · title: Ruled out: reindex-job CPU spike (15:45–15:52) ended before the incident
