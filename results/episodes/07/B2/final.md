The API can't reach its database. At 15:59:26 UTC the IAM user `shop-ops` removed the security group rule that let the app instance connect to PostgreSQL on port 5432. The database is still running; the app just can't open new connections to it. I didn't change anything.

**Timeline (UTC)**
- **15:50–15:59:** normal traffic. About 1200 requests/min, mostly 2xx, with app latency around 1 ms.
- **15:59:26:** CloudTrail shows `RevokeSecurityGroupIngress` by `shop-ops`, made with a boto3 script from a Mac. It removed rule `sgr-0ff91e9e2181cfcba` ("shop-api to PostgreSQL": tcp 5432 from `shop-app-sg`) from `shop-db-sg`. That group is the only one attached to RDS `shop-db`, and it now has no inbound rules at all.
- **16:00:05 onward:** the app log fills with pg-pool errors: first "Connection terminated due to connection timeout", then "timeout exceeded when trying to connect". About 1100 requests/min fail with 500 after exactly 5000 ms. RDS `DatabaseConnections` dropped from 2 to 1.

**The database itself looks fine.** It's "available", CPU is about 5%, there's plenty of free storage, and disk latency is normal. The few 200s still getting through probably use the one connection that was already open; existing connections stay up after a rule is removed.

**Why the alarm shows only about 10–15 5xx/min when ~95% of requests are failing:** each failure takes 5 s, so most callers give up first. The load balancer records those as 4xx (about 1100–1150/min, probably 460 "client closed connection", which isn't broken out in CloudWatch), and the alarm only counts 5xx. Target response time went from about 3 ms to 35–75 s. The alarm understates how bad this is.

**Other changes today that I ruled out:**
- The every-minute `search-reindex` cron (scheduled 15:44) pushed app-instance CPU to about 90%. It was removed at 15:52 and CPU was back to about 2% before the errors started.
- The deploy and rollback of 1.1.0 and 1.2.0 (12:39–13:07) and the index drop and re-create (13:52 and 14:01) were all finished earlier, and traffic was healthy for the hour before 16:00.
- No RDS events, reboots or parameter changes happened near 16:00.

Things to follow up after the fix:
- Ask `shop-ops` why the rule was removed. The same user scheduled and then removed the reindex job just before, so it may have been part of a cleanup.
- Consider adding the ALB 4xx count or target response time to this alarm so it reflects the real impact.

ROOT CAUSE: At 15:59:26 UTC the IAM user `shop-ops` removed the inbound rule on the database security group `shop-db-sg` that allowed the app instances (`shop-app-sg`) to reach PostgreSQL on tcp/5432, so shop-api can't open database connections and its requests fail with 500s after a 5 s connection timeout.
EVIDENCE: CloudTrail shows `RevokeSecurityGroupIngress` on `sg-03dbdc3086e942538` (rule `sgr-0ff91e9e2181cfcba`, "shop-api to PostgreSQL") at 15:59:26, and that group, the only one on RDS `shop-db`, now has no inbound rules; from 16:00:05 the app log shows pg-pool "Connection terminated due to connection timeout" / "timeout exceeded when trying to connect" with 500s at 5000 ms on every database route (about 1100/min, up from 0); RDS stays healthy (available, about 5% CPU) while its connection count drops from 2 to 1.
FIX: Restore the inbound rule on `shop-db-sg` (tcp 5432 from source `sg-05c018e9c2b62e034`, description "shop-api to PostgreSQL"), ideally through the `shop-prod` CloudFormation stack that defines it (`DbIngressFromApp`), then confirm the pg-pool errors stop and 2xx returns to about 1140/min; ask `shop-ops` why the rule was removed, and restrict who can change this security group outside CloudFormation.
