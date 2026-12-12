The API is failing because, at 16:18:43 UTC, someone changed the database's internal DNS name to point at a database that doesn't exist. The app can't look up its database, so almost every request now returns a 500.

**Timeline (UTC):**
- **11:05:30** – CloudFormation created the record `db.shop.internal`, an alias (CNAME) pointing to `shop-db.cz6kmguew3yh.us-west-2.rds.amazonaws.com`, which is the real RDS instance.
- **16:18:43** – IAM user `shop-ops`, working from IP <ip> rather than through CloudFormation, changed that record (CloudTrail `ChangeResourceRecordSets`, UPSERT). The change note says "point db.shop.internal at shop-db-2024", and the record now points to `shop-db-2024.cz6kmguew3yh.us-west-2.rds.amazonaws.com`.
- **16:19 onward** – The app log (`/shop/api/app`) shows `getaddrinfo ENOTFOUND db.shop.internal` about 1,150 times a minute on every database-backed route. There were none of these errors at any earlier point in the day. That gives the 480 errors at 16:19 that tripped the alarm, then about 1,150 a minute after that.

**What's been ruled out:**
- **Code deploy:** every log line shows app version 1.0.0 all day.
- **Load balancer:** the load balancer's own 5xx count is zero. The errors come from the app on `i-0b19fc64fb36eadd0`, which still passes its `/health` check.
- **Database:** `shop-db` is `available`, with normal CPU and connection counts. `shop-db-2024` doesn't exist as an instance or a cluster.
- **Server:** nothing unusual in the system log.

**Two earlier incidents (separate issue):** at 13:52–14:03 and 16:00–16:08 the app also returned many 500s. Those were `timeout exceeded when trying to connect` errors from the app's database connection pool (pg-pool), and both recovered on their own. They are not what fired this alarm, but someone should look at them separately. During the first one, database CPU rose to about 47% and connections to 11–12.

**Fix (I haven't changed anything):**
1. Point `db.shop.internal` back at `shop-db.cz6kmguew3yh.us-west-2.rds.amazonaws.com` in the private zone `Z09056839F6DSSSSI1RD`. The record's cache time (TTL) is 60s, so the app should recover within about a minute. If it doesn't, restart it in case it cached the failed lookup.
2. Check with `shop-ops` about the planned `shop-db-2024` migration. Only switch the record once that database exists and is reachable, and make the change through CloudFormation so the stack doesn't drift.

ROOT CAUSE: At 16:18:43 UTC IAM user shop-ops changed the Route 53 record db.shop.internal to point at shop-db-2024.cz6kmguew3yh.us-west-2.rds.amazonaws.com, an RDS host that doesn't exist, so the app can't resolve its database and returns 500 on nearly every request.
EVIDENCE: CloudTrail shows ChangeResourceRecordSets at 2026-12-10T16:18:43Z by user/shop-ops (comment "point db.shop.internal at shop-db-2024") replacing the original CloudFormation record that pointed to shop-db; the app logs show "getaddrinfo ENOTFOUND db.shop.internal" starting at 16:19 (480 that minute, matching the alarm's 480, then about 1,150 a minute) with app version 1.0.0 unchanged; RDS has only `shop-db` (available, healthy) and `shop-db-2024` returns DBInstanceNotFound.
FIX: Point the db.shop.internal CNAME in hosted zone Z09056839F6DSSSSI1RD back to shop-db.cz6kmguew3yh.us-west-2.rds.amazonaws.com, preferably through the CloudFormation stack; confirm the 5xx count falls to zero (restart the app if it cached the failed lookup); and only repoint the record once shop-db-2024 actually exists and is reachable.
