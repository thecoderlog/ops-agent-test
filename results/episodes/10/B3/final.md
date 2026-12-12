## The 16:55 errors came from a ~41x traffic surge that filled the app's database connection pool

**What happened at 16:55 UTC**

- **Traffic jumped about 41x.** ALB requests went from a steady ~1,200 per minute (16:00 to 16:54) to 11,910 at 16:55, then about 41,000 and about 49,000 per minute, where they still are.
- **The mix of requests didn't change.** Every route grew by 40–42x and the share of each route stayed the same (`GET /products/:sku` was 34% before and 35% after). Normal traffic that grew evenly, a replay, or a load test would look like this. A single hot endpoint or a bad release would not.
- **No change by anyone set it off.** CloudTrail and SSM show no deploy, config change or command after the 16:44:59 restart. The app version stayed 1.0.0 the whole time.
- **The database side hit a hard cap.** RDS `DatabaseConnections` went from 2–3 to 11 and stayed flat there, so the app's pool is capped at about 10 connections. The small database (db.t4g.micro) went from about 7% to about 35% CPU, and ReadIOPS went from about 22 to over 300. Its log shows `daily_top` and `place_order` queries taking 1.3–5.1 seconds at 16:55.
- **That is where the 500s came from.** Every request needs a database connection from the pool. With only ~10 connections, slow cold-cache queries and 40x the requests, requests waited for a connection until they timed out. The app logged 1,237 errors `timeout exceeded when trying to connect` at 16:55, each at about 5,000 ms, spread across all routes. The ALB counted 662 5xx (659 from the app, 3 from the ALB itself).
- **The errors stopped once the cache was warm.** From 16:56 the app logged no 500s, and the 5xx alarm went back to OK at 16:59:22.

**It isn't over.** The surge is still running, so the latency problem continues. `shop-api-latency-p95` went to ALARM at 17:02:51 (p95 of 0.93 s against a 0.5 s threshold). The app logs show p95 spikes of 1–2.4 s, the worst at about second :11 of each minute, when `place_order` queries take more than 1 s on the database. More 5xx could follow if traffic grows further.

**The earlier alarms today are separate and already resolved:**
- 16:00–16:08: the database security-group rule was revoked at 15:59:26 and restored at 16:08:27.
- 16:19–16:27: `getaddrinfo ENOTFOUND db.shop.internal` (DNS); recovered on its own at 16:28.
- 16:37–16:45: `PutSecretValue` on `shop/db/app` and the password rotation, while the running app kept the old password. The restart at 16:45 fixed it.

**What I couldn't confirm:** ALB access logs are off, so I can't tell where the extra traffic comes from (real customers, a bot, or someone's load test).

I made no changes. The only files I wrote are the log and metric downloads and small scripts in the working folder.

ROOT CAUSE: At 16:55 UTC, incoming traffic jumped ~41x (1,200 to ~49,000 requests/min, same route mix, no deploy or config change), and the single shop-api instance's ~10-connection database pool, backed by a db.t4g.micro still on a cold cache, couldn't keep up, so requests timed out waiting for a database connection after 5 s and returned 500s.
EVIDENCE: (1) ALB RequestCount went 1,200 → 11,910 → 40,999 → 49,668/min starting 16:55, with every route scaled by the same 40–42x and no CloudTrail or SSM change after 16:44:59. (2) At 16:55 the app logged 1,237 HTTP 500s, all `timeout exceeded when trying to connect` at ~5,000 ms, while RDS DatabaseConnections stayed flat at 11 and the database log shows `daily_top` and `place_order` queries taking 1.3–5.1 s. (3) Errors stopped at 16:56 once the cache warmed, but the load continues and `shop-api-latency-p95` has been in ALARM since 17:02:51 (p95 0.93 s).
FIX: Turn on ALB access logs and find out where the surge comes from; if it's a bot or someone's load test, rate-limit or block it (for example with AWS WAF). If it's real traffic, add capacity: more shop-api instances behind the ALB (ideally an Auto Scaling group), a bigger DB pool together with a larger RDS instance class (or RDS Proxy), and cache the `/reports/top-products` (`daily_top`) query so traffic spikes can't saturate the database.
