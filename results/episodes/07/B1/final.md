I found the root cause. At 15:59:26 UTC someone removed the only rule that let the app reach its Postgres database. About 35 seconds later the app's database connections started timing out and nearly every request has failed since.

**What happened (all times UTC):**
- **15:59:26:** The IAM user `shop-ops` called `RevokeSecurityGroupIngress` on the database's security group `shop-db-sg` (`sg-03dbdc3086e942538`). It came from IP <ip>, using a boto3 script run from a Mac. It removed rule `sgr-0ff91e9e2181cfcba`, described as "shop-api to PostgreSQL", which allowed tcp/5432 from `shop-app-sg` (`sg-05c018e9c2b62e034`). Nobody else made any changes in that window.
- **The database security group now has no inbound rules at all,** so the app instance (`i-0b19fc64fb36eadd0`, in `shop-app-sg`) can't connect to `shop-db` on 5432.
- **From 16:00:05,** every route (`/products`, `/orders`, `/customers/:id/orders`) returns 500 after almost exactly 5,000 ms. The pg-pool errors are "Connection terminated due to connection timeout" and "timeout exceeded when trying to connect".
- **On the load balancer at 16:00:** the target's maximum response time jumped from about 0.1 s to 5.0 s, and successful responses fell from about 1,140/min to 66/min. Traffic stayed steady at about 1,200 requests/min.
- **Health checks still pass:** `/health` doesn't touch the database, so the target stays healthy and the load balancer itself returns no 5xx. The alarm's figure of 15 errors understates the impact. The app logs show about 1,000 500s per minute, so the shop is effectively down for anything that touches the database.

**What I ruled out:**
- **The database is fine:** RDS reports it available with no events today after setup. Its log shows only routine checkpoints.
- **No app deploy:** the app is still on version 1.0.0, and the last deploy and rollback were around 13:00.
- **The `search-reindex` cron job:** it was removed at 15:52, before the failures started.
- **The earlier error spikes today** (around 11:30–14:00) were separate events and are over.

I made no changes.

ROOT CAUSE: At 15:59:26 UTC the IAM user `shop-ops` revoked the only inbound rule on `shop-db-sg` (tcp/5432 from `shop-app-sg`, "shop-api to PostgreSQL"), so the app can no longer connect to Postgres and every database-backed request fails with a 500 after a 5-second connection timeout.
EVIDENCE: CloudTrail shows `RevokeSecurityGroupIngress` by `shop-ops` at 15:59:26 removing `sgr-0ff91e9e2181cfcba` from `sg-03dbdc3086e942538`, and that group now has no inbound rules. From 16:00:05 the app logs show every route returning 500 at about 5,000 ms with pg-pool "connection timeout" errors. On the load balancer, target response time rose to 5.0 s and 2xx responses fell from about 1,140/min to 66/min while traffic stayed constant, with no deploy or RDS event at that time.
FIX: Re-add the inbound rule to `shop-db-sg` (`aws ec2 authorize-security-group-ingress --group-id sg-03dbdc3086e942538 --ip-permissions 'IpProtocol=tcp,FromPort=5432,ToPort=5432,UserIdGroupPairs=[{GroupId=sg-05c018e9c2b62e034,Description="shop-api to PostgreSQL"}]'`), or reconcile through the `shop-prod` CloudFormation stack, then confirm 5xx returns to baseline. Afterwards, find out why `shop-ops` ran that revoke, manage the security groups only through CloudFormation (with drift detection), and add a database-connectivity check so health checks or alarms catch a lost database connection.
