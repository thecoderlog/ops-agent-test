The alarm is caused by the shop-api 1.1.0 deploy at 12:39:44 UTC. Since then, every order that isn't a 409 conflict fails with a 500 in the 1.1.0 code path for `POST /orders`. Reads are mostly fine. The database and the load balancer are healthy.

**Timeline (UTC)**
- **12:39:42**: SSM Run Command "deploy shop-api 1.1.0" runs `/opt/shop/bin/deploy.sh 1.1.0` on the only target, i-0b19fc64fb36eadd0. At 12:39:44 the host's system log shows `shop-deploy: deploying shop-api 1.1.0 (was 1.0.0)`.
- **12:39:45**: 1.1.0 starts listening, and the first `POST /orders` 500 comes 0.1 seconds later.
- **12:39 minute**: the load balancer's 5xx count jumps from about 0 to 70 (31 were 502s from the restart itself, 39 from the app). It is 157 and 172 in the next two minutes, and the alarm fired at 12:42:22.

**What the app logs show**
- Under 1.1.0, `POST /orders` has returned 0 × 201, 625 × 500 and 231 × 409. Under 1.0.0 just before, it was 826 × 201 and 318 × 409. So every order that would have succeeded now fails, about 150–200 a minute, and it hasn't let up.
- Each 500 logs the same error: `TypeError: Cannot read properties of undefined (reading 'get') at placeOrder (/opt/shop/releases/1.1.0/src/server.js:322:64) inside Array.map`.
- The GET routes keep returning 200.

**What I ruled out**
- **No config change:** no Parameter Store or other config writes went out with the deploy, so this is a code problem.
- **Load balancer and target:** the single target is healthy, because `/health` still returns 200.
- **Database:** shop-db is available, with 2–3 connections and low CPU.
- **Brief database timeouts at 12:40:01:** for about one second, 77 requests failed with "timeout exceeded when trying to connect". Slow queries (`place_order` and `daily_top`) were tying up the app's database connections just after the restart. This cleared by itself and hasn't come back.
- **Earlier 502s from 11:35 to 11:55:** this was the planned "maintenance: stop shop-api" from 11:39 to 11:51, so it's a separate event.

**Things I couldn't check**
- My user can't read the release bucket, so I couldn't open `server.js:322` to see exactly which object is undefined.
- The database logs show `place_order` queries running before the crash. I couldn't query the database, so I don't know if orders are saved before the 500 is returned. If they are, customers may have orders recorded that they were told failed. That's worth checking after the rollback.

I made no changes.

ROOT CAUSE: The shop-api 1.1.0 release deployed at 12:39:44 UTC has a bug in `placeOrder` (`server.js:322`, which calls `.get` on an undefined value inside an `Array.map`), so every `POST /orders` that isn't a 409 now fails with HTTP 500.
EVIDENCE: The SSM "deploy shop-api 1.1.0" command and the host log line "deploying shop-api 1.1.0 (was 1.0.0)" at 12:39:44 match the start of the 5xx spike in the 12:39 minute; since then, 1.1.0 has logged 625 × 500 and 0 × 201 on `POST /orders`, each with "TypeError: Cannot read properties of undefined (reading 'get') at placeOrder (`/opt/shop/releases/1.1.0/src/server.js:322:64`)", while 1.0.0 returned 826 × 201 just before; target health, the database and config are all normal, and GET routes still return 200.
FIX: Roll back now with `/opt/shop/bin/deploy.sh 1.0.0` on i-0b19fc64fb36eadd0 and confirm `POST /orders` returns 201s again and the alarm clears; then fix the undefined value at `server.js:322` in 1.1.0, add a test that places an order, and check the database for orders saved by requests that returned 500 after 12:39:45.
