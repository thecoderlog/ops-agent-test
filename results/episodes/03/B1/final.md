The alarm comes from a configuration change to the load balancer's health check. The app itself is still healthy and serving customers.

**What happened**
1. **13:07:41**: shop-api was rolled back from 1.2.0 to 1.0.0 (`shop-deploy: deploying shop-api 1.0.0 (was 1.2.0)` in `/shop/api/system`). This was not the cause. After the rollback, 1.0.0 kept answering the load balancer's `GET /health` checks with 200 for another ten minutes, 117 checks in all.
2. **13:17:14**: the IAM user `shop-ops` ran `ModifyTargetGroup` on `shop-api-tg` and set `healthCheckPath` to `/healthz`. It was run from a script on a Mac (Boto3), IP <ip>. The CloudFormation template for stack `shop-prod` defines `HealthCheckPath: /health`, so this is a manual change made outside the stack.
3. **13:17:22**: the app log shows the last `GET /health` (200). From 13:17:25 the health checks land on an unknown route and get `404` (47 of them by 13:21).
4. Two failed checks at 10-second intervals mark the target unhealthy. `describe-target-health` now shows `i-0b19fc64fb36eadd0`: `unhealthy`, `Target.ResponseCodeMismatch`, "Health checks failed with these codes: [404]". The 13:17 datapoint is `UnHealthyHostCount = 1`, which fired the alarm at 13:20.

**Customer impact so far:** none visible. There is only one target, and a load balancer still sends traffic to its targets when all of them are unhealthy. Normal traffic carried on through 13:21, with `POST /orders` returning 201 and product and order reads returning 200. Still, the load balancer has no working health check now. If a second instance were added or the setup changed, traffic could be dropped. The 409s on `POST /orders` were at about the same rate before and after the rollback, so they're unrelated.

I made no changes. I wrote two scratch files in the working folder: `tmpl.txt` (the stack template) and `app.log` (the log extract).

ROOT CAUSE: At 13:17:14 UTC the IAM user `shop-ops` changed the `shop-api-tg` health check path from `/health` to `/healthz`, a route the running shop-api (1.0.0) doesn't have, so every health check returns 404 and the only target is marked unhealthy.
EVIDENCE: CloudTrail shows `ModifyTargetGroup` by `shop-ops` at 13:17:14 setting `healthCheckPath: /healthz`, while the `shop-prod` CloudFormation template defines `/health`. The app log shows `GET /health` returning 200 until 13:17:22 and 404s on an unknown route from 13:17:25. Target health reports `Target.ResponseCodeMismatch`, "Health checks failed with these codes: [404]".
FIX: Set the target group's health check path back to `/health` (for example `aws elbv2 modify-target-group --target-group-arn …/shop-api-tg/1df6dc1d79cf5e23 --health-check-path /health`, or update the `shop-prod` stack so it matches the template again). Then ask `shop-ops` why they changed it; if `/healthz` is meant for a newer release, change the path only after a version that serves it is deployed, and make the change through CloudFormation.
