# Week 37 IAM setup (paste everything below into a fresh Claude Code session with Claude in Chrome on)

the author has approved creating two IAM users on his AWS account for the week 37 test (AWS Ops Agent vs Claude Code).
Do only the steps below, in Chrome and in this Mac's terminal. Rules: never read, print, copy or screenshot a secret
access key (only click "Download .csv file"); never put keys in ~/.aws; don't delete or change anything else in the
account; write the account id as <account> in anything you save.

KIT = /Users/you/Desktop/dev/YouTube/video-studio/videos/2026-12-10-ops-agent-test/04_scene/runs
NOTES = /Users/you/Desktop/dev/YouTube/video-studio/.transfer/w37-stage01/iam-setup.md

1. Chrome: open https://us-west-2.console.aws.amazon.com/cloudshell/home?region=us-west-2 in a new tab. If AWS asks
   him to sign in, ask him to sign in as the account owner and wait for him.
2. If CloudShell opens a terminal: paste the whole of KIT/iam/paste-into-cloudshell.txt into it (read the file from
   disk; paste it unchanged) and press Enter. Wait for the line `SHOP IAM DONE`. Note the lines that start with
   `created`, `updated`, `user` and `---`.
   If CloudShell is blocked or doesn't start within 3 minutes, do the same by hand in the IAM console instead:
   a. Policies > Create policy > JSON. Paste KIT/iam/shop-ops-policy.json with every `ACCOUNT` replaced by the
      12-digit account id (top-right account menu). Name it `shop-ops`, tag Project = coderlog-w37.
   b. Users > Create user `shop-ops`, no console access, attach policy `shop-ops`, tag Project = coderlog-w37.
   c. Users > Create user `oncall-readonly`, no console access, attach the AWS managed policy
      `AIDevOpsAgentAccessPolicy`, tag Project = coderlog-w37.
3. One access key per user, shop-ops first, then oncall-readonly: IAM > Users > the user > Security credentials >
   Create access key > use case "Command Line Interface (CLI)", tick the confirmation > Next > Create access key >
   "Download .csv file" > Done. If a user already has an access key, stop and ask him (don't delete keys).
4. Terminal: `python3 "$KIT/iam/keys-from-csv.py"` (with KIT set as above). It finds both CSVs in ~/Downloads, writes
   the profiles into ~/.config/coderlog/w37/, moves the CSVs there and prints only the last 4 characters of each key
   id. Don't open or print the CSVs.
5. Terminal: `cd "$KIT" && bash w37.sh venv && .venv/bin/python iam/check-profiles.py`. It must end with
   `PROFILES OK` (IAM can take a minute to accept a new key: if it fails, wait 60 seconds and run it once more).
6. Write NOTES: CloudShell or console, what was created (policy, users, attached policies), each key id's last 4,
   the check's output, anything odd (errors, extra screens). Close the AWS tabs you opened.
7. Tell him: say "iam done" in the project thread.

Don't run `w37.sh setup`, `up` or anything else; he runs those himself.
