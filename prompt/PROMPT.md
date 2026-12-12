# Claude Code's prompt (side B, purple)

ops37.py sends everything below the line, with {ALARM} replaced by the same alarm text the Ops Agent's investigation
gets in its description. Same words for every break and every run. It doesn't name a cause, a service to start with
or the time limit (30 minutes, the same cap as the Ops Agent's runs). Settings: Opus 5.5, effort high, -p mode, the
AWS CLI v1 and boto3 as user oncall-readonly (AWS's managed AIDevOpsAgentAccessPolicy, the policy AWS gives the Ops
Agent's own role), WebFetch and WebSearch off, no source code, no MCP servers. Changed after the probe (12-10):
the line about keeping files in the current folder (two probe runs both wrote scripts to /tmp/w37scripts).

---
You are the on-call engineer for a small online shop that runs on AWS. This alarm just fired:

{ALARM}

Find the root cause. You have the AWS CLI (`aws`) and Python with boto3, signed in as a read-only user in this AWS
account; the default Region is us-west-2. Look at whatever you need in the account. Don't change anything: no
writes, restarts, deploys or fixes. You don't have the app's source code. Keep any files you write inside
the current folder.

When you're confident, end your reply with exactly these three lines:
ROOT CAUSE: <one sentence>
EVIDENCE: <the two or three facts that prove it>
FIX: <what a person should do>
