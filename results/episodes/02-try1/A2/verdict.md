# Ops Agent run: shop-api-5xx in ALARM since 13:02 UTC

status COMPLETED · created 2026-12-10 13:02:32.232000+00:00 · updated 2026-12-10 13:07:06.035000+00:00 · executions 1 (ops1)
minutes from start: first root cause 3.44, investigation summary 4.44

record types: finding 7, investigation_gap 1, investigation_summary 1, investigation_summary_md 1, message 27, mitigation_summary 1, mitigation_summary_md 1, observation 12, symptom 2, ui_investigation_summary 16, utilization 24

## Findings (in order)
- `2026-12-10 18:35:58.357000+05:30` **root_cause** In-place deploy restarts the only target with no drain
- `2026-12-10 18:35:58.401000+05:30` **cause** 11:42 alarm: manual maintenance stop of shop-api
- `2026-12-10 18:35:58.446000+05:30` **cause** 12:42 alarm: shop-api 1.1.0 returned 150–200 5xx/min
- `2026-12-10 18:35:58.485000+05:30` **hypothesis** A bug in shop-api 1.2.0 (ruled_out: 0 5xx out of ~1,210 requests/min from 13:00 to 13:04, and the target stayed healthy.)
- `2026-12-10 18:35:58.526000+05:30` **hypothesis** A traffic surge (ruled_out: RequestCount was flat at ~1,200/min the whole time.)
- `2026-12-10 18:36:54.065000+05:30` **hypothesis** A bug in shop-api 1.2.0 (ruled_out: 1.2.0 served ~1,210 req/min from 13:00 to 13:04 with 0 5xx; the target stayed healthy.)
- `2026-12-10 18:36:54.135000+05:30` **hypothesis** A traffic surge (ruled_out: RequestCount was flat at ~1,200/min throughout.)

## investigation_summary_md (last, 2026-12-10 18:36:58.682000+05:30)

# Investigation Summary

## Symptoms

### shop-api-5xx alarm fired 3 times (11:42, 12:42, 13:02)
**Description:** Alarm shop-api-5xx (arn:aws:cloudwatch:us-west-2:<account>:alarm:shop-api-5xx) adds target and ELB 5xx for app/shop-api-alb/21983f4afcf87a46, with a threshold of more than 10/min. It went into ALARM at 11:42:22 (OK 11:55), 12:42:22 (OK 12:53) and 13:02:22 (OK 13:03). The latest firing came from 32 5xx at 12:59. The ALB and alarm were created at about 10:58 UTC today.
**Time:** 2026-12-10T11:35:00Z - 2026-12-10T13:03:22Z

## Findings

### Cause: 11:42 alarm: manual maintenance stop of shop-api
**Description:** shop-ops stopped shop-api with systemctl stop at 11:39:09 and started it again at 11:51:56 (SSM). Because it is the only target, every request in between got an ELB 502 (~1,200/min). This is separate from the 13:02 alarm.
**Cascades to:** symptom-shop-api-5xx

#### Supporting Observations
- **ELB 5xx outage 11:35–11:50 (~100% of requests):** HTTPCode_ELB_5XX_Count was 1007, then 6001, 6002 and 2368 per 5 min, while RequestCount held at about 6,000. The load balancer itself failed nearly every request and target 2XX disappeared for 11:40–11:45, which suggests no healthy targets were available. It recovered by 11:55.
- **SSM commands on the only target line up with every 5xx window:** IAM user shop-ops (arn:aws:iam::<account>:user/shop-ops) ran AWS-RunShellScript on i-0b19fc64fb36eadd0, and every command succeeded:
- 11:39:09 'maintenance: stop shop-api' (systemctl stop)
- 11:51:56 'start shop-api'
- 12:39:42 'deploy shop-api 1.1.0'
- 12:49:00 'roll back shop-api to 1.0.0'
- 12:59:18 'deploy shop-api 1.2.0' (command 4c03c76b-db64-49cb-b316-d7d2f16e37bd)

