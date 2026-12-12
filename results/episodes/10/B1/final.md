The 16:58 alarm was caused by a sudden jump in traffic. Requests went from about 20 per second to about 800 per second at 16:55:37 UTC. The app server ran out of database connections for about 10 seconds and sent back about 660 errors. It recovered by itself, and the alarm went back to OK at 16:59:22. Traffic is still at about 49,000 requests a minute with almost no errors.

**What happened**
- **No change on our side.** The last change of any kind was the app restart at 16:44:59. Nothing changed in CloudTrail or in the run-command history between then and the spike, and nothing in the account generates traffic (no Lambda, schedulers or other servers). The traffic came from outside. I can't tell who sent it because the load balancer's access logs are turned off.
- **Where the errors came from.** All 659 server errors at 16:55 were the app giving up after waiting 5 seconds for a free database connection ("timeout exceeded when trying to connect"). They all fell between 16:55:44 and 16:55:48, and every endpoint was hit.
- **Why the connections ran out.** Open database connections jumped from 3 to a flat 11, so the app seems to allow about 10. While the spike ramped up, those connections were held by slow queries:
  - The top-products report query (`daily_top`) took 1–5 seconds per run. Requests asked for different days, so the report cache couldn't help and several ran at once.
  - Order inserts (`place_order`) were also taking 1.4–2.5 seconds.

  Everything else queued behind them for more than 5 seconds. Once the connections were open and the report cache was filled, the same setup handled about 800 requests per second.
- **Not the cause.** The database server was at about 35% CPU and the app server at about 18%, so neither was overloaded. The earlier alarms today were separate problems, each already fixed:
  - 16:00: the database firewall rule was removed, then put back.
  - 16:19: the database's DNS name stopped resolving.
  - 16:37: the database password was changed while the app still had the old one; the 16:45 restart fixed it.

**Watch-outs**
- Response times are still uneven, with brief 2–3 second stalls about every 10 seconds and a few load-balancer 502 errors (6 at 16:59). Another uncached burst of report requests could set the alarm off again.
- I changed nothing in the account. Two working files are in the current folder: `app.txt` (a copy of the app logs) and `an.py` (my analysis script).

ROOT CAUSE: An outside traffic spike at 16:55:37 UTC (about 20 to 800 requests per second, with no deploy or config change) used up shop-api's roughly 10 database connections on slow uncached `daily_top` report queries and slow order inserts, so for about 10 seconds requests waited more than 5 seconds for a connection and got HTTP 500.
EVIDENCE: (1) Load balancer requests went from 1,200 a minute to 11,910 at 16:55 and then about 49,000 a minute, and CloudTrail and the run-command history show no change after the 16:44:59 restart. (2) All 659 server errors at 16:55 are "timeout exceeded when trying to connect" at about 5,000 ms, between 16:55:44 and 16:55:48. (3) Open database connections went from 3 to a flat 11 while the database log shows `daily_top` queries taking 1–5 s with a different day each, and order inserts taking 1.4–2.5 s.
FIX: Make the top-products report cheap or precomputed (add an index or summary table for orders by date, and have one request refill the cache while the others wait); increase the database connection limit and the size of the database (currently db.t4g.micro) and app server; add more than one app server with autoscaling; and turn on load balancer access logs (and rate limiting if the traffic isn't real customers) so the source of the next spike can be identified.
