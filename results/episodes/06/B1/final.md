The CPU spike isn't coming from the shop API. A new cron job installed on the instance at 15:44:45 UTC is burning both CPUs on purpose.

**How it happened**
- At **15:44:45 UTC**, IAM user `shop-ops` ran SSM command `2b27e4cf-c8df-4355-b718-32bbdaddea89` on `i-0b19fc64fb36eadd0`. The command ran from a laptop at <ip> using boto3, and its comment was "schedule search-reindex job (every minute)". It did two things:
  - It created `/usr/local/bin/search-reindex`, which starts two `timeout 55 sh -c 'while :; do gzip -9 -c /opt/shop/current/src/*.js > /dev/null; done'` loops. These compress the app's source files over and over and throw the output away, so the job doesn't actually build anything.
  - It added `/etc/cron.d/search-reindex` with the schedule `* * * * * root /usr/local/bin/search-reindex`.
- The cron log in `/shop/api/system` shows `CMD (/usr/local/bin/search-reindex)` at 15:45:01, 15:46:01, 15:47:01, 15:48:01 and 15:49:01. Each run lasts about 55 seconds, so the next one starts almost as soon as the last one ends.
- The instance is a t4g.small with 2 vCPUs. Two busy loops fill both, which matches the CPU readings.

**Why it isn't the app**
- Instance CPU was about 2% until 15:44, then 50.3% at 15:45 and 89.6–91.5% from 15:46 on.
- The `node` process's own CPU (CWAgent procstat) stayed flat at about 1.3% the whole time.
- Traffic was steady at about 1,200 requests per minute, with no 5xx errors and normal latency. Memory, swap and disk didn't change.

**Impact so far:** Customers aren't affected yet. CPU credits are at about 100, so the instance isn't being throttled. But the job runs every minute with no end, so the credits will drain and the API will eventually be starved for CPU.

**Not related:** The 5xx and latency alarms between 13:41 and 14:06 UTC came from an earlier, separate change: SSM commands that dropped and then re-created the database index `orders_customer_recent_idx`. That issue has already cleared.

I didn't change anything in the account.

ROOT CAUSE: At 15:44:45 UTC the IAM user `shop-ops` used SSM Run Command to install a root cron job, `/etc/cron.d/search-reindex`, that runs every minute and starts two endless 55-second `gzip -9` loops over `/opt/shop/current/src/*.js`, which fill both vCPUs of the t4g.small shop-api instance.
EVIDENCE: (1) SSM command 2b27e4cf-c8df-4355-b718-32bbdaddea89, sent by `shop-ops` at 15:44:45 according to CloudTrail, wrote the gzip-loop script and the `* * * * *` cron entry. (2) The cron log shows `/usr/local/bin/search-reindex` starting at 15:45:01 and again every minute after, and instance CPU jumped from about 2% to about 90% in that same minute (50% at 15:45, 90.9% at 15:47). (3) The node process's CPU stayed at about 1.3% and traffic stayed flat at about 1,200 requests per minute, so the app isn't what's using the CPU.
FIX: Get approval and confirm with `shop-ops`, then delete `/etc/cron.d/search-reindex` and `/usr/local/bin/search-reindex` and kill any `search-reindex` and `gzip` processes still running (via SSM). Confirm the CPU drops back to about 2% and the alarm returns to OK. If a real search reindex is needed, rebuild it as a properly reviewed job that runs off the API host or rarely and at low priority. Also require review before changes are made with ad-hoc SSM RunShellScript on production.
