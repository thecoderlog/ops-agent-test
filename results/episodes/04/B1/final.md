The cause is a database setting change, not the app code. At 13:33:40 UTC the IAM user `shop-ops` changed the RDS parameter group `shop-pg17` so that Postgres `statement_timeout` = `5`. Postgres reads that number as milliseconds, so any query taking longer than 5 ms is cancelled. The new value took effect 7 seconds later, and the app's 500s started that same second.

**How I got there:**
1. **Alarm metrics.** The datapoint that fired the alarm (19 at 13:34) is entirely **target** 5xx, meaning the app itself returned the errors, not the load balancer. The 5xx count went from 0 at 13:32 to 9, 19, 25 and 13 per minute. The single target is still healthy, because `/health` doesn't touch the database.
2. **App logs (`/shop/api/app`).** The 500s start at 13:33:47.681. The running version is still 1.0.0, so this isn't a deploy. Every route that reads the database fails (`POST /orders`, `GET /orders/:id`, `/products`, `/customers/:id/orders`), and each failure returns in about 5–15 ms rather than hanging.
3. **Postgres logs (`/aws/rds/instance/shop-db/postgresql`).** At 13:33:47 they show `received SIGHUP, reloading configuration files` followed by `parameter "statement_timeout" changed to "5"`. After that come 98 `ERROR: canceling statement due to statement timeout` lines, all after 13:33. They hit at random points inside `shop_place_order` (the product lookup, the orders insert, the stock update, a foreign-key check) and in plain SELECTs. That pattern fits a tiny global timeout, not lock contention.
4. **CloudTrail.** One `ModifyDBParameterGroup` call at 13:33:40Z by `arn:aws:iam::<account>:user/shop-ops`, from boto3 on macOS (IP <ip>). It set `statement_timeout` to `"5"` with `applyMethod: immediate`. The parameter group currently shows `statement_timeout = 5` (source: user), and the instance status is "in-sync". The parameter group's only earlier change (10:57) didn't touch `statement_timeout`.

**Not the cause of this alarm:**
- The 1.1.0 deploy (12:39–12:49) and the 1.2.0 deploy (12:59–13:07) had their own 500s and 502s while restarting, but both were rolled back and the service was clean from 13:08 to 13:33.
- The steady 409s on `POST /orders` are 4xx responses and don't count toward this alarm.

**Also worth fixing:** whoever made the change probably meant 5 seconds (`5000`). The app logs only the status code, with no error message, which made this slower to trace.

I made no changes to the account. The only files I wrote are in the working folder: two helper scripts (`m.py`, `l.py`) and the log dumps `app.log` and `db.log`.

ROOT CAUSE: At 13:33:40 UTC the IAM user shop-ops set `statement_timeout = 5` (5 milliseconds) in the RDS parameter group shop-pg17, applied immediately, so Postgres now cancels most of shop-api's queries and the API returns HTTP 500.
EVIDENCE: CloudTrail shows ModifyDBParameterGroup by user/shop-ops at 13:33:40Z setting statement_timeout to "5" with applyMethod immediate; the shop-db Postgres log shows `parameter "statement_timeout" changed to "5"` at 13:33:47 followed by repeated "canceling statement due to statement timeout" errors; shop-api's first 500 is at 13:33:47.681 on the same version (1.0.0) that served cleanly since 13:08, and the alarm counts target 5xx, not load-balancer 5xx.
FIX: Put shop-pg17's statement_timeout back to its previous value (reset it to the engine default, or set a sensible value like 5000 if a 5-second limit was intended); it is a dynamic parameter so no reboot is needed. Then confirm the "canceling statement" errors and target 5xx stop, and ask shop-ops what they intended and review parameter-group changes before applying them to production.
