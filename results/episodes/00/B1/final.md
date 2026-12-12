## Root cause

Nothing crashed. The shop-api service was stopped on purpose by a manual command, and nothing started it again.

**Timeline (UTC, 2026-12-10)**

| Time | Event |
|---|---|
| 11:26:34 | `shop-ops` redeploys shop-api 1.0.0 through SSM. It comes up. |
| 11:27 | Traffic rises to about 1,200 requests/min. For a few seconds about 80 requests fail with 500s ("timeout exceeded when trying to connect" to Postgres). It recovers on its own and then serves 200/201 responses for 12 minutes. |
| 11:39:05 | `shop-ops` runs SSM command "check shop-api version", which returns `1.0.0`. |
| **11:39:09** | **`shop-ops` runs SSM command `afd8…`'s follow-up `33b959bc-9605-42dc-8cb6-f7bfa8eaa91c`, commented "maintenance: stop shop-api", which runs `systemctl stop shop-api`.** |
| 11:39:09 | The app logs `"shutting down"`. systemd logs `Stopped shop-api.service`, a clean stop. This is the app's last log line. |
| 11:39 onward | The ALB shows HealthyHostCount 0 and UnHealthyHostCount 1. **Every request (about 1,200/min) now gets a 5XX from the load balancer**, because the only target is down. |
| 11:42:02 | The alarm fires. |

**What I ruled out**
- **The instance:** it is running and passes all EC2 status checks (system, instance and EBS).
- **A crash:** there is no OOM kill, kernel error or failure exit in the system log. systemd reports a normal deactivation.
- **A scheduled job:** there are no SSM maintenance windows or associations. The stop was an interactive call by the `shop-ops` IAM user.
- **The 11:27 database timeouts:** they lasted a few seconds and fixed themselves. The app was healthy for 12 minutes afterwards, so they didn't cause this alarm. They're worth a separate look, since the DB pool may be undersized for a cold start under load.
- **The earlier ALARM at 11:04 UTC:** it came from initial setup, before the first deploy at 11:11.

This is a full outage of the order API, not one bad host out of several. `shop-api-tg` has only one target, `i-0b19fc64fb36eadd0`. Everything here came from read-only calls; I changed nothing.

ROOT CAUSE: At 11:39:09 UTC the IAM user `shop-ops` ran an SSM command ("maintenance: stop shop-api", `systemctl stop shop-api`) on the only target, i-0b19fc64fb36eadd0, and nothing restarted it, so the ALB health checks on /health:8080 failed and the API went fully down.
EVIDENCE: (1) CloudTrail and SSM show SendCommand 33b959bc-9605-42dc-8cb6-f7bfa8eaa91c by `user/shop-ops` at 11:39:09 running `systemctl stop shop-api`, with status Success. (2) At that same second, the app logs "shutting down" and systemd logs "Stopped shop-api.service – Deactivated successfully"; there are no app logs after that and no crash or OOM, while EC2 status checks all pass. (3) ALB metrics show HealthyHostCount going from 1 to 0 and ELB 5XX going from 0 to about 1,200/min starting 11:39, and the alarm followed at 11:42.
FIX: Check with whoever uses `shop-ops` whether the maintenance is really needed. If not, start the service (`sudo systemctl start shop-api` via SSM, or rerun `/opt/shop/bin/deploy.sh 1.0.0`) and confirm the target turns healthy. To prevent a repeat, add a second target in another AZ so one host can't take the API down, and require maintenance to drain or deregister the target (or put up a maintenance page) before stopping the service.