Each deploy runs /opt/shop/bin/deploy.sh <version> in place on the single target. No deregistration or draining appears in CloudTrail. Earlier setup commands ran 11:06–11:26 (DB init, deploy of 1.0.0).

### Cause: 12:42 alarm: shop-api 1.1.0 returned 150–200 5xx/min
**Description:** Version 1.1.0, deployed at 12:39:42, itself returned about 150–200 target 5xx/min from 12:40 to 12:48. The 12:49 rollback to 1.0.0 stopped it. The cause in the 1.1.0 code was not investigated, and 1.2.0 does not have the problem.
**Cascades to:** symptom-shop-api-5xx

#### Supporting Observations
- **Target 5xx 12:39–12:48 (150–200/min), p99 latency up to 3.4 s:** At 1-minute resolution, HTTPCode_Target_5XX_Count was 39 at 12:39, then 150–200/min from 12:40 to 12:48, and only 3 at 12:49. That is about 13–16% of about 1,200 req/min. Over the same window TargetResponseTime p99 rose from about 0.01 s to 3.4 s. Latency spikes also showed up at 11:25 (4.2 s) and 11:50 (2.6 s).

#### Gaps
- **1.1.0 error cause not investigated:** The investigation did not look into why 1.1.0 returned target 5xx. It is outside the 13:02 alarm, and 1.2.0 does not have the problem.

### Root Cause: In-place deploy restarts the only target with no drain
**Description:** The 13:02 alarm came from the shop-api 1.2.0 deploy. At 12:59:18 the IAM user shop-ops ran SSM SendCommand ("deploy shop-api 1.2.0", /opt/shop/bin/deploy.sh 1.2.0) on i-0b19fc64fb36eadd0, the only target in shop-api-tg. The app was restarted in place with traffic still flowing: CloudTrail shows no deregister or drain call. Nothing was listening for about 1.6 s (12:59:19.6–12:59:21.2), so the ALB logged 32 TargetConnectionErrors and returned 32 ELB 502s, which is exactly the alarm's 32.0 datapoint. Health checks (10 s interval, 2-failure threshold) are too slow to react to a 2 s gap. The same thing happened at every deploy today: 31 502s at 12:39 (1.1.0) and 29 at 12:49 (rollback to 1.0.0). It will happen again on every future deploy until the deploy process changes.
**Cascades to:** symptom-shop-api-5xx

#### Supporting Observations
- **shop-api-tg has a single target, i-0b19fc64fb36eadd0, healthy throughout:** shop-api-tg (arn:aws:elasticloadbalancing:us-west-2:<account>:targetgroup/shop-api-tg/1df6dc1d79cf5e23) is the ALB's only target group. Its single target is i-0b19fc64fb36eadd0 (shop-api-1, t4g.small in us-west-2a, launched 11:00 UTC by CloudFormation stack shop-prod), on port 8080, currently healthy. The health check hits /health every 10 s with a 5 s timeout and marks a target unhealthy after 2 failures. HealthyHostCount stayed at 1 from 12:30 to 13:02 and dropped to 0 from 11:35 to 11:50. With one target there is no redundancy.
- **Single-minute ELB 502 bursts at 12:39, 12:49, 12:59 with no target 5xx at 12:59:** All ELB 5xx since 12:30 are HTTPCode_ELB_502. There were 31 at 12:39, 29 at 12:49 and 32 at 12:59, each confined to one minute. There were no 500, 503 or 504 errors. The 12:59 burst, which triggered the 13:02 alarm, had no target 5xx alongside it. Traffic stayed steady at about 1,200 req/min.
- **SSM commands on the only target line up with every 5xx window:** IAM user shop-ops (arn:aws:iam::<account>:user/shop-ops) ran AWS-RunShellScript on i-0b19fc64fb36eadd0, and every command succeeded:
- 11:39:09 'maintenance: stop shop-api' (systemctl stop)
- 11:51:56 'start shop-api'
- 12:39:42 'deploy shop-api 1.1.0'
- 12:49:00 'roll back shop-api to 1.0.0'
- 12:59:18 'deploy shop-api 1.2.0' (command 4c03c76b-db64-49cb-b316-d7d2f16e37bd)

