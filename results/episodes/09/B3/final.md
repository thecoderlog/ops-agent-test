I found the cause. The 16:37 alarm was triggered by a database password rotation that changed the password in the database while the running app kept using the old one.

**Timeline (UTC):**
- **16:37:08**: The `shop-ops` user updated the app's database login secret `shop/db/app` with a new password (CloudTrail `PutSecretValue`; the secret now has a new current version).
- **16:37:09**: `shop-ops` sent an SSM command, "rotate shop_app database password", to the app server `i-0b19fc64fb36eadd0`. The script read the new password from the secret and ran `ALTER ROLE shop_app PASSWORD '…'` on the database as the admin user. The database log records this at 16:37:11, and the command finished with Success.
- **From 16:37:31**: The database rejects every new connection with `FATAL: password authentication failed for user "shop_app"` (6,265 lines so far). The app returns 500 on each request (about 1,140 per minute), and responses are fast, about 2–7 ms. The ALB marks the target healthy because `/health` doesn't touch the database.
- **Why the app is out of step:** the secret's description says it is "read by the app at start". The app last started at 13:07:42 and hasn't restarted since, so it still holds the old password. The rotation changed the database and the secret but never restarted the app.

The new password value is now known to both the database and the secret, so restarting the app should be enough to recover.

**Earlier bursts today (already recovered, not the cause of this alarm):**
- **16:00–16:08:** "timeout exceeded when trying to connect". In CloudTrail, `shop-ops` removed the security-group rule allowing the app to reach PostgreSQL on port 5432 at 15:59:26 and put it back at 16:08:27.
- **16:19–16:27:** `getaddrinfo ENOTFOUND db.shop.internal`, a DNS problem that cleared by itself. I didn't look into its cause.
- **15:45–15:52:** a `search-reindex` cron job ran every minute until it was removed. None of these is happening now.

**Two things you should know:**
- **The password is in plaintext in the logs.** The database is set to log statements, so the RDS log group `/aws/rds/instance/shop-db/postgresql` contains the new password in plaintext. It is also in my local copy, `rds.log`. Treat it as exposed: once the service is back, rotate it again and turn off statement logging for `ALTER ROLE`.
- **Files I created** in the current folder: `app.log`, `sys.log`, `rds.log`, `fetch.py` and `ct.py`. Delete `rds.log` when you're done because of the password.

I made no changes in the account.

ROOT CAUSE: At 16:37 UTC `shop-ops` rotated the `shop_app` database password (new value in the `shop/db/app` secret, then `ALTER ROLE` on the database through SSM) but didn't restart shop-api, which reads the secret only at startup, so every new database connection fails authentication and the API returns 500s.
EVIDENCE: (1) CloudTrail shows `shop-ops` `PutSecretValue` on `shop/db/app` at 16:37:08 and SSM `SendCommand` "rotate shop_app database password" at 16:37:09, and the database log shows `ALTER ROLE shop_app PASSWORD` at 16:37:11; (2) from 16:37:31 the database logs `password authentication failed for user "shop_app"` and the app logs 500s with the same error, matching the 157 errors at 16:37 and about 1,140 per minute after; (3) the app last started at 13:07:42, and the secret's description says it is "read by the app at start", so the app still uses the old password.
FIX: Restart the shop-api service on `i-0b19fc64fb36eadd0` so it loads the current secret, which already matches the database. If it can't be restarted, set the database password back to the `AWSPREVIOUS` secret value instead. Then rotate again, because the password is in plaintext in the RDS logs. Change the rotation runbook to restart the app or re-read the secret, or use the two-user alternating rotation method, and stop logging `ALTER ROLE` statements.
