I found the cause: a database setting changed by hand. At 13:33:40 the IAM user `shop-ops` set `statement_timeout = 5` on the RDS parameter group `shop-pg17`, using a boto3 script run from a Mac. Postgres reads a bare number for this setting as milliseconds, so every query that takes longer than 5 ms is now cancelled.

**Timeline (UTC):**
- **13:33:40** – CloudTrail records `ModifyDBParameterGroup` from `user/shop-ops`: `statement_timeout`="5", applied immediately to `shop-pg17`. The parameter group is attached to `shop-db` (Postgres 17.9) and shows "in-sync".
- **13:33:47** – The `shop-db` log shows `received SIGHUP, reloading configuration files` followed by `parameter "statement_timeout" changed to "5"`.
- **13:33:47** – In the same second, the first `ERROR: canceling statement due to statement timeout` appears in the DB log. The app (version 1.0.0, no new deploy) logs `unhandled error … canceling statement due to statement timeout` and returns 5xx.
- **13:33–13:36** – `HTTPCode_Target_5XX_Count` per minute is 9, 19, 25, 13. The 19 at 13:34 is the value that crossed the alarm threshold of 10.

**What else I checked:**
- **Which requests fail:** mostly `POST /orders`, which calls `shop_place_order()`. That function locks product rows (`FOR UPDATE`), updates stock and inserts order lines, so it regularly takes more than 5 ms. `GET /orders/:id` and `GET /customers/:id/orders` also fail. Fast queries still succeed, which is why only a few percent of requests fail.
- **Ruled out:** the single target is healthy and the instance's system logs show nothing unusual. Traffic is flat at about 1,200 requests a minute and there was no deploy, so the change is the only trigger in that window.

**Earlier episodes today:** there were separate 5xx bursts at about 12:22, 12:39–12:49 (about 180 a minute, with slow responses) and ELB 502s around 13:04. The 12:22 alarm doesn't show up in the per-minute load balancer metrics I pulled. None of these involved this setting, which wasn't changed until 13:33:40. They need their own look, but they did not cause this alarm.

I made no changes. Everything above came from read-only calls. Copies of the app logs, DB logs and the CloudTrail event are saved in the working folder.

ROOT CAUSE: At 13:33:40 UTC the IAM user shop-ops changed the RDS parameter group shop-pg17 to set statement_timeout = 5, which Postgres treats as 5 milliseconds, so shop-db now cancels order and lookup queries and shop-api returns 5xx.
EVIDENCE: CloudTrail shows ModifyDBParameterGroup by user/shop-ops at 13:33:40 setting statement_timeout="5" with immediate apply; the shop-db log shows `parameter "statement_timeout" changed to "5"` at 13:33:47, and the first "canceling statement due to statement timeout" error appears that same second; the app's 5xx (mainly POST /orders → shop_place_order) fail with that error and start at 13:33, matching the HTTPCode_Target_5XX_Count of 9/19/25/13 per minute that set off the alarm.
FIX: Revert statement_timeout on shop-pg17 to its previous value (reset to the engine default 0, or a deliberate value with a unit such as "30s"), confirm the timeout errors stop in the shop-db and app logs, then check with shop-ops what the change was meant to do and require review for parameter-group changes.
