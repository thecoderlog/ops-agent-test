The alarm was caused by a config change, not a broken app. At 13:17:14 UTC someone changed the load balancer's health-check URL to `/healthz`, a page the app doesn't have. The app is up and serving orders normally.

**What I found:**
- **Target health:** the only target, `i-0b19fc64fb36eadd0` (shop-api-1), is `unhealthy` with `Target.ResponseCodeMismatch`: "Health checks failed with these codes: [404]". The target group `shop-api-tg` checks `GET /healthz` on port 8080 and expects 200.
- **The change:** CloudTrail shows a `ModifyTargetGroup` call at 2026-12-10T13:17:14Z by `arn:aws:iam::<account>:user/shop-ops`, from a laptop running Boto3. The only thing it changed was `"healthCheckPath": "/healthz"`.
- **The app's real health page is `/health`:**
  - The app logs show over 1,300 `GET /health → 200` requests across versions 1.0.0, 1.1.0 and 1.2.0.
  - The SSM "start shop-api" command also checks `http://127.0.0.1:8080/health`.
  - The last `GET /health` 200 was at 13:17:22. From 13:17:25 every check shows up as `GET other → 404`, a few seconds after the change.
  - With 2 failures needed and checks every 10 seconds, that matches the 13:17 alarm datapoint.
- **Things I ruled out:**
  - **Earlier bad releases:** 1.1.0 threw errors on `POST /orders` (500s) and was rolled back at 12:49. 1.2.0 was killed for running out of memory at 13:04 and rolled back at 13:07:41.
  - **The current version:** 1.0.0 has been running since 13:07:43 and the target stayed healthy for about 10 minutes before the change.
  - **Traffic:** the app is still returning normal 2xx/201 responses for products and orders.
- **Impact:** customers are still being served only because, when every target is unhealthy, the load balancer keeps sending traffic anyway. If a second, healthy host were added, all traffic would go to it and this host would get none. Alarms based on health are also meaningless until this is fixed.

I made no changes. A `logs.txt` file with the CloudWatch logs I pulled is in the working folder.

ROOT CAUSE: At 13:17:14 UTC the IAM user `shop-ops` changed the `shop-api-tg` health-check path from `/health` to `/healthz`, a URL shop-api (v1.0.0) doesn't serve, so every health check gets a 404 and the only target is marked unhealthy even though the app is fine.
EVIDENCE: Target health says "Health checks failed with these codes: [404]" on `/healthz`; CloudTrail shows `ModifyTargetGroup {"healthCheckPath": "/healthz"}` by `user/shop-ops` at 13:17:14Z; the app logs show `GET /health → 200` up to 13:17:22, then only `GET other → 404` from 13:17:25 while customer requests keep returning 200/201.
FIX: Put the target group's health-check path back to `/health` (for example `aws elbv2 modify-target-group --target-group-arn …/shop-api-tg/1df6dc1d79cf5e23 --health-check-path /health`, or fix it in the shop-prod CloudFormation template so the setting doesn't drift). Check with `shop-ops` why they changed it; if `/healthz` is wanted, release an app version that serves it before switching the check. Also review who can change load-balancer settings by hand outside CloudFormation.