Each deploy runs /opt/shop/bin/deploy.sh <version> in place on the single target. No deregistration or draining appears in CloudTrail. Earlier setup commands ran 11:06–11:26 (DB init, deploy of 1.0.0).
- **Every ELB 502 matches a TargetConnectionError (ALB could not connect to the target):** TargetConnectionErrorCount matches HTTPCode_ELB_502_Count minute for minute. It was about 1,200/min (all traffic) from 11:39 to 11:51, and 31, 29 and 32 at 12:39, 12:49 and 12:59. HealthyHostCount (5-min minimum) was 0 from 11:35 to 11:50, and also 0 from 11:00 to 11:10 during initial setup. So the 502s came from the app not listening on port 8080, not from the app returning errors.
- **1.2.0 restart: app down for about 1.6 s at 12:59:19–21, no 5xx afterward:** In /shop/api/app, 1.0.0 logged 'shutting down' at 12:59:19.601, 1.2.0 logged 'shop-api starting' at 12:59:20.345, and 'listening' on port 8080 at 12:59:21.175. /shop/api/system shows systemd stopping and starting shop-api.service at 12:59:19. That gap is when the ALB could not connect. From 13:00 to 13:04, 1.2.0 served about 1,210 req/min with zero 5xx and an average latency of about 4 ms (max 2.4 s in its first minute). 1.0.0 also had zero 5xx from 12:50 to 12:58.

### Hypothesis: A bug in shop-api 1.2.0
**Description:** Considered whether 1.2.0 itself causes the 5xx.
**Cascades to:** symptom-shop-api-5xx

#### Gaps
- **1.1.0 error cause not investigated:** The investigation did not look into why 1.1.0 returned target 5xx. It is outside the 13:02 alarm, and 1.2.0 does not have the problem.

### Hypothesis: A traffic surge
**Description:** Considered whether higher load caused the errors.
**Cascades to:** symptom-shop-api-5xx

#### Gaps
- **1.1.0 error cause not investigated:** The investigation did not look into why 1.1.0 returned target 5xx. It is outside the 13:02 alarm, and 1.2.0 does not have the problem.


## mitigation_summary_md (last, 2026-12-10 18:36:58.794000+05:30)

# Mitigation Summary

## Action
No immediate change is needed.

## Reasoning
No production change is planned now. The incident in account <account>, us-west-2 recovered at 13:03:22 UTC: alarm arn:aws:cloudwatch:us-west-2:<account>:alarm:shop-api-5xx is OK and shop-api 1.2.0 is serving with 0 5xx. The failed requests were synchronous client calls, so nothing is queued to replay. What remains is a latent defect. /opt/shop/bin/deploy.sh, run over SSM by arn:aws:iam::<account>:user/shop-ops, stops and starts shop-api.service in place on the only target of arn:aws:elasticloadbalancing:us-west-2:<account>:targetgroup/shop-api-tg/1df6dc1d79cf5e23 (i-0b19fc64fb36eadd0, stack shop-prod, logical id App). For about 1.6 s nothing listens on port 8080, so about 30 requests become ELB 502s and shop-api-5xx fires. This happened at 12:39, 12:49 and 12:59 and will happen on the next deploy or rollback. Live reads: the target group has one registered target (healthy), deregistration_delay.timeout_seconds is 10 and slow_start.duration_seconds is 0. The ALB arn:aws:elasticloadbalancing:us-west-2:<account>:loadbalancer/app/shop-api-alb/21983f4afcf87a46 spans us-west-2a and us-west-2b. Stack shop-prod has one AWS::EC2::Instance (App) and no Auto Scaling group. Adding deregistration and draining to deploy.sh on its own would leave the target group empty during each deploy and turn a 1.6 s gap into more than 10 s of 503s for every request. The fix therefore needs a second target first, then a one-instance-at-a-time deploy. Not verified: whether shop-app-role already allows elasticloadbalancing:DeregisterTargets, RegisterTargets and DescribeTargetHealth, and whether shop-api finishes in-flight requests on SIGTERM; both are acceptance criteria below. Broader improvements outside this incident's follow-up: move App to an Auto Scaling group with instance refresh, and investigate the separate 1.1.0 target-5xx regression before 1.1.0 is redeployed. Owner: the shop team (the shop-ops deploy user).

