The alarm was caused by a deploy. The deploy script restarted shop-api 1.0.0 → 1.2.0 in place on the only instance behind the load balancer. For about 1.6 seconds nothing was listening on port 8080, and the load balancer returned 502s to the requests that arrived in that gap. Version 1.2.0 itself is fine. The alarm went back to OK at 13:03:22.

**Timeline (UTC):**
- **12:59:19:** `shop-deploy: deploying shop-api 1.2.0 (was 1.0.0)`. systemd stops the service, and the app logs "shutting down" (v1.0.0) at 12:59:19.6.
- **12:59:21.2:** v1.2.0 logs "listening" on port 8080. That leaves a gap of about 1.6 seconds.
- **12:59 metrics:** 32 load-balancer 502s, matched exactly by 32 failed connections to the target, and 0 errors returned by the app itself. Traffic is steady at about 20 requests a second, so a 1.6-second gap comes to roughly 32 requests. That accounts for the whole datapoint.
- **13:00 onward:** no 5xx of any kind. v1.2.0 has handled about 5,700 requests (200/201/409), with no errors in its logs.

**Same pattern earlier, and related context:**
- **Every restart today does this.** The deploys at 12:39 and 12:49 each produced the same burst of about 30 failed connections and 502s. The ALB target group has one instance, and the deploy stops and starts the app in place. The instance stays "healthy" the whole time because health checks run every 10 seconds and need 2 failures to mark it down, so the ALB keeps sending it traffic.
- **A separate, earlier problem (already over):** v1.1.0 had a real bug. From 12:39 to 12:49, `POST /orders` returned 500 at about 180 a minute with `TypeError: Cannot read properties of undefined (reading 'get')`. The alarm fired at 12:42 for that. It was rolled back to 1.0.0 at 12:49, and 1.2.0 does not have this bug.
- **Not part of this alarm:** there were also database connection timeouts at 11:27, and the service was stopped from 11:39 to 11:51. That stop accounts for the large 502 counts in the 11:00 hour. Both are worth a look separately.

**Nothing to do right now:** the service is healthy on 1.2.0. This alarm will fire again on every deploy until the deploy process changes.

ROOT CAUSE: The 12:59 deploy of shop-api 1.2.0 stopped and restarted the app in place on the only ALB target, so for about 1.6 s nothing listened on port 8080 and the ALB returned 502s to the ~32 requests in that gap.
EVIDENCE: The system log shows `shop-deploy: deploying shop-api 1.2.0 (was 1.0.0)` at 12:59:19, and the app log shows v1.0.0 "shutting down" at 12:59:19.6 and v1.2.0 "listening" at 12:59:21.2; in the 12:59 minute there were exactly 32 load-balancer 502s and 32 failed target connections, with 0 app-returned 5xx; the 12:39 and 12:49 deploys made the same ~30-error bursts, and there have been no 5xx since 13:00 with v1.2.0 serving normally.
FIX: Make deploys zero-downtime: before restarting, take the instance out of the target group or drain it (or run at least 2 targets and deploy one at a time, or do blue/green), and add it back only after `/health` passes; separately, look into the 11:27 database timeouts and the 11:39–11:51 service stop, and make sure 1.1.0's `POST /orders` TypeError is fixed before anyone ships that code again.
