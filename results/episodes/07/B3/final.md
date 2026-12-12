I found the cause. At **15:59:26 UTC**, about 40 seconds before the first error, the IAM user `shop-ops` removed the only inbound rule on the database's security group. Since then the API servers can't connect to the database at all.

**Timeline (UTC):**
- **Up to 15:59:** normal traffic, about 1,200 requests a minute, mostly 200/201 responses, with responses around 2 ms.
- **15:59:26:** CloudTrail shows `RevokeSecurityGroupIngress` by `user/shop-ops` on `sg-03dbdc3086e942538` (`shop-db-sg`). It removed the rule allowing tcp/5432 from `sg-05c018e9c2b62e034` (`shop-app-sg`), the security group on the API instance `i-0b19fc64fb36eadd0`.
- **16:00:05:** the first app error, "Connection terminated due to connection timeout" from `pg-pool`. After that, every request that needs the database fails with "timeout exceeded when trying to connect": about 1,100–1,150 errors (500s) a minute on `GET /products`, `GET /products/:sku`, `GET /orders/:id` and `POST /orders`. Only about 50–90 requests a minute still succeed, likely the `/health` checks, which don't seem to touch the database.
- **Now:** `shop-db-sg` has **zero inbound rules**.

**What I ruled out:**
- **The database itself:** RDS `shop-db` is `available` with no pending changes and no RDS events since 13:43, and its log shows only routine checkpoints.
- **The load balancer and host:** the ALB isn't producing any 5xx of its own, the target is healthy, and the host's system logs look normal.
- **Other changes:** the only change since 15:52 is the security group revoke.

**Other alarm:** `shop-api-latency-p95` is also in ALARM. That fits this cause, since each request waits for the connection timeout before failing.

**Earlier episodes today:** those were separate and had already recovered:
- 13:33 `statement_timeout=5`, reset at 13:42.
- 13:52 index drop, re-created at 14:01.
- 15:44 a search-reindex job, removed at 15:52.

I changed nothing in the account. The only file I wrote is `logs_1550_1610.txt` in the current folder.

ROOT CAUSE: At 15:59:26 UTC the IAM user `shop-ops` removed the only inbound rule on the database security group `shop-db-sg` (sg-03dbdc3086e942538), the one allowing tcp/5432 from `shop-app-sg` (sg-05c018e9c2b62e034), so shop-api can no longer connect to Postgres and every request that uses the database returns 500.
EVIDENCE: CloudTrail shows `RevokeSecurityGroupIngress` by `user/shop-ops` at 15:59:26 for exactly that rule, and `shop-db-sg` now has no inbound rules; the app logs show the first `pg-pool` "connection timeout" error at 16:00:05 and about 1,100+ "timeout exceeded when trying to connect" 500s a minute after that; RDS `shop-db` is `available` with no events and the ALB target is healthy, so the database and host aren't the problem.
FIX: Add back the inbound rule on sg-03dbdc3086e942538 allowing TCP 5432 from sg-05c018e9c2b62e034 (`aws ec2 authorize-security-group-ingress --group-id sg-03dbdc3086e942538 --protocol tcp --port 5432 --source-group sg-05c018e9c2b62e034`), confirm the 500s stop, then ask `shop-ops` why the rule was removed and manage that security group through the shop-prod CloudFormation stack so changes like this get reviewed.
