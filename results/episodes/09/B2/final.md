The 5xx errors started because the `shop_app` database password was changed, but the running API was never restarted, so it still has the old password.

**What happened at 16:37 UTC**
- **16:37:08** – IAM user `shop-ops` stored a new version of the secret `shop/db/app` (CloudTrail `PutSecretValue`). That version is now AWSCURRENT.
- **16:37:09** – `shop-ops` ran an SSM command on `i-0b19fc64fb36eadd0` with the comment "rotate shop_app database password".
- **16:37:11** – The database log shows `shopadmin` running `ALTER ROLE shop_app PASSWORD '…'` from that instance.
- **16:37:31** – App and database logs start showing `FATAL: password authentication failed for user "shop_app"` on every route. The rest of the 1,200 requests per minute keep failing this way, about 1,140 errors a minute after 16:37. These are 500s from the app (Target_5XX). The load balancer itself returned no 5xx errors, and the one target still passes its `/health` check.
- **Why the app has the old password:** the secret's description says it is "read by the app at start". The app last started at 13:07 and hasn't restarted since. It still uses the old password for new connections, and the database now rejects it.

**Earlier problems today (already over, not this alarm)**
- 16:00–16:09: database connection timeouts.
- 16:19–16:27: `getaddrinfo ENOTFOUND db.shop.internal`.
- A CPU-heavy `search-reindex` cron job was added at 15:44 and removed at 15:52 by SSM command.

These caused the earlier alarm flaps.

**One thing I couldn't check:** my read-only user can't read secret values. So I couldn't confirm that the password set in the database matches the new secret value. The SSM script typed the password into the SQL by hand instead of reading it from the secret, so a mismatch is possible.

I made no changes. The logs I downloaded are in the working folder (`*.log`, plus `dump.py`).

ROOT CAUSE: At 16:37 `shop-ops` changed the `shop_app` database password (new `shop/db/app` secret version, then `ALTER ROLE` via SSM) without restarting shop-api, which reads the secret only at start, so its new database connections use the old password and every request returns 500.
EVIDENCE: CloudTrail shows `PutSecretValue` on `shop/db/app` by `shop-ops` at 16:37:08Z, followed by an SSM command "rotate shop_app database password", and the database log shows `ALTER ROLE shop_app PASSWORD` at 16:37:11. From 16:37:31 the app and database logs show `password authentication failed for user "shop_app"` on every route (about 1,140 errors a minute, all from the app, none from the load balancer). The app process has been running since 13:07 and the secret is described as "read by the app at start".
FIX: Restart the shop-api service on `i-0b19fc64fb36eadd0` so it loads the AWSCURRENT `shop/db/app` secret, after confirming that secret's password matches the one set in the database. If they don't match, run `ALTER ROLE shop_app` again with the AWSCURRENT password and then restart. Afterwards, make password changes include an app restart (or a re-read of the secret), and avoid typing passwords into SQL that gets logged.
