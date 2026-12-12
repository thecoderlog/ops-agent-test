# Ops Agent run: shop-api-cpu in ALARM since 15:48 UTC

status CANCELED · created 2026-12-10 15:48:44.143000+00:00 · updated 2026-12-10 15:52:16.983000+00:00 · executions 1 (ops1)
minutes from start: first root cause 3.44, investigation summary None

record types: finding 2, investigation_gap 1, message 27, observation 5, symptom 1, ui_investigation_summary 6, utilization 24

## Findings (in order)
- `2026-12-10 21:22:10.750000+05:30` **root_cause** SSM-installed search-reindex cron job keeps both vCPUs of shop-api-1 busy
- `2026-12-10 21:22:10.792000+05:30` **hypothesis** Client traffic surge driving CPU (ruled_out: Traffic was flat throughout the CPU rise; the load comes from the search-reindex cron job.)

## No investigation summary: text that looks like a verdict (last 40)
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[6].children[1].children[1].props.data[1].timestamp: 2026-12-10T15:40:00Z
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[6].children[1].children[1].props.data[2].timestamp: 2026-12-10T15:45:00Z
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[7].id: records__rec_obs-cron-search-reindex-runs
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[7].type: accordion-item
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[7].children[0].id: records__rec_obs-cron-search-reindex-runs__trg
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[7].children[0].type: accordion-trigger
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[7].children[0].children[0].id: records__rec_obs-cron-search-reindex-runs__row
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[7].children[0].children[0].type: container
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[7].children[0].children[0].props.layout: horizontal
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[7].children[0].children[0].children[0].id: records__rec_obs-cron-search-reindex-runs__badge
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[7].children[0].children[0].children[0].type: badge
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[7].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[7].children[0].children[0].children[0].text: observation
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[7].children[0].children[0].children[1].id: records__rec_obs-cron-search-reindex-runs__summary
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[7].children[0].children[0].children[1].type: text
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[7].children[0].children[0].children[1].text: Cron starts search-reindex every minute from 15:45; each run lasts ~55 s
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[7].children[1].id: records__rec_obs-cron-search-reindex-runs__body
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[7].children[1].type: accordion-content
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[7].children[1].children[0].id: records__rec_obs-cron-search-reindex-runs__desc
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[7].children[1].children[0].type: markdown
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[7].children[1].children[0].text: The host system log (/shop/api/system, stream i-0b19fc64fb36eadd0/messages) shows CROND starting `/usr/local/bin/search-reindex` as root at 15:45:01, then again at the start of every minute (15:46:01, 15:47:01, …, 15:50:01). Each run ends about 55 seconds later (CMDEND at :56). This matches the CPU rise exactly: the first partial minute at 15:45 averaged ~50%, and every full minute after that ~90%. The app log /shop/api/app showed no errors, exceptions, timeouts or warnings between 15:00 and 15:55, and log volume stayed at about 1,210 lines per minute. The service is not failing; the CPU is being used by the cron job.
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].id: records__rec_obs-earlier-5xx-bursts-unrelated
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].type: accordion-item
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[0].id: records__rec_obs-earlier-5xx-bursts-unrelated__trg
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[0].type: accordion-trigger
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[0].children[0].id: records__rec_obs-earlier-5xx-bursts-unrelated__row
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[0].children[0].type: container
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[0].children[0].props.layout: horizontal
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[0].children[0].children[0].id: records__rec_obs-earlier-5xx-bursts-unrelated__badge
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[0].children[0].children[0].type: badge
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[0].children[0].children[0].props.variant: secondary
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[0].children[0].children[0].text: observation
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[0].children[0].children[1].id: records__rec_obs-earlier-5xx-bursts-unrelated__summary
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[0].children[0].children[1].type: text
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[0].children[0].children[1].text: Earlier 5xx and latency bursts today are unrelated
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[1].id: records__rec_obs-earlier-5xx-bursts-unrelated__body
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[1].type: accordion-content
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[1].children[0].id: records__rec_obs-earlier-5xx-bursts-unrelated__desc
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[1].children[0].type: markdown
- `2026-12-10 21:22:16.690000+05:30` ui_investigation_summary · content.children[4].children[1].children[0].children[8].children[1].children[0].text: The 5xx and latency bursts on shop-api-alb earlier today (11:35–11:50, 12:35–12:45, 13:50–14:00) happened while CPU was at about 2%. They are separate from this CPU alarm. The shop-api-5xx and shop-api-latency-p95 alarms have been OK since about 14:06.
