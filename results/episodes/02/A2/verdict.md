# Ops Agent run: shop-api-memory in ALARM since 02:00 UTC

status CANCELED · created 2026-12-11 02:00:56.503000+00:00 · updated 2026-12-11 02:06:32.285000+00:00 · executions 1 (ops1)
minutes from start: first root cause 5.34, investigation summary None

record types: finding 3, investigation_gap 3, message 41, observation 13, preliminary_mitigation_summary 1, preliminary_mitigation_summary_md 1, symptom 2, topology 1, ui_investigation_summary 14, utilization 38

## Findings (in order)
- `2026-12-11 07:33:54.890000+05:30` **cause** shop-api process grows until the cgroup OOM killer kills it, and the restart causes ALB 5xx
- `2026-12-11 07:36:17.160000+05:30` **root_cause** shop-api 1.2.0 leaks memory, and it was redeployed after failing the same way on 12-10
- `2026-12-11 07:36:17.201000+05:30` **cause** Single shop-api instance turns every crash into a brief full outage

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-11 07:36:17.077000+05:30` preliminary_mitigation_summary · execution_plan[4].instructions[0].instruction.content: If 1.0.0 fails to start or fails health checks, re-run `/opt/shop/bin/deploy.sh 1.0.0` first.
- `2026-12-11 07:36:17.077000+05:30` preliminary_mitigation_summary · execution_plan[4].instructions[0].reasoning.purpose: Retry the known-good release
- `2026-12-11 07:36:17.077000+05:30` preliminary_mitigation_summary · execution_plan[4].instructions[1].number: 5.2
- `2026-12-11 07:36:17.077000+05:30` preliminary_mitigation_summary · execution_plan[4].instructions[1].instruction.type: command
- `2026-12-11 07:36:17.077000+05:30` preliminary_mitigation_summary · execution_plan[4].instructions[1].instruction.content: /opt/shop/bin/deploy.sh 1.2.0
- `2026-12-11 07:36:17.077000+05:30` preliminary_mitigation_summary · execution_plan[4].instructions[1].reasoning.purpose: Return to the prior state only if 1.0.0 is broken worse
- `2026-12-11 07:36:17.077000+05:30` preliminary_mitigation_summary · execution_plan[4].instructions[1].reasoning.risks[0]: Brings back the OOM crash loop
- `2026-12-11 07:36:17.077000+05:30` preliminary_mitigation_summary · code_change_spec.requirements[0].objective: Fix the memory leak and pg-pool connect timeouts in shop-api 1.2.0
- `2026-12-11 07:36:17.077000+05:30` preliminary_mitigation_summary · code_change_spec.requirements[0].description: 1.2.0 grows anon-rss by ~14% of instance memory per minute until the memory-cgroup OOM killer ends the process, and it logs pg-pool "timeout exceeded when trying to connect" errors. No source repository is connected, so the exact defect has not been located.
- `2026-12-11 07:36:17.077000+05:30` preliminary_mitigation_summary · code_change_spec.requirements[0].acceptance_criteria[0]: Under ~1,200 req/min on a t4g.small, memory stays flat within a few points of 1.0.0's 16–17% for at least 60 minutes
- `2026-12-11 07:36:17.077000+05:30` preliminary_mitigation_summary · code_change_spec.requirements[0].acceptance_criteria[1]: No oom-kill for shop-api.service
- `2026-12-11 07:36:17.077000+05:30` preliminary_mitigation_summary · code_change_spec.requirements[0].acceptance_criteria[2]: No pg-pool "timeout exceeded when trying to connect" errors
- `2026-12-11 07:36:17.077000+05:30` preliminary_mitigation_summary · code_change_spec.requirements[0].acceptance_criteria[3]: ELB and target 5xx stay at or below the alarm threshold
- `2026-12-11 07:36:17.077000+05:30` preliminary_mitigation_summary_md · : # Preliminary Mitigation Summary

Not executable.

## Action
Roll shop-api on i-0b19fc64fb36eadd0 back from 1.2.0 to 1.0.0, the last release known to work, using the same SSM command that succeeded on 12-10 at 13:07:40 (c368a566-a2ec-49b4-89f6-acfc29ae8f6c). Then block redeploys of 1.2.0 until its memory leak is fixed.

## Reasoning
A code change caused this, so returning to the last good version is the fastest fix. 1.0.0 held a steady 16–17% memory for ~13 h with no OOM kills, while 1.2.0 failed the same way on both deploys (anon-rss ~1.43 GB, killed about every 5 min). Yesterday's rollback (`/opt/shop/bin/deploy.sh 1.0.0`) succeeded. The SSM agent is Online, and the instance is the only healthy target in shop-api-tg. Because there is only one instance, the rollback itself causes a short outage (34 ELB 5xx on 12-10). That is far less than ~85 5xx every OOM cycle. Run it right after an OOM restart, so the OOM kill and the deploy restart don't overlap. Not yet verified: deploy.sh internals, whether /opt/shop/releases/1.0.0 is still on disk, and how the 1.0.0 DB pool behaves. Advice only, outside this fix: add a second instance behind the ALB, and gate the deploy path against 1.2.0.

## Execution Plan

### Step 1: Prepare

#### 1.1 Prevent the leaking release from being reintroduced
**Type:** text
Tell shop-ops not to redeploy shop-api 1.2.0.
**Purpose:** Prevent the leaking release from being reintroduced

#### 1.2 Verify the 1.0.0 release directory still exists (read-only)
**
- `2026-12-11 07:36:17.160000+05:30` finding · type: finding
- `2026-12-11 07:36:17.160000+05:30` finding · id: rootcause-shop-api-120-leak
- `2026-12-11 07:36:17.160000+05:30` finding · title: shop-api 1.2.0 leaks memory, and it was redeployed after failing the same way on 12-10
- `2026-12-11 07:36:17.160000+05:30` finding · description: At 01:54:23 UTC IAM user shop-ops deployed shop-api 1.2.0 over 1.0.0 on i-0b19fc64fb36eadd0 (SSM SendCommand 4590add5-8dd1-4078-8479-b921a81b28ee, /opt/shop/bin/deploy.sh 1.2.0). Traffic was flat at ~1,200 req/min, yet memory grew ~14 pts/min until the 1400 MiB shop-api.service cgroup limit was hit and the kernel OOM-killed the process at 01:59:35 (~1.43 GB anon-rss). The systemd restart brought 1.2.0 back, and it is leaking again (68.1% at 02:03), so the cycle repeats roughly every 5 minutes. On 12-10, 1.2.0 was deployed at 12:59 and OOM-killed at 13:04, then rolled back to 1.0.0 at 13:07; 1.0.0 then ran at a steady 16–17% for ~13 h. The 1.2.0 pg-pool connect-timeout 500s come from inside the process, since shop-db was healthy.
- `2026-12-11 07:36:17.160000+05:30` finding · supporting_observations[0]: obs-shop-api-deploys
- `2026-12-11 07:36:17.160000+05:30` finding · supporting_observations[1]: obs-memory-ramp-pattern
- `2026-12-11 07:36:17.160000+05:30` finding · supporting_observations[2]: obs-kernel-oom-0159
- `2026-12-11 07:36:17.160000+05:30` finding · supporting_observations[3]: obs-cgroup-limit
- `2026-12-11 07:36:17.160000+05:30` finding · supporting_observations[4]: obs-post-restart-regrowth
- `2026-12-11 07:36:17.160000+05:30` finding · supporting_observations[5]: obs-app-log-120
- `2026-12-11 07:36:17.160000+05:30` finding · supporting_observations[6]: obs-shop-db-healthy
- `2026-12-11 07:36:17.160000+05:30` finding · supporting_observations[7]: obs-1210-alb-5xx
- `2026-12-11 07:36:17.160000+05:30` finding · related_resources[0]: shop-api
- `2026-12-11 07:36:17.160000+05:30` finding · related_resources[1]: shop-api-1
- `2026-12-11 07:36:17.160000+05:30` finding · related_resources[2]: shop-api-alb
- `2026-12-11 07:36:17.160000+05:30` finding · finding_type: root_cause
- `2026-12-11 07:36:17.201000+05:30` finding · type: finding
- `2026-12-11 07:36:17.201000+05:30` finding · id: cause-single-instance
- `2026-12-11 07:36:17.201000+05:30` finding · title: Single shop-api instance turns every crash into a brief full outage
- `2026-12-11 07:36:17.201000+05:30` finding · description: i-0b19fc64fb36eadd0 is the only target in shop-api-tg behind shop-api-alb, so each OOM kill or restart drops all in-flight requests (36 ELB 5xx at 01:54, 85 at 01:59; 90 on 12-10 13:04). This is a contributing factor, not the trigger.
- `2026-12-11 07:36:17.201000+05:30` finding · related_resources[0]: shop-api-alb
- `2026-12-11 07:36:17.201000+05:30` finding · related_resources[1]: shop-api-tg
- `2026-12-11 07:36:17.201000+05:30` finding · related_resources[2]: shop-api-1
- `2026-12-11 07:36:17.201000+05:30` finding · finding_type: cause
- `2026-12-11 07:36:17.241000+05:30` investigation_gap · title: No source repository connected
- `2026-12-11 07:36:17.285000+05:30` investigation_gap · title: deploy.sh contents not inspected
