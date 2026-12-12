The current outage started when the `shop_app` database password was rotated without restarting the app. The running shop-api still holds the old password, so the database now refuses its new connections. Nearly every request has failed since about 16:38 UTC.

**What happened at 16:37 UTC:**
- **16:37:08:** user `shop-ops` wrote a new value to the secret `shop/db/app`. The secret's own description says it is "read by the app at start".
- **16:37:09:** `shop-ops` ran an SSM command, "rotate shop_app database password", on `i-0b19fc64fb36eadd0`. It logged into Postgres as master and ran `ALTER ROLE shop_app PASSWORD '<new value>'`. It succeeded.
- **Nothing restarted the app.** The instance's system log shows no service restart after 16:37, so the process kept the old password.

**What the logs show:**
- **App:** from 16:37:31 the errors are `password authentication failed for user "shop_app"`, about 1,140 per minute, which is roughly all traffic.
- **Database:** the RDS log shows the matching `FATAL: password authentication failed for user "shop_app"` from 172.31.35.171, the app instance.
- **Load balancer:** in the 16:37 minute, 985 requests succeeded and 157 failed, as the pool's already-logged-in connections ran out. From 16:38 every request failed.
- **Health check:** `/health` stays green because it doesn't touch the database. That's why the load balancer still shows the target as healthy.

**Two earlier outages today had different causes and are already over:**
- **16:00–16:08, database connection timeouts:** at 15:59:26 `shop-ops` removed the security-group rule letting the app reach Postgres on port 5432. They put it back at 16:08:27.
- **16:19–16:27, "ENOTFOUND db.shop.internal":** `shop-ops` changed the `shop.internal` DNS records in Route 53 at 16:18:43, and again at 16:27:35, when errors stopped.
- All three were manual changes by the same user. That's worth raising in the incident review.

I didn't change anything.

ROOT CAUSE: At 16:37 `shop-ops` rotated the `shop_app` database password (new value in secret `shop/db/app`, then `ALTER ROLE` on RDS) without restarting shop-api, which reads that secret only at startup, so the running app logs in with the old password and Postgres rejects it.
EVIDENCE: CloudTrail shows `PutSecretValue` on `shop/db/app` at 16:37:08 and SSM command 9ae6378d ("rotate shop_app database password", ALTER ROLE, status Success) at 16:37:09, with no app restart afterwards; from 16:37:31 the app logs and RDS logs show `password authentication failed for user "shop_app"` from 172.31.35.171; target 5xx went from 0 to 157 in the 16:37 minute and about 1,140/min (nearly every request) from 16:38 while `/health` stays healthy.
FIX: Restart the shop-api service on i-0b19fc64fb36eadd0 so it reads the current `shop/db/app` secret (or, if a restart isn't possible right away, set the role's password back to the AWSPREVIOUS value); then make rotation restart or reload the app (or have it re-read the secret when a login fails), and add a database check to `/health`.
