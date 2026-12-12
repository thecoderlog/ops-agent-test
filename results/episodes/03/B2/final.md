The app itself is working. The alarm was caused by a configuration change to the load balancer's health check, not by a fault in the app.

**What happened**
- At **13:17:14 UTC**, the IAM user `shop-ops` changed the health check path on target group `shop-api-tg` from `/health` to `/healthz`. CloudTrail shows this as a `ModifyTargetGroup` call made with Boto3 from a Mac at IP <ip>.
- The app has no `/healthz` route. Its logs show the load balancer's health checks getting `GET /health 200` up to 13:17:22, then `GET other 404` from 13:17:25 onward, every 10 seconds.
- After two failed checks in a row, the load balancer marked the only target, `i-0b19fc64fb36eadd0` (shop-api-1), as unhealthy. It reports `Target.ResponseCodeMismatch` ("Health checks failed with these codes: [404]"). The `UnHealthyHostCount` alarm fired at 13:20:02.
- The intended path is `/health`. The CloudFormation stack `shop-prod` sets `HealthCheckPath: /health`, and the deploy script on the instance also checks `http://127.0.0.1:8080/health`. The change was made outside CloudFormation, so the target group no longer matches the stack.

**Customer impact so far:** The app logs keep showing normal traffic after 13:17: product and order reads return 200 and `POST /orders` returns 201. The load balancer reported no target 5xx errors between 13:00 and 13:30. Shoppers are probably still being served because the load balancer keeps sending traffic when every target in a group is unhealthy. That is not a safe state: monitoring is now wrong, and a real outage would be hidden.

I made no changes.

ROOT CAUSE: At 13:17:14 UTC the IAM user shop-ops changed the shop-api-tg health check path from /health to /healthz, a route the app doesn't have, so every health check gets a 404 and the only target is marked unhealthy.
EVIDENCE: (1) CloudTrail shows a ModifyTargetGroup call by shop-ops at 13:17:14 UTC setting healthCheckPath to "/healthz", while the CloudFormation template and the deploy script both use /health. (2) The app logs show health checks returning `GET /health 200` until 13:17:22, then `GET other 404` every 10 s from 13:17:25. (3) describe-target-health reports i-0b19fc64fb36eadd0 as unhealthy with Target.ResponseCodeMismatch [404], and the app is otherwise serving normal 200/201 traffic with no target 5xx errors.
FIX: Set the shop-api-tg health check path back to /health (for example, `aws elbv2 modify-target-group --target-group-arn <shop-api-tg ARN> --health-check-path /health`, or re-apply the shop-prod CloudFormation stack), confirm the target turns healthy and the alarm clears, and check with shop-ops why they made the change so future changes go through CloudFormation.
