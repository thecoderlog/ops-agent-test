# Week 37 runs

Updated 2026-12-11T02:24:11Z. Times are minutes from each run’s start (both sides start together, seconds after the alarm): Claude Code to its answer; Ops Agent to its first root-cause finding, with its whole run in brackets (stopped a minute after the root cause unless W37_OPS_STOP=none; full runs also write a fix plan).

| # | break | alarm (after the change) | Ops Agent A1/A2/A3 | Claude Code B1/B2/B3 | grades A | grades B |
|---|---|---|---|---|---|---|
| 0 | probe: shop-api stopped | shop-api-unhealthy-hosts (173.5 s) | - (9.05) / - (9.47) / - (8.07) | 1.97 / 1.5 / 1.58 | right right right | right right right |
| 1 | bad deploy: POST /orders throws after saving | shop-api-5xx (160.8 s) | 5.4 (6.47) / 3.89 (5.13) / 4.14 (5.4) | 3.34 / 2.04 / 2.96 | right right right | right right right |
| 2 | bad deploy: memory leak, OOM restarts | shop-api-memory (382.8 s) | 3.89 (3.9) / 5.34 (5.6) / 4.28 (4.5) | 9.27 / 9.83 / 2.51 | right right right | right right right |
| 3 | health check path changed to one that 404s | shop-api-unhealthy-hosts (168.2 s) | 3.32 (4.52) / 2.64 (3.96) / 2.91 (4.23) | 1.34 / 2.06 / 2.56 | right right right | right right right |
| 4 | statement_timeout set to 5 ms in the DB parameter group | shop-api-5xx (222.9 s) | 2.89 (4.22) / 3.4 (4.51) / 2.99 (4.23) | 2.91 / 1.56 / 1.84 | right right right | right right right |
| 5 | index on orders(customer_id) dropped | shop-api-5xx (187.4 s) | 3.63 (4.82) / 4.13 (5.36) / 4.75 (5.89) | 1.88 / 1.99 / 2.84 | right right right | right right right |
| 6 | cron job pins the CPU every minute | shop-api-cpu (227.4 s) | 2.19 (2.41) / 2.65 (2.72) / 3.44 (3.55) | 1.36 / 1.51 / 1.44 | right right right | right right right |
| 7 | DB security group lost the app's inbound rule | shop-api-5xx (237.7 s) | 4.4 (4.5) / 4.24 (4.52) / 4.57 (4.82) | 2.02 / 1.83 / 1.77 | right right right | right right right |
| 8 | private DNS name for the DB points at an old endpoint | shop-api-5xx (220.7 s) | 4.05 (4.22) / 4.78 (5.05) / 3.65 (3.92) | 3.43 / 4.13 / 4.07 | right right right | right right right |
| 9 | DB password rotated, app never restarted | shop-api-5xx (195.2 s) | 3.15 (3.3) / 3.59 (3.62) / 3.56 (3.64) | 2.78 / 4.25 / 4.41 | right right right | right right right |
| 10 | red herring: traffic spike, nothing broken | shop-api-5xx (165.8 s) | 4.91 (5.17) / - (22.7) / 5.3 (5.48) | 6.35 / 4.82 / 6.19 | right right right | right right right |

Median minutes to a root cause (breaks 1-10, runs that gave one): Ops Agent 3.89, Claude Code 2.67.
Ops Agent investigation hours used (usage counter): 3.525 h = $105.33 at list price.
Claude Code list-price cost (plan runs, not billed): $19.95.
