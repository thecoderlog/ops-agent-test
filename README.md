# ops-agent-test

Breaks a real app on AWS ten different ways, one at a time, and sends each alarm to two detectives at the same moment: AWS Ops Agent (formerly AWS DevOps Agent) and Claude Code with a read-only AWS user. Then it grades each answer against a right answer written before the first run, and counts the minutes and the money.

AWS's post renaming the agent (2 December 2026) says: "Some have seen up to 75% lower mean time to resolution, 80% faster investigations, and 94% root-cause accuracy." It gives no method or sample size. AWS's Responsible AI page says how AWS tests the agent itself: real stacks, planted faults, an answer a person wrote first, Pass@1 and Pass^3. This kit does the same thing on one small app.

Video: I Broke My AWS App 10 Ways. Did the New AWS DevOps Agent Find Out Why? (The Coderlog, YouTube)

## What I got

10 and 11 December 2026, us-west-2, an AWS account on the Free plan. Three runs per side for every break, all six started together.

| | AWS Ops Agent | Claude Code |
|---|---|---|
| right cause, all runs | 30 of 30 | 30 of 30 |
| breaks where all 3 runs were right (Pass^3) | 10 of 10 | 10 of 10 |
| median minutes to the root cause | 3.89 | 2.66 |
| faster on (median per break) | 4 breaks | 6 breaks |
| cost per run at list price | about $3.05 | about $0.61 |

The minutes start when each run starts, which is a few seconds after the alarm. On most breaks the alarm fired 2.7 to 4 minutes after the change. The Ops Agent's cost is AWS's investigation-hours counter before and after each break at $0.0083 an agent-second: 3.864 hours this month, $115.46 at list price. My December bill shows $0.00 for it, because a new account's two-month trial covers 20 investigation hours a month. Claude Code's cost is its own `total_cost_usd` at API list price. It ran on a Max plan, so I paid nothing extra.

Three things worth knowing:

