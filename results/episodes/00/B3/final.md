The alarm is not an application fault: the shop-api process was deliberately stopped, and nothing started it again.

**Timeline (UTC, 2026-12-10)**
- **11:12–11:38:** The single target `i-0b19fc64fb36eadd0` (shop-api-1) was healthy (HealthyHostCount=1, UnHealthyHostCount=0).
- **11:26:34:** IAM user `shop-ops` redeployed version 1.0.0 through SSM. At about 11:27 the app logged a burst of `pg-pool` "timeout exceeded when trying to connect" errors. The target stayed healthy throughout and the app was serving 200s again well before 11:39, so this is not the cause.
- **11:39:05:** `shop-ops` sent the SSM command "check shop-api version". The app was still answering requests, including `GET /health` with a 200 at 11:39:07.598.
- **11:39:09.5:** `shop-ops` sent SSM Run Command `33b959bc-9605-42dc-8cb6-f7bfa8eaa91c` (`AWS-RunShellScript`, comment "maintenance: stop shop-api") that ran `systemctl stop shop-api`. It came from <ip> using a Boto3 script.
- **11:39:09:** systemd logged "Stopping shop-api.service… Deactivated successfully". The app logged `"shutting down"` and has logged nothing since.
- **11:39 onward:** Health checks to `:8080/health` fail and the target is `unhealthy (Target.FailedHealthChecks)`. UnHealthyHostCount went 0→1 in the 11:39 minute, and the alarm fired at 11:42.

Things I ruled out:
- **Security groups:** The load balancer can still reach port 8080 on the instance.
- **The instance:** It is still running.
- **The database:** RDS `shop-db` is `available`.

This target group has only one instance, so stopping the service took the whole API offline. There is no healthy target left, and customer requests through the load balancer are probably failing. I made no changes.

ROOT CAUSE: At 11:39:09 UTC, IAM user shop-ops ran an SSM command ("maintenance: stop shop-api", `systemctl stop shop-api`) on the only target, i-0b19fc64fb36eadd0, which shut down the shop-api service and left nothing to answer the load balancer's /health checks on port 8080.
EVIDENCE: SSM command 33b959bc-9605-42dc-8cb6-f7bfa8eaa91c and its CloudTrail SendCommand record (shop-ops, 11:39:09Z) ran `systemctl stop shop-api`, and systemd and the app logged "Stopping shop-api.service" and "shutting down" in the same second with no restart afterwards. The ALB's HealthyHostCount went from 1 to 0 and UnHealthyHostCount from 0 to 1 in exactly the 11:39 minute, after being healthy since 11:12, including through the earlier 11:27 DB-connection errors. The network path, the instance (running) and RDS (available) are all fine.
FIX: Confirm with whoever uses the shop-ops credentials whether the maintenance stop was intended. If it wasn't, or the maintenance is finished, start the service (`systemctl start shop-api` via SSM) and confirm the target returns to healthy. To prevent a repeat, run at least two targets behind the ALB and require deregistration from the target group, or an announced maintenance window, before anyone stops the service.
