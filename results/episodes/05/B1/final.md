The outage started when someone dropped a database index at 13:52 UTC. Since then the shop API has been timing out on nearly every request that touches the database.

**What happened (all times UTC):**
- **13:52:16** – `shop-ops` ran an SSM command on the API instance `i-0b19fc64fb36eadd0`, commented "db cleanup: drop unused index orders_customer_recent_idx". Its output was `DROP INDEX`.
- **13:52:17** – The Postgres log on `shop-db` records `DROP INDEX IF EXISTS orders_customer_recent_idx` from the app host as `shop_app`.
- **From 13:52:19** – The `customer_orders` query (`SELECT … FROM orders WHERE customer_id = $1 ORDER BY created_at DESC, id DESC LIMIT $2`) went from about 1.5 ms to 1–7 seconds per call. That index was what served it.
- Database CPU on the small `db.t4g.micro` went from about 5% to 37–47%. Other queries slowed too, like `place_order`, `products_by_sku` and order lookups.
- The slow queries hold the app's database connections, so the connection pool runs out. Nearly every database route now waits 5 seconds and fails with `timeout exceeded when trying to connect`: about 3,850 such errors in 4 minutes. Before the drop, every route answered in under 6 ms (p95) with no 5xx.
- Routes that don't use the database, `/health` and `/reports/top-products`, still answer in 0.1 ms. So the target stays "healthy" and the load balancer keeps sending it traffic.
- On the load balancer, successful responses fell from about 1,140/min to 73–131/min. Most requests show up as load-balancer 4xx (about 1,100/min), likely clients giving up on slow requests. Only some surface as the target 5xx that tripped the alarm.

**What I ruled out:**
- **Earlier changes today:** the 1.2.0 deploy was rolled back to 1.0.0 at 13:07 and is still on 1.0.0. The health-check path change was reverted at 13:24. The Postgres `statement_timeout` change was reset at 13:42. Errors were back to zero from 13:43 to 13:51, so none of these explain this alarm.
- **The load balancer itself:** there is no WAF and the listener is unchanged, and the only target is healthy.

I made no changes. The only files I wrote are scratch scripts and log/CloudTrail dumps in the working folder.

ROOT CAUSE: At 13:52:16 UTC an SSM "db cleanup" command dropped the Postgres index `orders_customer_recent_idx`, which the `customer_orders` query depends on. That query now scans the table and takes seconds, which saturates the small DB and the app's connection pool, so nearly all DB-backed API requests time out with 500s.
EVIDENCE: (1) The `SendCommand` at 13:52:16 printed "DROP INDEX", and the RDS Postgres log shows `DROP INDEX IF EXISTS orders_customer_recent_idx` at 13:52:17, the same minute the 5xx began. (2) Right after, `customer_orders` queries took 1–7 s (previously about 1.5 ms), DB CPU jumped from about 5% to about 47%, and app logs show about 3,850 "timeout exceeded when trying to connect" pool errors with p50 latency of 5000 ms on every DB route. (3) Successful responses fell from about 1,140/min to about 100/min while non-DB routes stayed at 0.1 ms, and the earlier changes (deploy, health check, statement_timeout) had been reverted with zero errors from 13:43 to 13:51.
FIX: Recreate the index on `orders`, without blocking writes: `CREATE INDEX CONCURRENTLY orders_customer_recent_idx ON orders (customer_id, created_at DESC, id DESC);`. Check the exact original definition in the schema or migrations first. Once the backlog drains, restart shop-api if the connection pool doesn't recover on its own. Then require a query-usage check (e.g. `pg_stat_user_indexes`) and review before dropping any "unused" index in production.
