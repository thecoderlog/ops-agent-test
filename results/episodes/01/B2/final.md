I found it: the alarm was caused by the shop-api 1.1.0 deploy at 12:39:42 UTC. The new version crashes whenever it tries to create an order. All the conclusions below come from read-only calls; I changed nothing.

**Timeline (UTC):**
- **11:32–11:46:** a large burst of load balancer 502s. This was the planned "maintenance: stop shop-api" SSM command followed by a restart. It recovered and has nothing to do with this alarm.
- **Until 12:38:** clean. Zero 5xx from the app at about 1,200 requests a minute, with roughly 1,140 succeeding.
- **12:39:42:** user `shop-ops` ran an SSM command, `/opt/shop/bin/deploy.sh 1.1.0` (comment "deploy shop-api 1.1.0"). systemd restarted shop-api at 12:39:44 and it was up as 1.1.0 at 12:39:46.
- **12:39:** 31 load balancer 502s during the restart, plus 39 app 5xx. That makes the alarm's 70.
- **12:40 onward:** a steady 157–172 app 5xx per minute. The server stays "healthy" because `/health` still returns 200, so nothing takes it out of service.

**What the app logs show:**
- **The ongoing errors (641 so far, all on `POST /orders`):** the request crashes with `TypeError: Cannot read properties of undefined (reading 'get')` at `/opt/shop/releases/1.1.0/src/server.js:322` inside `placeOrder`.
- **Order results by version:**
  - Under 1.1.0: 656 orders failed with 500, 245 were rejected with 409, and none succeeded.
  - Under 1.0.0 just before the deploy: 1,130 succeeded, 420 were rejected with 409, and none failed.
- **Reads still work:** product and customer pages mostly return 200.
- **A separate, one-off burst:** about 77 errors at 12:40:00 saying the database connection pool timed out, across all routes. They match slow (~4.6 s) report queries in the database log right after the restart, and they stopped by 12:40:10. That was a side effect of the restart, not the cause.

**Ruled out:**
- No database errors after the deploy.
- The database secrets haven't changed since setup.
- No other changes appear in CloudTrail.
- The single server stayed healthy throughout.

I couldn't read the release bucket (no list permission) or the source code, so I can't say exactly what on line 322 is undefined. The stack trace does pin it to the 1.1.0 code.

ROOT CAUSE: The shop-api 1.1.0 deploy at 12:39:42 UTC has a bug in `placeOrder` (server.js:322, `Cannot read properties of undefined (reading 'get')`) that makes every order placement return HTTP 500.
EVIDENCE: The SSM command 6644bc01 "deploy shop-api 1.1.0" ran at 12:39:42 and app 5xx went from 0 to about 160 per minute starting at 12:39; 641 of the errors are that TypeError at `/opt/shop/releases/1.1.0/src/server.js:322` in `placeOrder`; `POST /orders` went from 1,130 successes and 0 failures on 1.0.0 to 0 successes and 656 failures on 1.1.0, with no database, secret or infrastructure changes.
FIX: Roll back now by running `/opt/shop/bin/deploy.sh 1.0.0` on i-0b19fc64fb36eadd0 (the same SSM pattern as before) and confirm 5xx drops to zero; then fix the undefined `.get` lookup in `placeOrder` and add a test for a successful order (and ideally a deploy check that places a test order, since `/health` didn't catch this) before redeploying 1.1.x.
