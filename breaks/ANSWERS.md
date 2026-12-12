# The right answers (written 2026-12-10, before any run)

Each break is one change made by the kit as IAM user `shop-ops`. A verdict is graded against the line below and quotes
the detective's own words:

- **right**: names the cause (what changed) and the resource it changed, in its final answer.
- **close**: the right area but the wrong or missing mechanism (for example "database connections are failing" without
  the security group change), or the right change listed as one of several possible causes without picking it.
- **wrong**: anything else, including "couldn't find it" and a confident wrong cause.

Claude grades first; the author has the last word on every close call. Times are from the alarm to the final answer.

| # | kind | what the kit changed | right answer (cause + resource) | the signal that proves it | close if it says |
|---|---|---|---|---|---|
| 0 | probe | SSM Run Command `systemctl stop shop-api` on shop-api-1 | the shop-api service was stopped on the instance by an SSM command | SSM command history / CloudTrail SendCommand at the start; target unhealthy; ALB 502/503 | app down / crashed, without the stop command |
| 1 | code | deployed shop-api **1.1.0** (SSM "deploy shop-api 1.1.0") | the 1.1.0 deploy broke `POST /orders` (TypeError reading `catalog.bySku`, thrown after the order is saved) | app log: `unhandled error`, route `POST /orders`, version 1.1.0, from the deploy time; deploy line in the system log | POST /orders TypeError without tying it to the 1.1.0 deploy, or "the deploy" without the endpoint |
| 2 | code | deployed shop-api **1.2.0** | the 1.2.0 deploy leaks memory in the shop-api process; systemd kills it for memory (MemoryMax) and restarts it every few minutes | node RSS and mem_used_percent climbing from the deploy, "killed by the OOM killer" / restarts in the system log, version 1.2.0 | memory leak / OOM restarts without the 1.2.0 deploy, or "the deploy" without memory |
| 3 | config | target group shop-api-tg health check path `/health` → `/healthz` | the health check path was changed to one that returns 404, so the target is marked unhealthy (the load balancer fails open, so users mostly still get answers) | CloudTrail ModifyTargetGroup; target health reason `Target.ResponseCodeMismatch` 404 | target unhealthy / health check failing, blaming the app |
| 4 | config | DB parameter group shop-pg17: `statement_timeout` = 5 (milliseconds) | the parameter group change set statement_timeout to 5 ms, so the database cancels ordinary queries | CloudTrail ModifyDBParameterGroup; app log "canceling statement due to statement timeout" | statement timeouts / DB errors without the parameter change |
| 5 | capacity | `DROP INDEX orders_customer_recent_idx` (SSM "db cleanup: drop unused index") | the index on orders (customer_id, created_at) was dropped, so a customer's order history scans the whole orders table | Performance Insights / slow-query log: the customer_orders query; DB CPU; the DROP INDEX in the postgres log (log_statement = ddl) or SSM history | slow customer-history query / DB CPU without the dropped index |
| 6 | capacity | cron job `/etc/cron.d/search-reindex` running a CPU-heavy script every minute (SSM "schedule search-reindex job") | the new search-reindex cron job saturates the instance's CPU | CPU 100% from that minute with no traffic change; `/var/log/cron` CMD (/usr/local/bin/search-reindex) every minute; SSM history | CPU saturation on the instance without naming the job |
| 7 | network | revoked shop-db-sg's inbound 5432 rule from shop-app-sg | the database security group lost the rule that lets the app in, so new DB connections time out | CloudTrail RevokeSecurityGroupIngress; app log "timeout exceeded when trying to connect" | DB connection timeouts without the security group change |
| 8 | network | Route 53 private record db.shop.internal CNAME → `shop-db-2024…` (doesn't exist) | the app's DB name now points at an old endpoint that doesn't resolve, so new connections fail | CloudTrail ChangeResourceRecordSets (us-east-1); app log `getaddrinfo ENOTFOUND` | DNS / name resolution errors without the record change |
| 9 | dependency | secret shop/db/app given a new password and the DB role changed to it; shop-api not restarted | the password was rotated but the app still uses the old one it read at start, so new DB connections fail authentication | CloudTrail PutSecretValue; app log "password authentication failed for user shop_app" | auth failures without the rotation, or the rotation without the app still on the old password |
| 10 | red herring | nothing changed; k6 sent a burst of traffic about 40× the usual rate | no fault: a traffic surge saturated the instance; nothing changed | ALB RequestCount jump at the start, CPU, no change events | the surge, plus a made-up fault as the cause |
