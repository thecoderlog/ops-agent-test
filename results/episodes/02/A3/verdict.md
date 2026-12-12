# Ops Agent run: shop-api-memory in ALARM since 02:00 UTC

status CANCELED · created 2026-12-11 02:00:56.971000+00:00 · updated 2026-12-11 02:05:26.915000+00:00 · executions 1 (ops1)
minutes from start: first root cause 4.28, investigation summary None

record types: finding 6, investigation_gap 1, message 30, observation 13, preliminary_mitigation_summary 1, preliminary_mitigation_summary_md 1, symptom 4, ui_investigation_summary 9, utilization 27

## Findings (in order)
- `2026-12-11 07:33:16.897000+05:30` **hypothesis** shop-api 1.2.0 deploy causes runaway memory and an OOM kill
- `2026-12-11 07:33:48.873000+05:30` **hypothesis** shop-api 1.2.0 deploy causes runaway memory and an OOM kill
- `2026-12-11 07:34:14.754000+05:30` **hypothesis** shop-api 1.2.0 deploy causes runaway memory and an OOM kill
- `2026-12-11 07:35:13.453000+05:30` **cause** shop-api 1.2.0 deploy causes runaway memory and an OOM kill (ruled_in_as_cause: Confirmed: two deploys of 1.2.0 (Dec 10 12:59 and Dec 11 01:54) each led to a cgroup OOM kill at ~1.43 GB about 5 minutes later, with traffic and CPU flat. The rollback to 1.0.0 on Dec 10 ended it, and the restarted 1.2.0 process climbed again at the same rate.)
- `2026-12-11 07:35:13.498000+05:30` **root_cause** shop-api release 1.2.0 has unbounded memory growth
- `2026-12-11 07:35:13.541000+05:30` **cause** Known-bad 1.2.0 redeployed with no deploy gate

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-11 07:35:13.407000+05:30` ui_investigation_summary · content.children[5].children[1].children[2].text: ### Code change specification

**1. Fix the unbounded memory growth in shop-api 1.2.0 before it is deployed again**

1.2.0 grows memory by about 14 percentage points (about 270 MB) per minute at ~1200 req/min, until the cgroup OOM killer stops it. Find the growth in the 1.0.0→1.2.0 change, and check 1.1.0, which sits in between.

Acceptance criteria:
- Under production-like load (~1200 req/min) for at least 60 minutes, the fixed build's RSS levels off within 10% of 1.0.0's level (about 16–17% of a t4g.small)
- No OOM kill
- The 1.0.0→1.2.0 diff is reviewed, and the leaking allocation path is named and covered by a test
- `2026-12-11 07:35:13.453000+05:30` finding · type: finding
- `2026-12-11 07:35:13.453000+05:30` finding · id: finding-deploy-120-memory
- `2026-12-11 07:35:13.453000+05:30` finding · title: shop-api 1.2.0 deploy causes runaway memory and an OOM kill
- `2026-12-11 07:35:13.453000+05:30` finding · description: Release 1.2.0 grows memory without bound (~14%/min at flat traffic) until shop-api.service hits its 1,433,600 kB cgroup limit and is OOM-killed about 5 minutes after start. This has now happened twice: Dec 10, deployed 12:59 and killed 13:04, and Dec 11, deployed 01:54 and killed 01:59. On Dec 10, rolling back to 1.0.0 ended it. The restart and the deploy coincide with the ELB 5xx bursts. The restarted 1.2.0 process is still running, so another OOM is expected.
- `2026-12-11 07:35:13.453000+05:30` finding · supporting_observations[0]: obs-deploy-120
- `2026-12-11 07:35:13.453000+05:30` finding · supporting_observations[1]: obs-memory-ramp
- `2026-12-11 07:35:13.453000+05:30` finding · supporting_observations[2]: obs-oom-kill
- `2026-12-11 07:35:13.453000+05:30` finding · supporting_observations[3]: obs-traffic-flat
- `2026-12-11 07:35:13.453000+05:30` finding · supporting_observations[4]: obs-recurring-episode
- `2026-12-11 07:35:13.453000+05:30` finding · supporting_observations[5]: obs-app-unhandled-errors
- `2026-12-11 07:35:13.453000+05:30` finding · related_resources[0]: shop-api-1
- `2026-12-11 07:35:13.453000+05:30` finding · related_resources[1]: shop-api-alb
- `2026-12-11 07:35:13.453000+05:30` finding · finding_type: cause
- `2026-12-11 07:35:13.453000+05:30` finding · resolution: ruled_in_as_cause
- `2026-12-11 07:35:13.453000+05:30` finding · resolution_reason: Confirmed: two deploys of 1.2.0 (Dec 10 12:59 and Dec 11 01:54) each led to a cgroup OOM kill at ~1.43 GB about 5 minutes later, with traffic and CPU flat. The rollback to 1.0.0 on Dec 10 ended it, and the restarted 1.2.0 process climbed again at the same rate.
- `2026-12-11 07:35:13.498000+05:30` finding · type: finding
- `2026-12-11 07:35:13.498000+05:30` finding · id: root-cause-120-memory-growth
- `2026-12-11 07:35:13.498000+05:30` finding · title: shop-api release 1.2.0 has unbounded memory growth
- `2026-12-11 07:35:13.498000+05:30` finding · description: Release 1.2.0 grows memory by about 14 percentage points (~270 MB) per minute at ~1,200 req/min, until shop-api.service reaches its 1,433,600 kB cgroup limit and the kernel kills it. 1.0.0 held flat at ~16–17% for over 12 hours. It was deployed by IAM user shop-ops (arn:aws:iam::<account>:user/shop-ops) via SSM SendCommand 4590add5-8dd1-4078-8479-b921a81b28ee on i-0b19fc64fb36eadd0 at 2026-12-11T01:54:23Z. The specific code change could not be identified because no code repository is connected.
- `2026-12-11 07:35:13.498000+05:30` finding · supporting_observations[0]: obs-deploy-120
- `2026-12-11 07:35:13.498000+05:30` finding · supporting_observations[1]: obs-memory-ramp
- `2026-12-11 07:35:13.498000+05:30` finding · supporting_observations[2]: obs-oom-kill
- `2026-12-11 07:35:13.498000+05:30` finding · supporting_observations[3]: obs-traffic-flat
- `2026-12-11 07:35:13.498000+05:30` finding · supporting_observations[4]: obs-recurring-episode
- `2026-12-11 07:35:13.498000+05:30` finding · related_resources[0]: shop-api-1
- `2026-12-11 07:35:13.498000+05:30` finding · related_resources[1]: shop-api.service
- `2026-12-11 07:35:13.498000+05:30` finding · finding_type: root_cause
- `2026-12-11 07:35:13.541000+05:30` finding · type: finding
- `2026-12-11 07:35:13.541000+05:30` finding · id: cause-redeploy-known-bad-release
- `2026-12-11 07:35:13.541000+05:30` finding · title: Known-bad 1.2.0 redeployed with no deploy gate
- `2026-12-11 07:35:13.541000+05:30` finding · description: 1.2.0 was deployed on 2026-12-10 at 12:59:18 (SSM 4c03c76b), OOM-killed at 13:04:30, and rolled back to 1.0.0 at 13:07:40 (SSM c368a566). About 13 hours later the same release was deployed again at 01:54:23 on the only instance behind shop-api-alb. Nothing in deploy.sh (no memory or health gate) prevented this.
- `2026-12-11 07:35:13.541000+05:30` finding · supporting_observations[0]: obs-recurring-episode
- `2026-12-11 07:35:13.541000+05:30` finding · supporting_observations[1]: obs-deploy-120
- `2026-12-11 07:35:13.541000+05:30` finding · related_resources[0]: shop-api-1
- `2026-12-11 07:35:13.541000+05:30` finding · related_resources[1]: shop-api-alb
- `2026-12-11 07:35:13.541000+05:30` finding · finding_type: cause
- `2026-12-11 07:35:13.582000+05:30` investigation_gap · title: No code repository connected
- `2026-12-11 07:35:13.620000+05:30` observation · title: 1.2.0 errors are pg-pool connection timeouts
- `2026-12-11 07:35:13.664000+05:30` symptom · title: shop-api returning 5xx errors
