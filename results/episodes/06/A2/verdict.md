# Ops Agent run: shop-api-cpu in ALARM since 15:48 UTC

status CANCELED · created 2026-12-10 15:48:43.723000+00:00 · updated 2026-12-10 15:51:26.693000+00:00 · executions 1 (ops1)
minutes from start: first root cause 2.65, investigation summary None

record types: finding 1, message 22, observation 7, symptom 2, topology 1, ui_investigation_summary 7, utilization 19

## Findings (in order)
- `2026-12-10 21:21:22.836000+05:30` **root_cause** search-reindex cron job installed via SSM saturates both vCPUs

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[0].children[0].children[1].id: records__rec_obs-node-process-cpu-flat__summary
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[0].children[0].children[1].type: text
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[0].children[0].children[1].text: The shop-api node process's CPU did not change
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[1].id: records__rec_obs-node-process-cpu-flat__body
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[1].type: accordion-content
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[1].children[0].id: records__rec_obs-node-process-cpu-flat__desc
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[1].children[0].type: markdown
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[1].children[0].text: CWAgent procstat_cpu_usage for the node process (MainThread) stayed at 1.2–1.5% from 15:38 to 15:48, before and after the jump. The ~88 percentage points of extra CPU comes from outside the API process.
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].id: records__rec_topology-shop-prod
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].type: accordion-item
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].id: records__rec_topology-shop-prod__trg
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].type: accordion-trigger
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].children[0].id: records__rec_topology-shop-prod__row
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].children[0].type: container
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].children[0].props.layout: horizontal
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].children[0].children[0].id: records__rec_topology-shop-prod__badge
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].children[0].children[0].type: badge
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].children[0].children[0].props.variant: outline
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].children[0].children[0].text: topology
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].children[0].children[1].id: records__rec_topology-shop-prod__summary
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].children[0].children[1].type: text
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[0].children[0].children[1].text: **CloudFormation stack `shop-prod`** (us-west-2, <account>), created ~10:57–11:05 UTC on 2026-12-10:
- ALB `shop-api-alb` → target group `shop-api-tg` → EC2 `shop-api-1` (i-0b19fc64fb36eadd0, t4g.small, unlimited credits)
- RDS `shop-db` (db.shop.internal) with secrets shop/db/app and shop/db/master
- Log groups `/shop/api/app` and `/shop/api/system` (both empty); S3 release bucket
- Alarms → SNS `shop-alerts`: shop-api-cpu, shop-api-5xx, shop-api-latency-p95, shop-api-memory, shop-api-unhealthy-hosts, shop-db-cpu
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[1].id: records__rec_topology-shop-prod__body
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[1].type: accordion-content
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[1].children[0].id: records__rec_topology-shop-prod__desc
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[1].children[0].type: markdown
- `2026-12-10 21:21:22.716000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[9].children[1].children[0].text: **CloudFormation stack `shop-prod`** (us-west-2, <account>), created ~10:57–11:05 UTC on 2026-12-10:
- ALB `shop-api-alb` → target group `shop-api-tg` → EC2 `shop-api-1` (i-0b19fc64fb36eadd0, t4g.small, unlimited credits)
- RDS `shop-db` (db.shop.internal) with secrets shop/db/app and shop/db/master
- Log groups `/shop/api/app` and `/shop/api/system` (both empty); S3 release bucket
- Alarms → SNS `shop-alerts`: shop-api-cpu, shop-api-5xx, shop-api-latency-p95, shop-api-memory, shop-api-unhealthy-hosts, shop-db-cpu
- `2026-12-10 21:21:22.760000+05:30` observation · title: Root cron runs /usr/local/bin/search-reindex every minute from 15:45
- `2026-12-10 21:21:22.800000+05:30` observation · title: The shop-api node process's CPU did not change
- `2026-12-10 21:21:22.836000+05:30` finding · type: finding
- `2026-12-10 21:21:22.836000+05:30` finding · id: rc-search-reindex-cron
- `2026-12-10 21:21:22.836000+05:30` finding · title: search-reindex cron job installed via SSM saturates both vCPUs
- `2026-12-10 21:21:22.836000+05:30` finding · description: At 15:44:45 UTC, IAM user shop-ops ran SSM command 2b27e4cf-c8df-4355-b718-32bbdaddea89 (AWS-RunShellScript, comment "schedule search-reindex job (every minute)") on i-0b19fc64fb36eadd0 (shop-api-1, t4g.small, 2 vCPU). It created /usr/local/bin/search-reindex and /etc/cron.d/search-reindex (`* * * * * root`). Each run starts 2 loops of `gzip -9 -c /opt/shop/current/src/*.js > /dev/null` under `timeout 55`. That keeps both vCPUs busy ~55 of every 60 s and produces no output. It was the only change in the hour before the spike, and no ticket or planned change was found for it. The cron entry is still installed, so the load continues until it is removed.
- `2026-12-10 21:21:22.836000+05:30` finding · supporting_observations[0]: obs-ssm-sendcommand-1544
- `2026-12-10 21:21:22.836000+05:30` finding · supporting_observations[1]: obs-cron-search-reindex-runs
- `2026-12-10 21:21:22.836000+05:30` finding · supporting_observations[2]: obs-cpu-step-change
- `2026-12-10 21:21:22.836000+05:30` finding · supporting_observations[3]: obs-node-process-cpu-flat
- `2026-12-10 21:21:22.836000+05:30` finding · related_resources[0]: shop-api-1
- `2026-12-10 21:21:22.836000+05:30` finding · finding_type: root_cause
- `2026-12-10 21:21:22.874000+05:30` symptom · title: shop-api instance CPU above 80%
