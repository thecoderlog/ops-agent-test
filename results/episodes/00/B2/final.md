The app didn't crash. Someone stopped it. At 11:39:09 UTC the IAM user `shop-ops` sent an SSM Run Command labelled "maintenance: stop shop-api" that ran `systemctl stop shop-api` on the only instance behind the load balancer, `i-0b19fc64fb36eadd0` (shop-api-1). Nothing has started the service since.

**Timeline (UTC):**
- **11:11:55** – shop-api 1.0.0 starts. Health checks return 200.
- **11:26:34** – `shop-ops` redeploys the same version (1.0.0 to 1.0.0) through SSM. The app restarts and starts taking customer traffic.
- **11:27:23** – For a few seconds, about 83 requests fail with a database connection-pool error ("timeout exceeded when trying to connect"). It clears up on its own, and health checks stay 200 throughout. From 11:28 to 11:38 the app serves about 1,100 requests a minute, all succeeding.
- **11:39:05** – `shop-ops` runs "check shop-api version" through SSM.
- **11:39:09** – `shop-ops` runs "maintenance: stop shop-api" through SSM. The command succeeded, and the system log shows the service stopping at that exact second. The app's own log ends with "shutting down" at 11:39:09.770.
- **11:39 onward** – The load balancer's unhealthy-host count goes from 0 to 1 and stays at 1. The alarm fired at 11:42.
- **Through 11:42:44** (the last system log line) – no restart of the service. The instance itself is still running and reachable through SSM. The target group still shows it unhealthy (`Target.FailedHealthChecks`).

**Ruled out:** the security groups are correct (port 8080 is open from the load balancer's security group), the health check settings are normal (`/health`, expects 200), and the instance is up. CloudTrail shows no other changes in the window.

**Worth following up separately:**
- **Database blip:** the connection-pool timeouts at 11:27 hit right when traffic arrived after the redeploy, and `POST /orders` was one of the routes that failed. It didn't cause this alarm, but some customers saw errors then.
- **No redundancy:** there is only one instance, so stopping it took the whole order API down. Customers have had no service since 11:39, not just a degraded one.

ROOT CAUSE: At 11:39:09 UTC the IAM user `shop-ops` sent an SSM Run Command ("maintenance: stop shop-api", `systemctl stop shop-api`) that stopped the API on the only instance behind the load balancer, and nothing restarted it, so the instance fails health checks.
EVIDENCE: SSM command 33b959bc-9605-42dc-8cb6-f7bfa8eaa91c (sent by `user/shop-ops` per CloudTrail, status Success) ran at 11:39:09.5, the same second the system log shows "Stopping shop-api.service" and the app logs "shutting down", with no restart after; UnHealthyHostCount went from 0 to 1 in the 11:39 minute and stayed there, which is the alarm's datapoint; the service had been serving about 1,100 requests a minute with only 200/201 responses until then.
FIX: Check with the `shop-ops` operator whether the stop was intended maintenance. If not, or once the work is done, start the service (`systemctl start shop-api` on i-0b19fc64fb36eadd0, or rerun `/opt/shop/bin/deploy.sh 1.0.0`) and confirm the target turns healthy. For the future, take the instance out of the load balancer before planned stops and run at least two instances so one stop can't take down the whole API.
