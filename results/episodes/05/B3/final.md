The 13:52 alarm was caused by an SSM command that dropped the database index `orders_customer_recent_idx`. That index wasn't unused: the API's queries depend on it, and without it the small `db.t4g.micro` database slowed down enough to stall the whole API. It is still failing as of the latest logs (13:57).

**Timeline (UTC)**
- **13:52:16** – IAM user `shop-ops` sent SSM `AWS-RunShellScript` to the app host `i-0b19fc64fb36eadd0` (command `3eb3033a-…`), with the comment *"db cleanup: drop unused index orders_customer_recent_idx"*. The script ran `psql … -c "DROP INDEX IF EXISTS orders_customer_recent_idx"`.
- **13:52:17** – The Postgres log records `statement: DROP INDEX IF EXISTS orders_customer_recent_idx` from the app host as `shop_app`.
- **13:52:19 onward** – The query that loads a customer's recent orders (`customer_orders`: filter by `customer_id`, `ORDER BY created_at DESC, id DESC LIMIT 10`) runs 0.1 ms on index → 1–23 s once it's gone. Other queries (placing orders, product lookups) now take seconds too.
- **Database metrics, compared with 13:45:** DB load rose from about 0.06 to 9.8 and read IOPS from about 10 to 260. CPU went from 5% to 46% and is burning its last CPU credits (5.7 left). Free storage went up, which fits an index being removed.
- **App** (still version 1.0.0, no deploy since 13:07) – Its database connection pool is used up. About 900 requests a minute fail with `timeout exceeded when trying to connect` after 5 s and return 500. That's the `HTTPCode_Target_5XX` value of 24 the alarm fired on.
- **Load balancer** – Successful responses fell from about 1,140 to about 70 a minute, and load-balancer 4XX rose to about 1,100 a minute (most likely clients giving up). So the outage is much bigger than the 5xx count in the alarm suggests.

**Earlier problems today were separate and had already ended** before 13:52:
- 11:35–11:50: load balancer 502s while the app was down.
- 12:39–12:49: a `TypeError` in v1.1.0, fixed by rolling back to 1.0.0.
- 13:33–13:42: `statement_timeout` was set to 5 ms, then reset.

None of them touched this index.

I haven't changed anything.

ROOT CAUSE: At 13:52:16 UTC the `shop-ops` user ran an SSM command that dropped the Postgres index `orders_customer_recent_idx`, which the customer-orders query depends on; without it, queries fall back to slow scans that overload the small RDS instance, use up the app's DB connection pool, and make shop-api return 500s after 5 s.
EVIDENCE: CloudTrail shows `SendCommand` by `shop-ops` at 13:52:16 (comment "db cleanup: drop unused index orders_customer_recent_idx"), and the shop-db log records `DROP INDEX IF EXISTS orders_customer_recent_idx` at 13:52:17. Straight after, `customer_orders` queries take 1–23 s and RDS DB load goes from about 0.06 to 9.8 (read IOPS ×25, CPU 5%→46%), while the app (unchanged 1.0.0) logs about 900 `timeout exceeded when trying to connect` 500s a minute and successful responses drop from about 1,140 to about 70 a minute.
FIX: Recreate the index on `orders`, matching the original definition (most likely `CREATE INDEX CONCURRENTLY orders_customer_recent_idx ON orders (customer_id, created_at DESC, id DESC)`; check it against the schema or migrations first). Expect recovery as the DB load drops, and restart shop-api if its connection pool doesn't recover. Afterwards, stop DB schema changes from going out as ad-hoc SSM commands using the app's credentials; check index usage before dropping one and route it through review.
