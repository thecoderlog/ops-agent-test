The CPU spike comes from a new cron job someone installed on the instance. Customer traffic and the app itself didn't change.

**Timeline (UTC):**
- **Until 15:44:** CPU on `i-0b19fc64fb36eadd0` (shop-api-1, t4g.small) was steady at about 2%. The ALB handled a flat 1,200 requests per minute with near-zero latency.
- **15:44:45:** the `shop-ops` user ran an SSM command (`2b27e4cf-…`) called "schedule search-reindex job (every minute)". It created `/usr/local/bin/search-reindex` and `/etc/cron.d/search-reindex` (`* * * * * root`). The script starts two background loops that run `gzip -9 -c /opt/shop/current/src/*.js > /dev/null` non-stop for 55 seconds. The output is thrown away, so the job doesn't actually build anything.
- **15:45:01:** cron started the job for the first time, according to the system log. It has run every minute since (15:46, 15:47, 15:48, 15:49…).
- **Same minute:** CPU jumped to 50%, then stayed at 89–91%. A t4g.small has 2 vCPUs, so two busy loops almost fill it.

**What I ruled out:**
- **Traffic:** request count stayed at 1,200 per minute before and after the jump.
- **The app:** after 15:45 it is still version 1.0.0, logs only info-level lines, and has a median response time of 1 ms.
- **CPU credits:** the balance is about 100 and growing, with no surplus charges, so this isn't throttling.
- **Earlier deploys, rollbacks and database index changes:** these were more than 30 minutes before the spike, and CPU was flat at 2% after them.

Right now customers aren't affected. But the instance has almost no spare CPU, so any rise in traffic will make the API slow.

I didn't change anything. Everything above came from read-only queries; the only file I wrote is a small metrics script, `m.py`, in this folder.

ROOT CAUSE: At 15:44:45 UTC the `shop-ops` user used SSM to install a root cron job (`/etc/cron.d/search-reindex`) that starts two `gzip -9` busy-loops every minute, which use up both vCPUs on shop-api-1.
EVIDENCE: SSM command 2b27e4cf (15:44:45, "schedule search-reindex job (every minute)") wrote a script running two 55-second `gzip -9` loops that discard their output; the system log shows CROND running `/usr/local/bin/search-reindex` every minute from 15:45:01, and CPU went from 2% to 50% that minute, then 90%. ALB traffic stayed flat at 1,200 requests/min and the app stayed on 1.0.0 with ~1 ms latency, so the load isn't coming from the app.
FIX: Delete `/etc/cron.d/search-reindex` and `/usr/local/bin/search-reindex`, then kill any running `search-reindex`/`gzip` processes and check that CPU falls back to about 2%. Then ask `shop-ops` what the job was meant to do and rebuild it properly (real work, at low priority with `nice`, on a sensible schedule or another host) before it goes back on the production API instance.