- Break 2 (a release that leaks memory) fooled all six runs the first time. My deploy script restarts the app in place, 32 requests failed in 1.6 seconds, and that fired `shop-api-5xx` before the leak did anything. All six blamed the restart, and the app ran out of memory two minutes later. Two of the three Ops Agent runs had started a memory theory when they were stopped. I count that first try as void (it's in `results/episodes/02-try1`), made the kit wait for the `shop-api-memory` alarm on break 2, and ran it again: all six named the leak.
- On break 10 my answer sheet was wrong. It said the traffic jump would swamp the server, but CPU sat at 18%. All six runs found the real limit: the app's pool of about ten database connections ran dry for about ten seconds. None of them made up a change.
- Every change in this test went through AWS, so CloudTrail recorded who changed what. All 30 Claude Code runs read CloudTrail, and the Ops Agent's findings quote it. The Ops Agent also remembers earlier investigations: on break 9 it listed two earlier outages of the day and ruled each out.

## How it works

- **The app** is the shop order API from my load test video (https://github.com/thecoderlog/agent-load-test): Node on one EC2 t4g.small behind an Application Load Balancer, RDS for PostgreSQL 17 on db.t4g.micro, one CloudFormation stack `shop-prod` (`stack/shop-prod.yaml`). The CloudWatch agent ships the app log, the system log and memory. k6 on the Mac sends about 20 requests a second all day.
- **Alarms** start each investigation: `shop-api-5xx`, `shop-api-unhealthy-hosts`, `shop-api-cpu`, `shop-api-memory`, `shop-api-latency-p95`.
- **The breaks** (`breaks/breaks.py`) are made one at a time by IAM user `shop-ops`, through the AWS API or an SSM command, the way an engineer would make them, and put back after both sides answer. Two bad deploys, two config changes, two capacity problems, two network changes, a rotated database password and a traffic jump where nothing is broken. `breaks/ANSWERS.md` has the right answer for each, written before any run, and the grading rule.
- **Side A, AWS Ops Agent**, in an Agent Space linked to the account. When the alarm fires, the kit opens three investigations through AWS's API (`CreateBacklogTask`, the alarm text as the description) and stops each one right after it posts its first root-cause finding. No chat.
- **Side B, Claude Code 2.1.337**, Claude Opus 5.5 at effort high, in `-p` mode, three runs at once, each in an empty folder. It gets the same alarm text (`prompt/PROMPT.md`) and the AWS CLI as IAM user `oncall-readonly`, which has AWS's managed `AIDevOpsAgentAccessPolicy`, the same policy the Ops Agent's role has. It can read everything and can't read secret values. Web tools and MCP are off.
- Neither side sees the source code, the kit or the answers.

## Run it

You need a Mac, Python 3, k6 (`brew install k6`), an AWS account you can create IAM users in, an Agent Space in AWS Ops Agent (made with AWS's console wizard in the same Region), and a Claude sign-in. Running the stack for a day or two used about $1 of AWS credit. The Ops Agent bills by the second after its trial, about $3 a run here, so the kit stops before a break once the month's investigation hours pass `W37_OPS_HOURS_CAP` (3.5 by default). New results go to `out/`, or to `W37_OUT`.

1. IAM, once: paste `iam/paste-into-cloudshell.txt` into AWS CloudShell (us-west-2) as the account owner. It makes policy `shop-ops`, user `shop-ops` with it, and user `oncall-readonly` with `AIDevOpsAgentAccessPolicy`, with no passwords or keys. Make an access key for each user in the console, download the CSVs and run `python3 iam/keys-from-csv.py <csv>`. The keys go to `~/.config/coderlog/w37/` and reach the agents only through `credential_process` (`iam/creds37.py`), never their folders. `iam/PROMPT-iam-setup.md` is the step-by-step I used.
2. Set `W37_SPACES` to your Agent Space id.
3. Then:

```
bash w37.sh venv          # .venv with boto3 1.44.22, the first with the Ops Agent API
bash w37.sh setup         # Claude Code for the runs, the agents' AWS CLI, both profiles checked, your Claude sign-in
bash w37.sh up            # the shop-prod stack, the releases, the database and the traffic (~35 min, creates things on AWS)
bash w37.sh probe         # one practice break (the app stopped) through the whole loop
bash w37.sh runs          # breaks 1-10, one at a time, ~25 min each; skips finished ones
bash w37.sh summary       # out/SUMMARY.md
bash w37.sh down --yes    # stop the traffic and delete the whole stack
```

`bash w37.sh status`, `undo <id>`, `usage` and `traffic start|stop|status` are there too. The runs use their own Claude Code install and config folder under `/private/tmp/w37` (`W37_WORK` moves it), so your own settings aren't touched, and no API key is read. Each run stops at 30 minutes, and the kit stops before a break when any `/usage` bar reaches 92%.

## What's here

- `ops37.py`, `w37.sh`: the kit (setup, stack, breaks, both sides, timers, usage counters, summary).
- `stats37.py`: the numbers from `results/` (`python3 stats37.py results`).
- `breaks/`: the ten breaks and their undo, and `ANSWERS.md`.
- `stack/`: the CloudFormation template and the database seed. `app/`: the app and the script that builds releases 1.0.0, 1.1.0 and 1.2.0. `load/`: the k6 traffic.
- `iam/`: the policies, the CloudShell setup, the key helper and `creds37.py`. `prompt/`: Claude Code's prompt.
- `rec.py`, `fakeaws37.py`, `fakeclaude37.py`, `vendor/`: the terminal recorder, a stand-in AWS and a stand-in Claude for testing the kit, and pyte/wcwidth.
- `results/`: every run as it ran. Per break `episodes/NN/`: the alarm, `episode.json`, and per run the Ops Agent's task, journal and verdict (A1-A3) or Claude Code's command, events, transcript and final answer (B1-B3). Plus `GRADES.json` with a quote for every grade, `SUMMARY.md`, `summary.json`, `runs.log` and the `/usage` screens. The k6 logs are left out (30 MB). The account id is `<account>`, my email `you@example.com`, my home folder `/Users/you`, my IP address masked. `W37_OUT=results python3 ops37.py summary` writes the same SUMMARY.md again.

## Limits

One small app on one account, ten breaks, three runs per side, two days. Every break was a change made inside AWS, so it left a trace in CloudTrail. I didn't test a slow partner API or a leak that builds for a week. The Ops Agent runs were stopped at their first root cause; left alone, my trial run went on to a fix plan and took eight to nine and a half minutes. Claude Code is priced at API list price, but it ran on a flat plan.

## Sources

- AWS, "AWS Ops Agent: the evolution of AWS DevOps Agent": https://aws.amazon.com/blogs/mt/aws-ops-agent-evolution-of-aws-devops-agent/
- AWS Responsible AI, AWS DevOps Agent: https://docs.aws.amazon.com/ai/responsible-ai/aws-aidevops-agent/overview.html
- AWS Ops Agent pricing: https://aws.amazon.com/ops-agent/pricing/

MIT licence (`LICENSE`).
