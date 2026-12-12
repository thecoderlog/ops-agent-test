The CPU spike wasn't caused by the shop API or by customer traffic. A cron job that someone installed by hand a few seconds before the spike is burning the CPU, and it's still running every minute.

**What happened**
- At **15:44:45 UTC** the IAM user `shop-ops` (source IP <ip>) sent an SSM Run Command (`2b27e4cf-c8df-4355-b718-32bbdaddea89`, comment "schedule search-reindex job (every minute)") to i-0b19fc64fb36eadd0. It created two files:
  - `/usr/local/bin/search-reindex`, which starts **two** loops of `gzip -9 -c /opt/shop/current/src/*.js > /dev/null`. Each loop runs non-stop for 55 seconds and throws away its output, so it does no useful work.
  - `/etc/cron.d/search-reindex`, which runs that script as root `* * * * *` (every minute).
- The cron log shows the job running for the first time at **15:45:01**. Since then it has started every minute and lasted about 55s each time. The process IDs jump by about 60,000 between runs because each `gzip` call is a new process.
- CPU went from a steady ~2% to **50.3% at 15:45**, then 89.6%, 90.9% and 91.5%. Two loops spinning almost all the time keep both vCPUs of the t4g.small busy.

**What I ruled out**
- **Traffic:** ALB requests stayed at a flat 1,200/min, network in and out didn't change, and app log volume stayed at about 1,210 lines/min.
- **The app:** it's still version 1.0.0, response time is unchanged at ~2–3 ms, and there were no target 5XX errors.
- **Earlier changes:** today's deploys, rollbacks and database index work all happened before 15:00, and CPU stayed at ~2% after each of them.

The API is still responding normally for now. But the job will keep the CPU pegged until it's removed. On a burstable t4g instance that will either use up CPU credits or cost extra credit charges, and it leaves no headroom for real traffic. I made no changes; the only files I wrote are two log extracts in the working folder.

ROOT CAUSE: At 15:44:45 UTC the IAM user `shop-ops` used an SSM Run Command to install a root cron job, `/etc/cron.d/search-reindex`, which runs every minute and spins two `gzip -9` loops for 55 of every 60 seconds, taking up both vCPUs on shop-api-1.
EVIDENCE: (1) SSM command `2b27e4cf-c8df-4355-b718-32bbdaddea89` ("schedule search-reindex job (every minute)", sent by `shop-ops` per CloudTrail) wrote the busy-loop script and the `* * * * *` cron entry at 15:44:45; (2) the cron log shows `search-reindex` running for the first time at 15:45:01 and then every minute for ~55s, exactly when CPU jumped from ~2% to 50% at 15:45 and ~90% after; (3) ALB requests (flat 1,200/min), latency, network and app logs (still v1.0.0) didn't change, so the load isn't from the API.
FIX: Remove `/etc/cron.d/search-reindex` and `/usr/local/bin/search-reindex`, kill any running `search-reindex`/`gzip` processes, and confirm CPU drops back to ~2%. Then check with `shop-ops` what the job was supposed to do; if a real search reindex is needed, it should run rarely, at low priority (`nice`/`ionice`), with a lock so runs can't overlap, preferably off the API host. All instance changes should go through reviewed deploys, not ad-hoc Run Commands.
