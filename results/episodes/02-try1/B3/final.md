The 1.2.0 deploy at 12:59 caused this alarm. It restarted the API in place on the only server behind the load balancer, so for about 1.6 seconds nothing was accepting connections. The load balancer returned 502 to the ~32 requests that arrived in that gap. 1.2.0 itself looks healthy: it has returned no 5xx since it came up, and the alarm went back to OK at 13:03:22 UTC.

**How the alarm datapoint (12:59 UTC, value 32) breaks down:**
- **All 32 errors came from the load balancer:** `HTTPCode_ELB_502_Count` was 32 and `HTTPCode_Target_5XX_Count` was 0. The app never sent back a 5xx; requests failed because nothing was listening.
- **The deploy timing in the instance's system log:** `shop-deploy: deploying shop-api 1.2.0 (was 1.0.0)` at 12:59:19, which ran systemd stop and then start on `shop-api.service`.
- **The gap in the app log:** 1.0.0 logged `shutting down` at 12:59:19.601 and 1.2.0 logged `listening` at 12:59:21.175. That is about 1.6 s with nothing on port 8080. Traffic runs at about 20 requests per second (1,200 a minute), so roughly 32 requests landed in the gap.
- **Nothing took the instance out of rotation first:** `shop-api-tg` has one target (`i-0b19fc64fb36eadd0`), and the target group's health stayed healthy the whole time. The load balancer kept sending requests to a port that was closed.

**The same restart pattern hit every in-place deploy today:**

| Time (UTC) | What happened | Load balancer 502s | App 5xx |
|---|---|---|---|
| 12:39 | Deploy 1.1.0 | 31 | 39 that minute |
| 12:49 | Rollback to 1.0.0 | 29 | – |
| 12:59 | Deploy 1.2.0 (this alarm) | 32 | 0 |

**Earlier problems today, not the cause of this alarm:**
- **Release 1.1.0 had a real bug.** Every minute from 12:39 to 12:49, about 170–200 `POST /orders` requests failed with `TypeError: Cannot read properties of undefined (reading 'get')`. That caused the 12:42 alarm, and the 12:49 rollback to 1.0.0 fixed it. Whoever owns 1.1.0 should check whether that change is part of 1.2.0. So far 1.2.0 shows no such errors.
- **The service stopped for 13 minutes at 11:39.** `shop-api` stopped at 11:39:09, with no deploy logged, and didn't start again until 11:51:56. The only server was marked unhealthy, so every request in that window failed with a load balancer 502 (the 11:42 alarm). The logs don't say what stopped it. It's worth asking who ran it.
- **Database connection timeouts.** Short bursts of `timeout exceeded when trying to connect` (from the database connection pool) appeared at 11:27 and 12:40.

I didn't change anything in the account. The only files I wrote are log and metric dumps in the working folder.

ROOT CAUSE: The 12:59:19 UTC deploy of shop-api 1.2.0 restarted the service in place on the only target behind shop-api-alb without draining it first, so nothing was listening on :8080 for about 1.6 s and the load balancer returned 502 to the 32 requests that arrived then.
EVIDENCE: The 12:59 datapoint is 32 `HTTPCode_ELB_502_Count` and 0 `HTTPCode_Target_5XX_Count`; the system log shows `shop-deploy: deploying shop-api 1.2.0 (was 1.0.0)` stopping and starting `shop-api.service` at 12:59:19, and the app log shows 1.0.0 `shutting down` at 12:59:19.601 and 1.2.0 `listening` at 12:59:21.175, at about 20 requests/s; the same 29–31 load balancer 502 bursts happened at the 12:39 and 12:49 deploys, and the alarm returned to OK at 13:03:22 with no 5xx from 1.2.0 since.
FIX: No rollback is needed because 1.2.0 is healthy; to stop every deploy causing errors, change the deploy so it never takes down the only server: run at least two instances and deploy one at a time (or blue/green), and take each instance out of the target group and let traffic drain (the deregistration delay is already 10 s) before stopping the app, then add it back once `/health` passes; also have the app finish in-flight requests on SIGTERM before exiting, and consider having the alarm ignore single-minute spikes (e.g. 2 of 3 datapoints).