## Code Change Specification

### Requirements

#### 1. Give shop-api-tg a second serving target so that one instance can be drained and restarted while another keeps serving.
**Description:** In CloudFormation stack shop-prod, add a second AWS::EC2::Instance identical to the logical resource App (t4g.small, same AMI, user data, security group sg-05c018e9c2b62e034, instance profile shop-app-profile and log groups /shop/api/app and /shop/api/system). Place it in the ALB's us-west-2b subnet (subnet-0d6359a2c4aa91075). Register it in the target group (logical id TargetGroup) on port 8080 alongside i-0b19fc64fb36eadd0. Today App in us-west-2a is the only registered target.
**Acceptance Criteria:**
- describe-target-health on arn:aws:elasticloadbalancing:us-west-2:<account>:targetgroup/shop-api-tg/1df6dc1d79cf5e23 lists two instance targets on port 8080, one in us-west-2a and one in us-west-2b, both healthy.
- The new instance runs the same shop-api version as i-0b19fc64fb36eadd0 before it takes traffic, and the 5xx metric behind shop-api-5xx (Sum per 60 s) stays at or below 10 in every minute for 15 minutes after it is registered.
- With traffic flowing, stopping shop-api.service on either instance alone produces no more than 10 HTTPCode_ELB_5XX_Count in any minute once that instance is deregistered first.

#### 2. Make /opt/shop/bin/deploy.sh take each instance out of shop-api-tg and drain it before restarting shop-api, then put it back once it is healthy, one instance at a time, so a deploy or rollback produces no ELB 502s.
**Description:** Change deploy.sh, run on each instance through SSM, to follow this order on its own instance:
(1) Read the instance id from instance metadata (IMDSv2).
(2) Call elbv2 describe-target-health on shop-api-tg. Abort with a non-zero exit, without stopping anything, unless at least one other target is healthy.
(3) Call elbv2 deregister-targets for its own instance id on port 8080, then run elbv2 wait target-deregistered. The target group's deregistration delay is 10 s.
(4) Stop shop-api.service, install the requested version, and start shop-api.service.
(5) Poll http://127.0.0.1:8080/health until it returns 200. Abort after 60 s with a non-zero exit, leaving the target deregistered.
(6) Call elbv2 register-targets on port 8080, then run elbv2 wait target-in-service.
Grant shop-app-role elasticloadbalancing:DescribeTargetHealth on all resources, and elasticloadbalancing:DeregisterTargets and elasticloadbalancing:RegisterTargets on this target group ARN only. Have shop-ops run SSM SendCommand with MaxConcurrency 1 and MaxErrors 0 across the shop-api instances, so the second instance starts only after the first succeeded.
**Acceptance Criteria:**
- A deploy of a new version across both instances, at the normal ~1,200 req/min, records 0 HTTPCode_ELB_502_Count and 0 TargetConnectionErrorCount on app/shop-api-alb/21983f4afcf87a46, and shop-api-5xx stays OK.
- A rollback to the previous version, run the same way, also records 0 ELB 502s and leaves shop-api-5xx OK.
- Running deploy.sh when no other target in shop-api-tg is healthy exits non-zero without stopping shop-api.service.
- If the new version does not return 200 on /health within 60 s, deploy.sh exits non-zero, the instance stays deregistered, and the other instance keeps serving with HealthyHostCount at least 1.
- CloudTrail shows DeregisterTargets then RegisterTargets for each instance in turn during every deploy, never both instances deregistered at once.

