The alarm that fired at 13:02 was caused by the shop-api 1.2.0 deploy at 12:59:19. The deploy restarted the app in place on the only backend instance. The service was down for about 1.6 seconds, and the load balancer returned 502 for every request in that window. Version 1.2.0 itself looks healthy: it has served traffic with no 5xx errors since then.

**Timeline (UTC), from ALB metrics, app logs and system logs:**
- **12:39:44:** 1.1.0 deployed. That version was actually broken: about 180 `POST /orders` 500s per minute (`TypeError: Cannot read properties of undefined (reading 'get')`) plus some DB `timeout exceeded when trying to connect` errors. This fired the 12:42 alarm.
- **12:49:00:** rolled back to 1.0.0, and the 500s stopped. The alarm cleared at 12:53.
- **12:59:19:** `shop-deploy` installed 1.2.0. The 1.0.0 process logged "shutting down" at 12:59:19.601, and 1.2.0 logged "listening" at 12:59:21.175. Nothing was listening on port 8080 in between.
- **12:59 minute:** 32 `HTTPCode_ELB_502`, 0 target 5xx. That's what the alarm evaluated.
- **13:00 onward:** 1.2.0 returns only 200/201 (plus the usual 409/404 client errors). No target or ELB 5xx.

**Why the numbers match:** traffic is a steady 1,200 requests a minute, or 20 a second. A 1.6-second gap at 20 per second is 32 failed requests, exactly the alarm datapoint. The 12:39 and 12:49 deploys produced the same blip (31 and 29 ELB 502s).

**Why every deploy causes this:** the target group has one instance (`i-0b19fc64fb36eadd0`). The deploy script restarts the systemd service in place without taking the instance out of the load balancer first, so the load balancer keeps sending requests to a port that's closed. With a threshold of 10 per minute and 1 of 1 datapoints, the alarm will fire on every deploy from now on.

**Earlier incident, separate cause:** at 11:39 `shop-api.service` was stopped with no deploy running and stayed down until 11:51:56. That caused about 6,000 502s a minute and the 11:42 alarm. CloudTrail shows no write calls, so whatever stopped it ran on the host. It's worth asking who or what stopped it, but it isn't related to this alarm.

I made no changes. I only saved the downloaded logs and helper scripts in the working folder.

ROOT CAUSE: The 12:59:19 in-place deploy of shop-api 1.2.0 restarted the app on the only instance behind shop-api-alb without draining it first, so the ALB returned 502 for every request during the ~1.6 s gap before 1.2.0 was listening.
EVIDENCE: (1) The 12:59 alarm datapoint is 32 `HTTPCode_ELB_502_Count` and 0 `HTTPCode_Target_5XX_Count`, and there are no 5xx at all from 13:00 on. (2) The app log shows 1.0.0 "shutting down" at 12:59:19.601 and 1.2.0 "listening" at 12:59:21.175, right after syslog's `shop-deploy: deploying shop-api 1.2.0`; 1.6 s at 20 req/s is about 32 requests. (3) `shop-api-tg` has a single target, and the earlier restarts at 12:39 and 12:49 each produced the same ~30 ELB 502s.
FIX: No rollback needed, since 1.2.0 is healthy. Change the deploy so it doesn't drop traffic: run at least two targets (for example an ASG across both AZs) and roll them one at a time with deregister/drain before restarting, or have the app shut down gracefully and fail health checks before it stops. Also hold 1.1.0 until its `POST /orders` TypeError is fixed, and consider making the alarm ignore single-minute blips during deploys (for example 2 of 3 datapoints).
