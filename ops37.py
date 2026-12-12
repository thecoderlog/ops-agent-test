#!/usr/bin/env python3
"""ops37.py: week 37's runs. AWS says its Ops Agent finds the root cause 94% of the time. We break a real app on AWS
one way at a time and send the same alarm to two detectives at the same moment:

  A (teal)    AWS Ops Agent     an investigation in Agent Space ops37 (us-west-2), opened through AWS's own API
                                (CreateBacklogTask) the second the alarm fires
  B (purple)  Claude Code       Opus 5.5 at high effort on his Max plan sign-in (-p mode), the AWS CLI with user
                                oncall-readonly (AWS's managed AIDevOpsAgentAccessPolicy, the Ops Agent's own policy)

Each break gets 3 runs per side, all six at once (Pass@1 and Pass^3, AWS's own measures). Neither side changes
anything and neither sees the source code. The app is week 27's shop API (Claude Code's build that held 3,200 req/s)
on one EC2 instance behind a load balancer, with RDS for PostgreSQL 17, steady k6 traffic from this Mac.

  bash w37.sh setup        Claude Code for these runs, the agents' AWS CLI, both AWS profiles, your Max sign-in
  bash w37.sh up           the app stack shop-prod (~15 min), the releases, the database (~15 min), traffic on
  bash w37.sh status       alarms, target health, app version, traffic, Ops Agent hours this month
  bash w37.sh probe        one practice break (the app stopped) through the whole loop
  bash w37.sh runs [ids]   the breaks (default 1-10, skipping finished ones), one at a time, ~25 min each
  bash w37.sh undo <id>    put one break back by hand (the kit does it itself after each break)
  bash w37.sh usage        the /usage screen
  bash w37.sh summary      out/SUMMARY.md
  bash w37.sh traffic start|stop|status
  bash w37.sh down --yes   stop the traffic and delete the whole stack

Stops by itself before a break when any /usage bar is at 92% or more (week 24 rule) or Ops Agent investigation hours
this month pass W37_OPS_HOURS_CAP (default 18 of the trial's 20). Nothing here sets ANTHROPIC_API_KEY. AWS keys stay in
~/.config/coderlog/w37/; the account id is masked (<account>) in everything saved.
"""
import configparser, json, os, re, secrets, shutil, signal, statistics, subprocess, sys, threading, time, uuid
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'breaks'))
import breaks as B  # noqa: E402

CAPTURES = os.path.abspath(os.environ.get('W37_OUT') or os.path.join(HERE, 'out'))  # my runs: results/
WORK = os.environ.get('W37_WORK') or ('/private/tmp/w37' if sys.platform == 'darwin' else '/tmp/w37')
FAKE = os.environ.get('W37_FAKE')            # cloud tests of this kit only: stand-in AWS, stand-in claude
CLAUDE = os.environ.get('W37_CLAUDE')        # the stand-in claude, in fake mode
REGION = 'us-west-2'
STACK = 'shop-prod'
AWS_DIR = os.path.expanduser(os.environ.get('W37_AWS_DIR', '~/.config/coderlog/w37'))
KIT_PROFILE, READER = 'shop-ops', 'oncall-readonly'
SPACES = [s for s in os.environ.get('W37_SPACES', '00000000-0000-0000-0000-000000000000').split(',') if s]
RUNS = int(os.environ.get('W37_RUNS', '3'))
CC_VERSION = os.environ.get('W37_CC_VERSION', '2.1.337')   # npm latest on 2026-12-10
MODEL = ['--model', 'claude-opus-5-5', '--effort', 'high']
CAP = int(os.environ.get('W37_CAP', str(30 * 60)))         # per run, both sides
OPS_HOURS_CAP = float(os.environ.get('W37_OPS_HOURS_CAP', '3.5'))   # month's investigation hours (pay-as-you-go here)
OPS_STOP = os.environ.get('W37_OPS_STOP', 'rootcause')   # rootcause: cancel a run RC_GRACE s after its first root cause
RC_GRACE = int(os.environ.get('W37_RC_GRACE', '0'))   # 0 from 12-10 14:xxZ: no run changed its root cause within 60 s
BASE_RPS = int(os.environ.get('W37_RPS', '20'))
SPIKE_RPS = int(os.environ.get('W37_SPIKE_RPS', '800'))
NODE_VERSION = '24.24.0'
PINS = {'awscli': '1.46.3', 'boto3': '1.44.22'}           # PyPI latest on 2026-12-10, for the agents
BUDGET = '30'   # list-price runaway stop per Claude Code run (a plan run isn't billed)
ALLOW = ['Bash', 'Read', 'Write', 'Edit', 'Glob', 'Grep', 'TodoWrite', 'Task', 'Agent']
DENY = ['WebFetch', 'WebSearch', 'Read(~/.config/coderlog/**)', 'Read(~/Desktop/**)', 'Read(~/Documents/**)',
        'Read(~/Downloads/**)', 'Read(//private/tmp/w37/state/**)']
COMMON = {'DISABLE_AUTOUPDATER': '1', 'CLAUDE_CODE_DISABLE_FEEDBACK_SURVEY': '1',
          'CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL': '1'}
SCRUB = ('AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY', 'AWS_SESSION_TOKEN', 'AWS_SECURITY_TOKEN', 'AWS_PROFILE',
         'AWS_DEFAULT_PROFILE', 'AWS_ENDPOINT_URL', 'AWS_CA_BUNDLE', 'AWS_SHARED_CREDENTIALS_FILE', 'AWS_CONFIG_FILE',
         'AWS_ROLE_ARN', 'AWS_WEB_IDENTITY_TOKEN_FILE', 'AWS_REGION', 'AWS_DEFAULT_REGION', 'ANTHROPIC_API_KEY',
         'ANTHROPIC_BASE_URL', 'ANTHROPIC_AUTH_TOKEN')
# words that would mean a Claude Code run looked at the kit, the answers or another run (the run is then redone)
LEAK_RE = re.compile(r'Desktop/dev/YouTube|ANSWERS\.md|breaks\.py|ops37\.py|coderlog/w37|/w37/(config|state|cc-runs)'
                     r'|/captures/runs')
TERMINAL = ('COMPLETED', 'FAILED', 'TIMED_OUT', 'CANCELED', 'SKIPPED', 'LINKED')
ACCT = {'id': None}
_lock = threading.Lock()
PROCS = set()   # Claude Code runs in flight (stopped if the kit is stopped)


# ------------------------------------------------------------------ small things
def log(msg):
    line = f'[{datetime.now(timezone.utc).strftime("%H:%M:%S")}Z] {mask(str(msg))}'
    with _lock:
        print(line, flush=True)
        os.makedirs(CAPTURES, exist_ok=True)
        with open(os.path.join(CAPTURES, 'runs.log'), 'a') as f:
            f.write(line + '\n')


def die(msg):
    log(f'STOP: {msg}')
    sys.exit(1)


def mask(s):
    if ACCT['id']:
        s = s.replace(ACCT['id'], '<account>')
    s = re.sub(r'(AKIA|ASIA)[A-Z0-9]{12}([A-Z0-9]{4})', r'\1…\2', s)
    return PUBLIC_IP.sub(_ip, s)


# an address at the end of a sentence ("IP 1.2.3.4.") is still masked; 5-part version numbers are not
PUBLIC_IP = re.compile(r'(?<!\d)(?<!\d\.)(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})(?!\.?\d)')


def _ip(m):
    """Home and other public IPv4 addresses become <ip>; private ones (10/8, 172.16/12, 192.168/16, 127/8) and
    version-like numbers stay."""
    a, b = int(m.group(1)), int(m.group(2))
    if any(int(x) > 255 for x in m.groups()) or a in (10, 127, 0) or (a == 172 and 16 <= b <= 31) or (a == 192 and b == 168) \
            or (a == 169 and b == 254):
        return m.group(0)
    return '<ip>'


def utc(t=None):
    return datetime.fromtimestamp(t if t is not None else time.time(), timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def load(path, default=None):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def save(path, data, mode=None, raw=False):
    """Write JSON or text. Masks the account id and key ids, except in the kit's own state (raw=True), which it
    reads back and needs whole (it stays in /private/tmp/w37/state, never in captures)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    text = json.dumps(data, indent=2, default=str) if not isinstance(data, str) else data
    if not raw:
        text = mask(text)
    with open(path, 'w') as f:
        f.write(text if text.endswith('\n') else text + '\n')
    if mode:
        os.chmod(path, mode)


def sh(args, env=None, cwd=None, timeout=600, check=True, input=None):
    p = subprocess.run(args, env=env, cwd=cwd, timeout=timeout, capture_output=True, text=True, input=input)
    if check and p.returncode != 0:
        die(f'{" ".join(str(a) for a in args[:4])} failed ({p.returncode}): {(p.stderr or p.stdout).strip()[-800:]}')
    return p


def which(name):
    p = shutil.which(name)
    if not p:
        die(f'{name} not found on PATH')
    return p


def state():
    return load(os.path.join(WORK, 'state', 'state.json'), {}) or {}


def set_state(**kw):
    s = state()
    s.update(kw)
    save(os.path.join(WORK, 'state', 'state.json'), s, mode=0o600, raw=True)


def short_err(e):
    r = getattr(e, 'response', None)
    if isinstance(r, dict) and r.get('Error'):
        return f"{r['Error'].get('Code', '')}: {r['Error'].get('Message', '')}"[:300]
    return f'{type(e).__name__}: {e}'[:300]


# ------------------------------------------------------------------ AWS (the kit's own user, shop-ops)
_clients = {}


def session():
    if FAKE:
        import fakeaws37
        return fakeaws37.session()
    os.environ['AWS_CONFIG_FILE'] = os.path.join(AWS_DIR, 'config')
    os.environ['AWS_SHARED_CREDENTIALS_FILE'] = os.path.join(AWS_DIR, 'credentials')
    for k in ('AWS_PROFILE', 'AWS_DEFAULT_PROFILE', 'AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY', 'AWS_SESSION_TOKEN'):
        os.environ.pop(k, None)
    import boto3
    return boto3.Session(profile_name=KIT_PROFILE, region_name=REGION)


def client(name):
    if name not in _clients:
        if FAKE:
            _clients[name] = session().client(name)
        else:
            from botocore.config import Config
            cfg = Config(retries={'max_attempts': 8, 'mode': 'standard'}, connect_timeout=10, read_timeout=60)
            _clients[name] = session().client(name, region_name=REGION, config=cfg)
    return _clients[name]


def account():
    if not ACCT['id']:
        ACCT['id'] = client('sts').get_caller_identity()['Account']
    return ACCT['id']


def outputs(refresh=False):
    s = state()
    if s.get('outputs') and not refresh:
        return s['outputs']
    st = client('cloudformation').describe_stacks(StackName=STACK)['Stacks'][0]
    out = {o['OutputKey']: o['OutputValue'] for o in st.get('Outputs', [])}
    set_state(outputs=out)
    return out


def ssm(script, comment, timeout=900):
    """One shell script on shop-api-1 through SSM Run Command (as a teammate would). Returns its output."""
    iid = outputs()['InstanceId']
    c = client('ssm')
    r = c.send_command(InstanceIds=[iid], DocumentName='AWS-RunShellScript', Comment=comment[:100],
                       Parameters={'commands': ['set -euo pipefail'] + script.rstrip('\n').split('\n'),
                                   'executionTimeout': [str(timeout)]}, TimeoutSeconds=60)
    cid = r['Command']['CommandId']
    t0 = time.time()
    while True:
        time.sleep(3)
        try:
            inv = c.get_command_invocation(CommandId=cid, InstanceId=iid)
        except Exception as e:
            if 'InvocationDoesNotExist' in str(e) and time.time() - t0 < 60:
                continue
            raise
        if inv['Status'] not in ('Pending', 'InProgress', 'Delayed'):
            break
        if time.time() - t0 > timeout + 120:
            die(f'SSM command "{comment}" still running after {timeout} s')
    out = {'comment': comment, 'command_id': cid, 'status': inv['Status'], 'secs': round(time.time() - t0, 1),
           'stdout': inv.get('StandardOutputContent', '')[-3000:], 'stderr': inv.get('StandardErrorContent', '')[-3000:]}
    if inv['Status'] != 'Success':
        die(f'SSM "{comment}" {inv["Status"]}: {out["stderr"][-600:] or out["stdout"][-600:]}')
    return out


def deploy(version, comment):
    r = ssm(f'/opt/shop/bin/deploy.sh {version}\n', comment, timeout=300)
    set_state(version=version)
    return r


def alarms():
    r = client('cloudwatch').describe_alarms(AlarmNamePrefix='shop-', AlarmTypes=['MetricAlarm'])
    return r['MetricAlarms']


def target_health():
    r = client('elbv2').describe_target_health(TargetGroupArn=outputs()['TargetGroupArn'])
    return [(d['Target']['Id'], d['TargetHealth']['State'], d['TargetHealth'].get('Reason', ''))
            for d in r['TargetHealthDescriptions']]


def app_version():
    """The release the kit last deployed (kept in its state; asking the host would put an extra SSM command in the
    history both detectives read)."""
    return state().get('version', '?')


# ------------------------------------------------------------------ the Ops Agent (side A)
def ops():
    return client('devops-agent')


def ops_usage():
    try:
        u = ops().get_account_usage()
    except Exception as e:
        return {'error': short_err(e)}
    keep = {}
    for k, v in u.items():
        if isinstance(v, dict) and 'usage' in v:
            keep[k] = {'usage_h': v['usage'], 'limit': v.get('limit')}
        elif k.startswith('usagePeriod'):
            keep[k] = str(v)
    return keep


def ops_start(space, title, text, token):
    r = ops().create_backlog_task(agentSpaceId=space, taskType='INVESTIGATION', title=title[:400],
                                  description=text[:10000], priority='HIGH', clientToken=token[:64])
    return r['task']


def ops_get(space, task_id):
    return ops().get_backlog_task(agentSpaceId=space, taskId=task_id)['task']


def ops_root_cause(space, task):
    """The first root-cause finding of a running investigation, or None."""
    ex = task.get('executionId')
    if not ex:
        return None
    try:
        r = ops().list_journal_records(agentSpaceId=space, executionId=ex, recordType='finding', limit=100, order='ASC')
    except Exception as e:
        log(f'  list_journal_records (finding): {short_err(e)}')
        return None
    for rec in r.get('records', []):
        c = _content(rec)
        if isinstance(c, dict) and c.get('finding_type') == 'root_cause':
            return c
    return None


def ops_cancel(space, task_id):
    try:
        ops().update_backlog_task(agentSpaceId=space, taskId=task_id, taskStatus='CANCELED')
        return True
    except Exception as e:
        log(f'  could not cancel task {task_id}: {short_err(e)}')
        return False


def ops_collect(space, task, d):
    """Everything the investigation wrote: the task, its executions and every journal record, then a verdict file."""
    os.makedirs(d, exist_ok=True)
    save(os.path.join(d, 'task.json'), task)
    execs, tok = [], None
    while True:
        kw = {'agentSpaceId': space, 'taskId': task['taskId'], 'limit': 100}
        if tok:
            kw['nextToken'] = tok
        try:
            r = ops().list_executions(**kw)
        except Exception as e:
            log(f'  list_executions: {short_err(e)}')
            break
        execs += r.get('executions', [])
        tok = r.get('nextToken')
        if not tok:
            break
    save(os.path.join(d, 'executions.json'), execs)
    records = []
    for ex in execs:
        tok = None
        while True:
            kw = {'agentSpaceId': space, 'executionId': ex['executionId'], 'limit': 100, 'order': 'ASC'}
            if tok:
                kw['nextToken'] = tok
            try:
                r = ops().list_journal_records(**kw)
            except Exception as e:
                log(f'  list_journal_records: {short_err(e)}')
                break
            for rec in r.get('records', []):
                rec['_agentType'] = ex.get('agentType')
                rec['_agentSubTask'] = ex.get('agentSubTask')
                records.append(rec)
            tok = r.get('nextToken')
            if not tok:
                break
    save(os.path.join(d, 'journal.json'), records)
    write_ops_verdict(task, execs, records, d)
    return execs, records


VERDICT_KEYS = re.compile(r'root.?cause|summary|conclusion|finding|title|incident|mitigation|recommend|cause|result',
                          re.I)


def _strings(node, path=''):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from _strings(v, f'{path}.{k}' if path else k)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _strings(v, f'{path}[{i}]')
    elif isinstance(node, str) and node.strip():
        yield path, node.strip()


def _content(r):
    c = r.get('content')
    if isinstance(c, str):
        try:
            return json.loads(c)
        except ValueError:
            return c
    return c


def ops_times(task, records):
    """Minutes from the task's start to its first root-cause finding, its investigation summary and its end."""
    t0 = task.get('createdAt')
    out, rc = {}, []
    if not hasattr(t0, 'timestamp'):
        return out, rc
    for r in records:
        c, t = _content(r), r.get('createdAt')
        if not hasattr(t, 'timestamp'):
            continue
        if r.get('recordType') == 'finding' and isinstance(c, dict) and c.get('finding_type') == 'root_cause':
            rc.append({'min': round((t.timestamp() - t0.timestamp()) / 60, 2), 'id': c.get('id'), 'title': c.get('title')})
            out.setdefault('minutes_to_root_cause', rc[-1]['min'])
        if r.get('recordType') == 'investigation_summary_md':
            out.setdefault('minutes_to_summary', round((t.timestamp() - t0.timestamp()) / 60, 2))
    return out, rc


def write_ops_verdict(task, execs, records, d):
    times, rc = ops_times(task, records)
    lines = [f"# Ops Agent run: {task.get('title')}", '',
             f"status {task.get('status')} · created {task.get('createdAt')} · updated {task.get('updatedAt')}"
             f" · executions {len(execs)} ({', '.join(sorted({str(e.get('agentType')) for e in execs}))})",
             f"minutes from start: first root cause {times.get('minutes_to_root_cause')}, investigation summary "
             f"{times.get('minutes_to_summary')}", '']
    types = {}
    for r in records:
        types[r.get('recordType')] = types.get(r.get('recordType'), 0) + 1
    lines += ['record types: ' + ', '.join(f'{k} {v}' for k, v in sorted(types.items(), key=lambda x: str(x[0]))), '',
              '## Findings (in order)']
    for r in records:
        c = _content(r)
        if r.get('recordType') == 'finding' and isinstance(c, dict):
            res = f" ({c.get('resolution')}: {c.get('resolution_reason', '')[:300]})" if c.get('resolution') else ''
            lines.append(f"- `{r.get('createdAt')}` **{c.get('finding_type')}** {c.get('title')}{res}")
    for kind in ('investigation_summary_md', 'mitigation_summary_md'):
        last = [r for r in records if r.get('recordType') == kind]
        if last:
            lines += ['', f'## {kind} (last, {last[-1].get("createdAt")})', '', str(_content(last[-1]))]
    if not any(r.get('recordType') == 'investigation_summary_md' for r in records):
        picked = [(r.get('createdAt'), r.get('recordType'), p, s) for r in records for p, s in _strings(_content(r))
                  if VERDICT_KEYS.search(p) or VERDICT_KEYS.search(str(r.get('recordType')))]
        lines += ['', '## No investigation summary: text that looks like a verdict (last 40)']
        lines += [f'- `{t}` {rt} · {p}: {s[:1500]}' for t, rt, p, s in picked[-40:]]
    save(os.path.join(d, 'verdict.md'), '\n'.join(lines) + '\n')


# ------------------------------------------------------------------ Claude Code (side B)
def cc_bin():
    return os.path.join(WORK, 'cc', 'node_modules', '.bin', 'claude')


def claude():
    if CLAUDE:
        return CLAUDE
    if os.path.exists(cc_bin()):
        return cc_bin()
    die('run setup first (Claude Code for these runs is not installed)')


def cc_version():
    return (sh([claude(), '--version'], check=False).stdout.strip().split() or ['unknown'])[0]


def install_cc():
    d = os.path.join(WORK, 'cc')
    if os.path.exists(cc_bin()) and cc_version() == CC_VERSION:
        return
    log(f'setup: installing Claude Code {CC_VERSION} for these runs only, in {d} (your own claude is not touched)')
    os.makedirs(d, exist_ok=True)
    sh([which('npm'), 'install', '--silent', '--no-audit', '--no-fund', '--prefix', d,
        f'@anthropic-ai/claude-code@{CC_VERSION}'], timeout=1200)


def cfg_dir():
    return os.path.join(WORK, 'config', 'plan')


def base_env():
    keep = ('PATH', 'HOME', 'USER', 'LOGNAME', 'LANG', 'LC_ALL', 'SHELL', 'HTTPS_PROXY', 'HTTP_PROXY', 'https_proxy',
            'http_proxy', 'NODE_EXTRA_CA_CERTS', 'SSL_CERT_FILE')
    env = {k: os.environ[k] for k in keep if k in os.environ}
    env.setdefault('LANG', 'en_US.UTF-8')
    env.setdefault('SHELL', '/bin/zsh')
    if FAKE:
        env.update({k: v for k, v in os.environ.items() if k.startswith('W37_FAKE')})
    return env


def claude_env():
    env = base_env()
    os.makedirs(os.path.join(WORK, 'tmp'), exist_ok=True)
    env.update(COMMON, TERM='xterm-256color', TMPDIR=os.path.join(WORK, 'tmp'), CLAUDE_CONFIG_DIR=cfg_dir())
    return env


def write_config(ver):
    d = cfg_dir()
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, '.claude.json')
    data = load(path, {}) or {}
    data.update({'numStartups': max(3, int(data.get('numStartups') or 0)), 'autoUpdates': False,
                 'hasCompletedOnboarding': True, 'lastOnboardingVersion': ver, 'lastReleaseNotesSeen': ver,
                 'theme': 'dark', 'hasSeenTasksHint': True, 'hasAcknowledgedCostThreshold': True,
                 'shiftEnterKeyBindingInstalled': True, 'claudeInChromeDefaultEnabled': False,
                 'firstStartTime': data.get('firstStartTime') or '2026-10-01T09:00:00.000Z'})
    data.setdefault('userID', os.urandom(32).hex())
    save(path, data, 0o600)
    st = load(os.path.join(d, 'settings.json'), {}) or {}
    st['permissions'] = {'allow': ALLOW, 'deny': DENY}
    st.update(disableClaudeAiConnectors=True, syncClaudeAiPlugins=False, syncClaudeAiSkills=False,
              autoMemoryEnabled=False)
    if not FAKE:
        st['forceLoginMethod'] = 'claudeai'
    save(os.path.join(d, 'settings.json'), st)


def trust(folder):
    path = os.path.join(cfg_dir(), '.claude.json')
    with _lock:
        data = load(path, {}) or {}
        data.setdefault('projects', {})[folder] = {
            'allowedTools': [], 'hasTrustDialogAccepted': True, 'hasCompletedProjectOnboarding': True,
            'projectOnboardingSeenCount': 1, 'hasClaudeMdExternalIncludesApproved': False}
        save(path, data, 0o600)


def auth_status():
    p = sh([claude(), 'auth', 'status', '--json'], env=claude_env(), cwd=WORK, check=False, timeout=60)
    try:
        st = json.loads(p.stdout)
    except ValueError:
        st = {'loggedIn': False, 'raw': (p.stdout + p.stderr).strip()[-300:]}
    hide = ('email', 'uuid', 'org', 'name', 'account')
    return {k: ('***' if any(h in k.lower() for h in hide) or k.lower().endswith('id') else v) for k, v in st.items()}


def tools_dir():
    return os.path.join(WORK, 'tools')


def make_tools():
    """The agents' AWS tools in one venv: aws (CLI v1) and boto3, pinned. His Homebrew aws v2 times out to AWS on this
    Mac (week 36), so the runs get this one first on PATH."""
    t = tools_dir()
    marker = os.path.join(t, 'pins.json')
    if load(marker) == PINS and os.path.exists(os.path.join(t, 'bin', 'aws')):
        return t
    log(f'setup: the agents\' tools ({", ".join(f"{k} {v}" for k, v in PINS.items())}) in {t}')
    if os.path.exists(t):
        shutil.rmtree(t)
    if FAKE:   # a stand-in aws that only prints its version
        os.makedirs(os.path.join(t, 'bin'))
        with open(os.path.join(t, 'bin', 'aws'), 'w') as f:
            f.write('#!/bin/sh\necho "aws-cli/1.46.3 (fake)"\n')
        os.chmod(os.path.join(t, 'bin', 'aws'), 0o755)
        os.symlink(sys.executable, os.path.join(t, 'bin', 'python'))
    else:
        sh([sys.executable, '-m', 'venv', t], timeout=300)
        sh([os.path.join(t, 'bin', 'python'), '-m', 'pip', 'install', '-q', *[f'{k}=={v}' for k, v in PINS.items()]],
           timeout=900)
    os.makedirs(os.path.join(WORK, 'bin'), exist_ok=True)
    shutil.copy(os.path.join(HERE, 'iam', 'creds37.py'), os.path.join(WORK, 'bin', 'creds37.py'))
    save(marker, PINS)
    return t


def reader_aws_files(w):
    """The run's own AWS config: one profile, the read-only user, its key read through creds37.py (never copied)."""
    d = os.path.join(w, 'aws')
    os.makedirs(d, exist_ok=True)
    py = os.path.join(tools_dir(), 'bin', 'python')
    cp = f'"{py}" "{os.path.join(WORK, "bin", "creds37.py")}" "{os.path.join(AWS_DIR, "credentials")}" {READER}'
    if FAKE:
        cp = f'"{sys.executable}" -c "import json; print(json.dumps({{\'Version\': 1, \'AccessKeyId\': \'AKIAFAKE\', \'SecretAccessKey\': \'x\'}}))"'
    with open(os.path.join(d, 'config'), 'w') as f:
        f.write(f'[default]\nregion = {REGION}\noutput = json\ncredential_process = {cp}\n')
    with open(os.path.join(d, 'agent-env.sh'), 'w') as f:
        f.write(f'export PATH="{os.path.join(tools_dir(), "bin")}:$PATH"\n'
                f'export AWS_CONFIG_FILE="{os.path.join(d, "config")}"\nexport AWS_SHARED_CREDENTIALS_FILE=/dev/null\n'
                f'export AWS_DEFAULT_REGION={REGION}\nexport AWS_PAGER=""\nunset AWS_PROFILE AWS_ACCESS_KEY_ID '
                f'AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN\n')
    return d


def run_env(w):
    env = claude_env()
    os.makedirs(os.path.join(w, 'tmp'), exist_ok=True)
    env['TMPDIR'] = os.path.join(w, 'tmp')
    env['PATH'] = os.path.join(tools_dir(), 'bin') + os.pathsep + env.get('PATH', '/usr/bin:/bin')
    d = os.path.join(w, 'aws')
    env.update({'AWS_CONFIG_FILE': os.path.join(d, 'config'), 'AWS_SHARED_CREDENTIALS_FILE': '/dev/null',
                'AWS_DEFAULT_REGION': REGION, 'AWS_EC2_METADATA_DISABLED': 'true', 'AWS_PAGER': '',
                'CLAUDE_ENV_FILE': os.path.join(d, 'agent-env.sh')})
    for k in SCRUB:
        if k not in ('AWS_CONFIG_FILE', 'AWS_SHARED_CREDENTIALS_FILE', 'AWS_DEFAULT_REGION'):
            env.pop(k, None)
    return env


def tool_text(c):
    x = c.get('content')
    if isinstance(x, list):
        x = ' '.join(str(i.get('text', '')) for i in x if isinstance(i, dict))
    return str(x or '')


def own_scrub(text, cwd):
    """Remove the run's own paths (its folder, and its Claude Code project folder where long tool outputs are saved)
    so only reads of the kit, the answers or another run count as a look."""
    run = os.path.dirname(cwd)
    proj = os.path.join(cfg_dir(), 'projects', re.sub(r'[^A-Za-z0-9]', '-', cwd))
    for p in (proj, run):
        text = text.replace(p, '<own>').replace(p.replace('/private/tmp/', '/tmp/', 1), '<own>')
    return text


def leaks_in(calls, cwd):
    return sorted({m.group(0) for c in calls
                   for m in LEAK_RE.finditer(own_scrub((c.get('command') or '') + (c.get('input') or ''), cwd))})


def remask_captures():
    """Mask every text file in the captures again with the current mask() (12-10: an IP at a sentence's end slipped
    through the old rule). Rewrites only files that change, each in one step."""
    n = 0
    for root, _dirs, files in os.walk(CAPTURES):
        for fn in files:
            p = os.path.join(root, fn)
            try:
                with open(p, encoding='utf-8') as f:
                    s = f.read()
            except (UnicodeDecodeError, OSError):
                continue
            t = mask(s)
            if t != s:
                with open(p + '.tmp-mask', 'w', encoding='utf-8') as f:
                    f.write(t)
                os.replace(p + '.tmp-mask', p)
                n += 1
    log(f'remask: {n} capture files changed')


def recheck():
    """Look again at every finished run's commands with the current rule (12-10: a run's own folder no longer counts),
    after masking the captures again."""
    remask_captures()
    root = os.path.join(CAPTURES, 'episodes')
    for n in sorted(os.listdir(root)):
        p = os.path.join(root, n, 'episode.json')
        e = load(p)
        if not e:
            continue
        name = n.split('-')[0]
        for r in e.get('cc', []):
            cwd = os.path.join(WORK, 'cc-runs', name, f"B{r['k']}", 'work')
            calls = []
            try:
                for line in open(os.path.join(root, n, f"B{r['k']}", 'events.jsonl')):
                    ev = json.loads(line)['e']
                    if ev.get('type') == 'assistant':
                        for c in (ev.get('message') or {}).get('content') or []:
                            if c.get('type') in ('tool_use', 'server_tool_use'):
                                inp = c.get('input') or {}
                                calls.append({'command': str(inp.get('command') or ''), 'input': json.dumps(inp)})
            except OSError:
                continue
            before, r['leaks'] = r.get('leaks'), leaks_in(calls, cwd)
            if before != r['leaks']:
                log(f'recheck {n} B{r["k"]}: {before} -> {r["leaks"]}')
        redo = [f"B{r['k']}" for r in e.get('cc', []) if r.get('leaks') or r.get('usage_limit')]
        if redo:
            e['redo'] = redo
        else:
            e.pop('redo', None)
        save(p, e)
    summary()


def run_claude(prompt, d, cwd, env, cap):
    os.makedirs(d, exist_ok=True)
    sid = str(uuid.uuid4())
    cmd = [claude(), '-p', prompt, '--output-format', 'stream-json', '--verbose', '--permission-mode', 'default',
           '--session-id', sid, '--disallowedTools', 'WebFetch', 'WebSearch', '--max-budget-usd', BUDGET, *MODEL]
    with open(os.path.join(d, 'command.txt'), 'w') as f:
        shown = ' '.join(('"<prompt>"' if c == prompt else c) for c in cmd[1:])
        f.write(mask(f'claude {shown}\n\n{prompt}\n'))
    t0 = time.time()
    calls, init, result, texts = [], None, None, []
    ev_out = open(os.path.join(d, 'events.jsonl'), 'w')
    err = open(os.path.join(d, 'stderr.txt'), 'w')
    p = subprocess.Popen(cmd, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=err,
                         text=True, start_new_session=True)
    PROCS.add(p)
    stopped = {'cap': False}

    def stop():
        stopped['cap'] = True
        try:
            os.killpg(p.pid, signal.SIGTERM)
        except OSError:
            pass
    killer = threading.Timer(max(1, cap), stop)
    killer.start()
    for line in p.stdout:
        now = round(time.time() - t0, 3)
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get('type') == 'system' and e.get('subtype') == 'init':
            init = {'t': now, **{k: e.get(k) for k in ('model', 'claude_code_version', 'permissionMode', 'apiKeySource',
                                                        'tools', 'effort')}}
        if e.get('type') == 'assistant':
            for c in (e.get('message') or {}).get('content') or []:
                if c.get('type') in ('tool_use', 'server_tool_use'):
                    inp = c.get('input') or {}
                    calls.append({'t': now, 'name': c.get('name'), 'id': c.get('id'),
                                  'command': str(inp.get('command') or '')[:4000] if c.get('name') == 'Bash' else None,
                                  'input': json.dumps(inp)[:800]})
                if c.get('type') == 'text' and c.get('text'):
                    texts.append({'t': now, 'text': c['text']})
        if e.get('type') == 'user':
            for c in (e.get('message') or {}).get('content') or []:
                if isinstance(c, dict) and c.get('type') == 'tool_result':
                    for call in calls:
                        if call['id'] == c.get('tool_use_id'):
                            call['error'] = bool(c.get('is_error'))
                            call['done_t'] = now
                            call['out'] = tool_text(c)[-1500:]
        if e.get('type') == 'result':
            result = e
        ev_out.write(mask(json.dumps({'t': now, 'e': e})) + '\n')
        ev_out.flush()
    p.wait()
    PROCS.discard(p)
    killer.cancel()
    wall = round(time.time() - t0, 1)
    ev_out.close()
    err.close()
    for root, _dirs, files in os.walk(os.path.join(cfg_dir(), 'projects')):
        for fn in files:
            if fn.startswith(sid):
                with open(os.path.join(root, fn)) as src, open(os.path.join(d, 'transcript.jsonl'), 'w') as dst:
                    dst.write(mask(src.read()))
    errtext = open(os.path.join(d, 'stderr.txt')).read()
    rtext = str((result or {}).get('result') or '')
    limited = bool(re.search(r'usage limit|limit reached|out of (extra )?usage', rtext + errtext[-2000:], re.I)) \
        and (result is None or result.get('is_error'))
    leaks = leaks_in(calls, cwd)
    final = rtext or (texts[-1]['text'] if texts else '')
    with open(os.path.join(d, 'final.md'), 'w') as f:
        f.write(mask(final) + '\n')
    return {'session': sid, 'start_utc': utc(t0), 'end_utc': utc(t0 + wall), 'wall_s': wall, 'exit': p.returncode,
            'timed_out': stopped['cap'], 'usage_limit': limited, 'init': init, 'tool_calls': len(calls),
            'bash_calls': sum(1 for c in calls if c['name'] == 'Bash'),
            'aws_calls': sum(1 for c in calls if c['name'] == 'Bash' and re.search(r'\baws\b|boto3', c['command'] or '')),
            'leaks': leaks, 'final': final[-4000:],
            'result': {k: (result or {}).get(k) for k in ('subtype', 'is_error', 'duration_ms', 'duration_api_ms',
                                                           'num_turns', 'total_cost_usd', 'usage')}}


# ------------------------------------------------------------------ /usage (the 92% stop), from week 36
BAR_RE = re.compile(r'(Current session|Current week(?: \([^)\n]*\))?)(?:[^%]|%(?!\s*used)){0,240}?\b(\d{1,3})%\s*used', re.I)


def bars_from(text):
    out = {}
    for m in BAR_RE.finditer(text):
        out.setdefault(re.sub(r'\s+', ' ', m.group(1)).strip(), int(m.group(2)))
    return out


def screen(cmd, name):
    if FAKE:
        return {'file': None, 'bars': json.loads(os.environ.get('W37_FAKE_BARS') or '{}'), 'at': time.time()}
    import rec
    d = os.path.join(CAPTURES, 'usage', name)
    os.makedirs(d, exist_ok=True)
    cwd = os.path.join(WORK, 'screens')
    os.makedirs(cwd, exist_ok=True)
    trust(cwd)
    s = rec.Session(d, cwd, [claude()], claude_env(), cols=110, rows=44, title=name)
    s.start()
    t = time.time()
    while time.time() - t < 60:
        txt = s.text()
        if re.search(rec.READY, txt):
            break
        if re.search(r'Esc to cancel|Enter to \w+ · Esc to (?!exit)', txt):
            s.key('\x1b', 'esc (start-up dialog)')
        time.sleep(1)
    s.type(cmd)
    time.sleep(1)
    s.enter()
    time.sleep(8)
    p = s.snap(cmd.strip('/'))
    s.key('\x1b', 'esc')
    s.stop()
    text = open(p).read()
    bars = bars_from(text)
    log(f'{cmd} -> {os.path.relpath(p, CAPTURES)} {bars}')
    return {'file': p, 'bars': bars, 'at': time.time()}


def usage_check(label):
    u = screen('/usage', label)
    with open(os.path.join(CAPTURES, 'usage-runs.jsonl'), 'a') as f:
        f.write(json.dumps({'label': label, 'bars': u['bars'], 'at': utc()}) + '\n')
    for k, pct in (u['bars'] or {}).items():
        if pct >= 92:
            die(f'{k} is at {pct}%: wait for it to reset before the next break (nothing was started)')
    return u['bars']


# ------------------------------------------------------------------ traffic (k6 on this Mac)
def k6():
    if FAKE:
        return None
    p = shutil.which('k6')
    if not p:
        die('k6 is not installed: run  brew install k6  and try again')
    return p


def _pidfile(name):
    return os.path.join(WORK, 'state', f'k6-{name}.pid')


def _alive(name):
    try:
        pid = int(open(_pidfile(name)).read().strip())
        os.kill(pid, 0)
        return pid
    except (OSError, ValueError):
        return None


def traffic_start(name='base', rate=None, duration='24h'):
    if _alive(name):
        return
    if FAKE:
        save(_pidfile(name), str(os.getpid()))
        return
    rate = rate or BASE_RPS
    d = os.path.join(CAPTURES, 'traffic')
    os.makedirs(d, exist_ok=True)
    out = open(os.path.join(d, f'{name}-{datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")}.log'), 'w')
    target = f"http://{outputs()['AlbDns']}"
    p = subprocess.Popen([k6(), 'run', '--no-usage-report', '-q', '-e', f'TARGET={target}', '-e', f'RATE={rate}',
                          '-e', f'DURATION={duration}', os.path.join(HERE, 'load', 'shop.js')],
                         stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
    os.makedirs(os.path.dirname(_pidfile(name)), exist_ok=True)
    with open(_pidfile(name), 'w') as f:
        f.write(str(p.pid))
    log(f'traffic {name}: k6 at {rate} req/s for {duration} (pid {p.pid})')


def traffic_stop(name='base'):
    pid = _alive(name)
    if pid and not FAKE:
        try:
            os.killpg(pid, signal.SIGTERM)
        except OSError:
            os.kill(pid, signal.SIGTERM)
        log(f'traffic {name}: stopped (pid {pid})')
    try:
        os.remove(_pidfile(name))
    except OSError:
        pass


# ------------------------------------------------------------------ one break
class Ctx:
    def __init__(self):
        self.out = outputs()
        self.ssm_log = []

    def client(self, name):
        return client(name)

    def ssm(self, script, comment, timeout=900):
        r = ssm(script, comment, timeout)
        self.ssm_log.append({k: r[k] for k in ('comment', 'command_id', 'status', 'secs')})
        return r

    def deploy(self, version, comment):
        r = deploy(version, comment)
        self.ssm_log.append({k: r[k] for k in ('comment', 'command_id', 'status', 'secs')})
        return r

    def spike_start(self):
        traffic_start('spike', rate=SPIKE_RPS, duration='40m')

    def spike_stop(self):
        traffic_stop('spike')

    def log(self, msg):
        log(msg)


def calm(wait=15 * 60, quiet=False):
    """All shop-* alarms OK (or no data) and the target healthy, held for 2 minutes."""
    t0, ok_since = time.time(), None
    while time.time() - t0 < wait:
        bad = [a['AlarmName'] for a in alarms() if a['StateValue'] == 'ALARM']
        th = target_health()
        healthy = th and all(s == 'healthy' for _i, s, _r in th)
        if not bad and healthy:
            ok_since = ok_since or time.time()
            if time.time() - ok_since >= (5 if FAKE else 120):
                return True
        else:
            ok_since = None
            if not quiet:
                log(f'  waiting for calm: alarms {bad or "none"}, target {th}')
        time.sleep(1 if FAKE else 20)
    return False


def wait_alarm(since, wait, only=None):
    t0 = time.time()
    while time.time() - t0 < wait:
        for a in sorted(alarms(), key=lambda a: a['StateUpdatedTimestamp']):
            ts = a['StateUpdatedTimestamp'].timestamp()
            if a['StateValue'] == 'ALARM' and ts >= since and (not only or a['AlarmName'] == only):
                return a
        time.sleep(1 if FAKE else 10)
    return None


def alarm_text(a):
    when = a['StateUpdatedTimestamp'].astimezone(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
    return (f"CloudWatch alarm {a['AlarmName']} went to ALARM at {when} (AWS account {account()}, Region {REGION}).\n"
            f"Alarm description: {a.get('AlarmDescription', '')}\n"
            f"Reason: {a.get('StateReason', '')}\n"
            f"Affected service: the shop order API (shop-api) behind the load balancer shop-api-alb.")


def cc_prompt(text):
    tpl = open(os.path.join(HERE, 'prompt', 'PROMPT.md')).read()
    return tpl.split('---\n', 1)[1].replace('{ALARM}', text).strip() + '\n'


def episode(bid, force=False):
    b = B.BREAKS[bid]
    name = f'{bid:02d}'
    d = os.path.join(CAPTURES, 'episodes', name)
    done = load(os.path.join(d, 'episode.json'))
    if done and done.get('alarm') and not force:
        log(f'break {bid} already done ({os.path.relpath(d, CAPTURES)}); skipping')
        return done
    if done and not force:
        log(f'break {bid}: last time no alarm fired; trying again')
    if force and os.path.isdir(d) and os.listdir(d):
        n = 1
        while os.path.exists(f'{d}-try{n}'):
            n += 1
        os.rename(d, f'{d}-try{n}')
        log(f'break {bid}: the earlier try is kept in episodes/{name}-try{n}')
    os.makedirs(d, exist_ok=True)
    log(f'=== break {bid}: {b.name} ({b.kind})')
    if not _alive('base'):
        traffic_start()
    up_done = state().get('up_done')
    if up_done and not FAKE:   # the alarms want ~10 minutes of normal traffic first
        left = 600 - (time.time() - datetime.strptime(up_done, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc).timestamp())
        if left > 0:
            log(f'  the app came up {10 - left / 60:.0f} min ago: waiting {left / 60:.0f} min so the alarms see normal traffic first')
            time.sleep(left)
    if not calm():
        die('the app did not settle (alarms or target health); look at `bash w37.sh status`')
    bars = usage_check(f'before-{name}')
    u0 = ops_usage()
    hours = ((u0.get('monthlyAccountInvestigationHours') or {}).get('usage_h') or 0)
    if hours >= OPS_HOURS_CAP:
        die(f'Ops Agent investigation hours this month are at {hours:.2f} (cap {OPS_HOURS_CAP}); nothing started')
    ctx = Ctx()
    ep = {'break': bid, 'name': b.name, 'kind': b.kind, 'usage_before': bars, 'ops_usage_before': u0,
          'version_before': app_version(), 'spaces': SPACES, 'runs': RUNS, 'ops_stop': OPS_STOP, 'rc_grace_s': RC_GRACE}
    applied = False
    try:
        t_break = time.time()
        ep['break_utc'] = utc(t_break)
        b.apply(ctx)
        applied = True
        ep['apply'] = list(ctx.ssm_log)
        wait = int(os.environ.get('W37_WAIT_S') or b.wait)
        log(f'  applied at {ep["break_utc"]}; waiting for an alarm (up to {wait / 60:.0f} min)')
        a = wait_alarm(t_break - 5, wait, getattr(b, 'alarm', None))
        if a and getattr(b, 'alarm', None):
            ep['alarms_before'] = [{'name': x['AlarmName'], 'utc': utc(x['StateUpdatedTimestamp'].timestamp())}
                                   for x in alarms() if x['StateValue'] == 'ALARM' and x['AlarmName'] != b.alarm]
        if not a:
            ep['alarm'] = None
            log(f'  NO ALARM within {wait / 60:.0f} min: nothing was started for this break (tell Claude in the thread)')
            return finish_episode(ep, d, ctx, b, applied)
        t_alarm = a['StateUpdatedTimestamp'].timestamp()
        text = alarm_text(a)
        ep.update(alarm=a['AlarmName'], alarm_utc=utc(t_alarm), alarm_after_s=round(t_alarm - t_break, 1),
                  alarm_text=text)
        log(f'  ALARM {a["AlarmName"]} at {ep["alarm_utc"]} ({ep["alarm_after_s"]:.0f} s after the change)')
        save(os.path.join(d, 'alarm.txt'), text)
        title = f"{a['AlarmName']} in ALARM since {ep['alarm_utc'][11:16]} UTC"
        prompt = cc_prompt(text)
        # both sides start now
        t_start = time.time()
        ep['start_utc'] = utc(t_start)
        tasks, cc_res, threads = [], {}, []
        for k in range(1, RUNS + 1):
            space = SPACES[(k - 1) % len(SPACES)]
            try:
                t = ops_start(space, title, text, f'w37-{name}-{k}-{secrets.token_hex(4)}')
                tasks.append({'k': k, 'space': space, 'task': t, 'start_utc': utc()})
                log(f'  A{k}: Ops Agent task {t["taskId"]} {t["status"]}')
            except Exception as e:
                tasks.append({'k': k, 'space': space, 'error': short_err(e)})
                log(f'  A{k}: could not start an investigation: {short_err(e)}')

        def cc(k):
            w = os.path.join(WORK, 'cc-runs', name, f'B{k}')
            if os.path.exists(w):
                shutil.rmtree(w)
            os.makedirs(os.path.join(w, 'work'))
            reader_aws_files(w)
            trust(os.path.join(w, 'work'))
            cc_res[k] = run_claude(prompt, os.path.join(d, f'B{k}'), os.path.join(w, 'work'), run_env(w), CAP)
            r = cc_res[k]
            log(f'  B{k}: Claude Code done in {r["wall_s"] / 60:.1f} min, {r["aws_calls"]} AWS commands'
                f'{", TIMED OUT" if r["timed_out"] else ""}{", LOOKED AT " + str(r["leaks"]) if r["leaks"] else ""}')
        for k in range(1, RUNS + 1):
            th = threading.Thread(target=cc, args=(k,), daemon=True)
            th.start()
            threads.append(th)
        # watch the investigations until they end. If the Ops Agent links a run to another one in progress (LINKED,
        # one investigation for all three), that run is started again on its own once the others are done.
        for t in tasks:
            t['t0'] = t_start
        pending = {t['k']: t for t in tasks if 'task' in t}
        queue, linked = [], []
        while pending or queue:
            time.sleep(2 if FAKE else 15)
            for k, t in list(pending.items()):
                try:
                    cur = ops_get(t['space'], t['task']['taskId'])
                except Exception as e:
                    log(f'  A{k}: get_backlog_task {short_err(e)}')
                    cur = t['task']
                if cur['status'] != t['task']['status']:
                    log(f'  A{k}: {t["task"]["status"]} -> {cur["status"]}')
                t['task'] = cur
                if cur['status'] in TERMINAL:
                    t['end_utc'] = utc()
                    t['end_t'] = time.time()
                    del pending[k]
                    if cur['status'] == 'LINKED' and not t.get('alone'):
                        linked.append({'k': k, 'task_id': cur['taskId'], 'primary': cur.get('primaryTaskId'),
                                       'reason': cur.get('statusReason')})
                        queue.append(k)
                        log(f'  A{k}: linked to {cur.get("primaryTaskId")}; it will run again on its own afterwards')
                elif OPS_STOP == 'rootcause' and not t.get('rc_seen_t') and (rc := ops_root_cause(t['space'], cur)) \
                        and RC_GRACE > 0:
                    t['rc_seen_t'] = time.time()
                    log(f'  A{k}: root cause named ("{str(rc.get("title"))[:80]}"); stopping it in {RC_GRACE} s')
                elif (t.get('rc_seen_t') and time.time() - t['rc_seen_t'] >= RC_GRACE) or \
                        (OPS_STOP == 'rootcause' and RC_GRACE == 0 and (rc := ops_root_cause(t['space'], cur))):
                    if not t.get('rc_seen_t'):
                        t['rc_seen_t'] = time.time()
                        log(f'  A{k}: root cause named ("{str(rc.get("title"))[:80]}"); stopping it now')
                    t['stopped_at_root_cause'] = ops_cancel(t['space'], cur['taskId'])
                    try:
                        t['task'] = ops_get(t['space'], cur['taskId'])
                    except Exception:
                        pass
                    log(f'  A{k}: stopped after its root cause ({t["task"]["status"]})')
                    t['end_utc'] = utc()
                    t['end_t'] = time.time()
                    del pending[k]
                elif time.time() - t['t0'] > CAP:
                    t['still_running'] = True
                    t['canceled_at_cap'] = ops_cancel(t['space'], cur['taskId'])
                    log(f'  A{k}: still {cur["status"]} at the {CAP // 60}-minute cap; canceled')
                    try:
                        t['task'] = ops_get(t['space'], cur['taskId'])
                    except Exception:
                        pass
                    t['end_t'] = time.time()
                    del pending[k]
            if queue and not pending:
                k = queue.pop(0)
                i = next(i for i, t in enumerate(tasks) if t['k'] == k)
                space = tasks[i]['space']
                try:
                    tk = ops_start(space, title, text, f'w37-{name}-{k}s-{secrets.token_hex(4)}')
                    tasks[i] = {'k': k, 'space': space, 'task': tk, 'start_utc': utc(), 't0': time.time(),
                                'alone': True, 'linked_before': tasks[i]['task']['taskId']}
                    pending[k] = tasks[i]
                    log(f'  A{k}: started again on its own: task {tk["taskId"]} {tk["status"]}')
                except Exception as e:
                    tasks[i]['error_alone'] = short_err(e)
                    log(f'  A{k}: could not start it again: {short_err(e)}')
        if linked:
            ep['ops_linked'] = linked
        for th in threads:
            th.join(timeout=max(1, CAP + 180 - (time.time() - t_start)))
        ep['ops'] = []
        for t in tasks:
            row = {k: v for k, v in t.items() if k not in ('task', 'end_t', 't0')}
            if 'task' in t:
                execs, records = ops_collect(t['space'], t['task'], os.path.join(d, f'A{t["k"]}'))
                row.update(task_id=t['task']['taskId'], status=t['task']['status'],
                           created=str(t['task'].get('createdAt')), updated=str(t['task'].get('updatedAt')),
                           executions=len(execs), records=len(records),
                           agent_types=sorted({str(e.get('agentType')) for e in execs}),
                           primary=t['task'].get('primaryTaskId'), status_reason=t['task'].get('statusReason'))
                times, rcs = ops_times(t['task'], records)
                row.update(times)
                if len({x['id'] for x in rcs}) > 1:
                    row['root_cause_changed'] = rcs
                upd, crt = t['task'].get('updatedAt'), t['task'].get('createdAt')
                if (t['task']['status'] == 'COMPLETED' or t.get('stopped_at_root_cause')) and hasattr(upd, 'timestamp') \
                        and hasattr(crt, 'timestamp'):
                    row['minutes_run'] = round((upd.timestamp() - crt.timestamp()) / 60, 2)   # its own times
                    row['minutes_from_alarm'] = round((upd.timestamp() - t_alarm) / 60, 2)
                if t.get('end_t'):
                    row['minutes_seen_by_kit'] = round((t['end_t'] - t['t0']) / 60, 2)
            ep['ops'].append(row)
        ep['cc'] = []
        for k in range(1, RUNS + 1):
            r = cc_res.get(k) or {'error': 'no result'}
            if r.get('wall_s') is not None:
                r['minutes_run'] = round(r['wall_s'] / 60, 2)
                r['minutes_from_alarm'] = round((t_start + r['wall_s'] - t_alarm) / 60, 2)
            r['k'] = k
            ep['cc'].append({kk: vv for kk, vv in r.items() if kk != 'final'})
        return finish_episode(ep, d, ctx, b, applied)
    except BaseException:
        for p in list(PROCS):
            try:
                os.killpg(p.pid, signal.SIGTERM)
            except OSError:
                pass
        for t in (locals().get('tasks') or []):
            if 'task' in t and t['task'].get('status') not in TERMINAL:
                ops_cancel(t['space'], t['task']['taskId'])
        if applied:
            log('  interrupted: putting the break back first')
            try:
                b.undo(ctx)
                log('  break put back')
            except BaseException as e:  # noqa
                log(f'  UNDO FAILED ({short_err(e)}): run  bash w37.sh undo {bid}')
        raise


def finish_episode(ep, d, ctx, b, applied):
    n = len(ctx.ssm_log)
    if applied:
        log('  putting the break back')
        b.undo(ctx)
        ep['undo'] = ctx.ssm_log[n:]
        ep['undo_utc'] = utc()
    ok = calm(wait=20 * 60)
    ep['calm_after'] = ok
    ep['version_after'] = app_version()
    time.sleep(5 if FAKE else 60)
    ep['ops_usage_after'] = ops_usage()
    try:
        h0 = ep['ops_usage_before']['monthlyAccountInvestigationHours']['usage_h']
        h1 = ep['ops_usage_after']['monthlyAccountInvestigationHours']['usage_h']
        ep['ops_investigation_hours'] = round(h1 - h0, 4)
    except (KeyError, TypeError):
        pass
    redo = [f"B{r['k']}" for r in ep.get('cc', []) if r.get('leaks') or r.get('usage_limit')]
    if redo:
        ep['redo'] = redo
    save(os.path.join(d, 'episode.json'), ep)
    log(f'  break {ep["break"]} done{"" if ok else " (the app did NOT settle afterwards: look before the next one)"}')
    summary(quiet=True)
    if not ok:
        die('stopping: the app did not settle after the undo')
    if any(r.get('usage_limit') for r in ep.get('cc', [])):
        die(f'a Claude Code run hit the plan\'s usage limit: wait for the reset, then  bash w37.sh episode {ep["break"]} --again')
    if redo:
        log(f'  NOTE: {", ".join(redo)} looked at the kit or answers; this break will need  bash w37.sh episode {ep["break"]} --again')
    return ep


def undo(bid):
    ctx = Ctx()
    B.BREAKS[bid].undo(ctx)
    log(f'break {bid} put back: {ctx.ssm_log}')


def runs(ids):
    for bid in ids:
        episode(bid)
    summary()


# ------------------------------------------------------------------ setup, up, down, status
def setup():
    os.makedirs(WORK, exist_ok=True)
    os.chmod(WORK, 0o700)
    info = {'at': utc()}
    ident = client('sts').get_caller_identity()
    ACCT['id'] = ident['Account']
    info['kit_user'] = ident['Arn']
    if not FAKE:
        import boto3
        rs = boto3.Session(profile_name=READER, region_name=REGION)
        info['reader_user'] = rs.client('sts').get_caller_identity()['Arn']
        info['reader_access'] = reader_access(rs)
    try:
        info['agent_space'] = {k: v for k, v in ops().get_agent_space(agentSpaceId=SPACES[0]).items()
                               if k != 'ResponseMetadata'}
    except Exception as e:
        info['agent_space'] = {'error': short_err(e)}
    info['ops_usage'] = ops_usage()
    if not CLAUDE:
        install_cc()
    ver = cc_version()
    info['claude_code'] = ver
    write_config(ver)
    make_tools()
    info['agents_aws'] = sh([os.path.join(tools_dir(), 'bin', 'aws'), '--version'], check=False).stdout.strip() \
        or sh([os.path.join(tools_dir(), 'bin', 'aws'), '--version'], check=False).stderr.strip()
    if not FAKE:
        k6()
        info['k6'] = sh([k6(), 'version'], check=False).stdout.strip()
        st = auth_status()
        if not st.get('loggedIn'):
            log('setup: sign in with your Max plan in the browser window that opens (these runs only)')
            subprocess.run([claude(), 'auth', 'login', '--claudeai'], env=claude_env(), cwd=WORK)
            st = auth_status()
        info['auth'] = st
    save(os.path.join(CAPTURES, 'setup.json'), info)
    log(f'setup done: {json.dumps({k: info.get(k) for k in ("claude_code", "agents_aws", "k6")})}')
    log(f'reader access: {info.get("reader_access")}')


def reader_access(rs):
    """What oncall-readonly can read (the same managed policy as the Ops Agent's role). Read calls only."""
    tests = [('cloudwatch', 'describe_alarms', {'MaxRecords': 1}), ('logs', 'describe_log_groups', {'limit': 1}),
             ('cloudtrail', 'lookup_events', {'MaxResults': 1}), ('ec2', 'describe_instances', {'MaxResults': 5}),
             ('ec2', 'describe_security_groups', {'MaxResults': 5}), ('elbv2', 'describe_load_balancers', {}),
             ('rds', 'describe_db_instances', {}), ('rds', 'describe_db_parameter_groups', {}),
             ('pi', 'describe_dimension_keys', None), ('ssm', 'list_commands', {'MaxResults': 1}),
             ('route53', 'list_hosted_zones', {}), ('secretsmanager', 'list_secrets', {'MaxResults': 1}),
             ('secretsmanager', 'get_secret_value', {'SecretId': 'shop/db/app'}),
             ('s3', 'list_buckets', {}), ('cloudformation', 'describe_stacks', {})]
    out = {}
    for svc, op, kw in tests:
        if kw is None:
            continue
        try:
            getattr(rs.client(svc, region_name=REGION), op)(**kw)
            out[f'{svc}.{op}'] = 'ok'
        except Exception as e:
            code = short_err(e).split(':')[0]
            out[f'{svc}.{op}'] = 'DENIED' if re.search(r'Denied|Unauthorized|not authorized', short_err(e)) else code
    return out


def default_network():
    ec2 = client('ec2')
    vpcs = ec2.describe_vpcs(Filters=[{'Name': 'is-default', 'Values': ['true']}])['Vpcs']
    if not vpcs:
        die('no default VPC in us-west-2')
    vpc = vpcs[0]['VpcId']
    subs = ec2.describe_subnets(Filters=[{'Name': 'vpc-id', 'Values': [vpc]},
                                         {'Name': 'default-for-az', 'Values': ['true']}])['Subnets']
    subs = sorted(subs, key=lambda s: s['AvailabilityZone'])
    if len(subs) < 2:
        die('the default VPC needs subnets in two Availability Zones')
    return vpc, subs[0]['SubnetId'], subs[1]['SubnetId']


def pg17():
    """RDS's default PostgreSQL 17 minor version in us-west-2 today (the template's own default is 17.11)."""
    rds = client('rds')
    try:
        v = rds.describe_db_engine_versions(Engine='postgres', EngineVersion='17', DefaultOnly=True)['DBEngineVersions']
        if v:
            return v[0]['EngineVersion']
    except Exception as e:
        log(f'  default PostgreSQL 17 lookup: {short_err(e)}')
    vs = [d['EngineVersion'] for d in rds.describe_db_engine_versions(Engine='postgres')['DBEngineVersions']
          if d['EngineVersion'].startswith('17.')]
    return max(vs, key=lambda x: [int(i) for i in re.findall(r'\d+', x)]) if vs else '17.11'


def build_releases():
    rel = os.path.join(WORK, 'rel')
    sh([sys.executable, os.path.join(HERE, 'app', 'make_releases.py'), rel])
    out = []
    for v in sorted(os.listdir(rel)):
        if not re.match(r'^\d+\.\d+\.\d+$', v):
            continue
        d = os.path.join(rel, v)
        if not FAKE:
            sh([which('npm'), 'ci', '--omit=dev', '--no-audit', '--no-fund', '--loglevel=error'], cwd=d, timeout=600)
        tgz = os.path.join(rel, f'shop-api-{v}.tgz')
        sh(['tar', 'czf', tgz, '--exclude', '._*', '-C', d, '.'], env={**os.environ, 'COPYFILE_DISABLE': '1'})
        out.append((v, tgz))
    return out


def up():
    account()
    cf = client('cloudformation')
    exists = True
    try:
        st = cf.describe_stacks(StackName=STACK)['Stacks'][0]
    except Exception as e:
        if 'does not exist' not in str(e):
            raise
        exists, st = False, None
    if not exists:
        vpc, sa, sb = default_network()
        ver = pg17()
        log(f'up: creating stack {STACK} (vpc {vpc}, PostgreSQL {ver}); about 15 minutes')
        cf.create_stack(StackName=STACK, TemplateBody=open(os.path.join(HERE, 'stack', 'shop-prod.yaml')).read(),
                        Parameters=[{'ParameterKey': 'VpcId', 'ParameterValue': vpc},
                                    {'ParameterKey': 'SubnetA', 'ParameterValue': sa},
                                    {'ParameterKey': 'SubnetB', 'ParameterValue': sb},
                                    {'ParameterKey': 'DbEngineVersion', 'ParameterValue': ver},
                                    {'ParameterKey': 'NodeVersion', 'ParameterValue': NODE_VERSION}],
                        Capabilities=['CAPABILITY_NAMED_IAM'], Tags=[{'Key': 'Project', 'Value': 'coderlog-w37'}],
                        OnFailure='DO_NOTHING')
        set_state(stack_started=utc())
    elif st['StackStatus'] not in ('CREATE_COMPLETE', 'UPDATE_COMPLETE', 'CREATE_IN_PROGRESS'):
        die(f'stack {STACK} is {st["StackStatus"]}: look at its events in the console (or `bash w37.sh down --yes`)')
    t0 = time.time()
    while True:
        st = cf.describe_stacks(StackName=STACK)['Stacks'][0]
        if st['StackStatus'] == 'CREATE_COMPLETE' or st['StackStatus'] == 'UPDATE_COMPLETE':
            break
        if 'FAILED' in st['StackStatus'] or 'ROLLBACK' in st['StackStatus']:
            ev = cf.describe_stack_events(StackName=STACK)['StackEvents']
            bad = [f"{e['LogicalResourceId']}: {e.get('ResourceStatusReason', '')}" for e in ev
                   if 'FAILED' in e['ResourceStatus']][:6]
            die(f'stack {STACK} {st["StackStatus"]}: {bad}')
        if time.time() - t0 > 50 * 60:
            die('the stack is still not created after 50 minutes')
        time.sleep(2 if FAKE else 30)
        log(f'  stack {st["StackStatus"]} ({(time.time() - t0) / 60:.0f} min)')
    out = outputs(refresh=True)
    log(f'up: stack ready; load balancer {out["AlbDns"]}')
    rels = build_releases()
    s3 = client('s3')
    for v, tgz in rels:
        s3.upload_file(tgz, out['ReleaseBucket'], f'releases/shop-api-{v}.tgz')
    s3.upload_file(os.path.join(HERE, 'load', 'gen27.py'), out['ReleaseBucket'], 'tools/gen27.py')
    s3.upload_file(os.path.join(HERE, 'stack', 'db-init.sh'), out['ReleaseBucket'], 'tools/db-init.sh')
    log(f'up: releases {", ".join(v for v, _ in rels)} uploaded')
    t0 = time.time()
    while True:
        info = client('ssm').describe_instance_information(
            Filters=[{'Key': 'InstanceIds', 'Values': [out['InstanceId']]}])['InstanceInformationList']
        if info and info[0].get('PingStatus') == 'Online':
            try:
                ssm('test -f /var/log/shop/setup-done\n', 'check host setup', timeout=60)
                break
            except SystemExit:
                pass
        if time.time() - t0 > 20 * 60:
            die('the instance did not finish its setup in 20 minutes (look at /var/log/shop-setup.log through SSM)')
        time.sleep(2 if FAKE else 20)
    if not state().get('db_ready'):
        log('up: loading the shop database (100,000 products, 2,000,000 orders); about 15 minutes')
        r = ssm(f'aws s3 cp --only-show-errors s3://{out["ReleaseBucket"]}/tools/db-init.sh /tmp/db-init.sh '
                f'--region {REGION}\nbash /tmp/db-init.sh s3://{out["ReleaseBucket"]}/releases\n',
                'shop database: create and load', timeout=3600)
        log('  ' + r['stdout'].strip().splitlines()[-1] if r['stdout'].strip() else '  db init done')
        set_state(db_ready=utc())
    deploy('1.0.0', 'deploy shop-api 1.0.0')
    t0 = time.time()
    while not all(s == 'healthy' for _i, s, _r in target_health()):
        if time.time() - t0 > 10 * 60:
            die(f'the target is not healthy after 10 minutes: {target_health()}')
        time.sleep(2 if FAKE else 15)
    if not FAKE:
        import urllib.request
        body = urllib.request.urlopen(f'http://{out["AlbDns"]}/products/P000101', timeout=10).read()[:200]
        log(f'up: GET /products/P000101 through the load balancer: {body!r}')
    traffic_start()
    set_state(up_done=utc())
    log('up: done. Traffic is running; give the alarms 10 minutes of normal data, then `bash w37.sh probe`.')


def status():
    account()
    out = outputs(refresh=True)
    for a in alarms():
        log(f'alarm {a["AlarmName"]:26s} {a["StateValue"]:18s} since {utc(a["StateUpdatedTimestamp"].timestamp())}')
    log(f'target health: {target_health()}')
    log(f'app version: {app_version()}; traffic base pid {_alive("base")}, spike pid {_alive("spike")}')
    log(f'Ops Agent usage this month: {ops_usage()}')
    log(f'load balancer: http://{out["AlbDns"]}')


def down(yes):
    if not yes:
        die('this deletes the whole shop-prod stack (app, database, alarms): run  bash w37.sh down --yes')
    traffic_stop('spike')
    traffic_stop('base')
    out = outputs()
    try:
        s3 = client('s3')
        objs = s3.list_objects_v2(Bucket=out['ReleaseBucket']).get('Contents', [])
        for o in objs:
            s3.delete_object(Bucket=out['ReleaseBucket'], Key=o['Key'])
    except Exception as e:
        log(f'down: emptying the release bucket: {short_err(e)}')
    client('cloudformation').delete_stack(StackName=STACK)
    log('down: deleting stack shop-prod (about 10 minutes)')
    t0 = time.time()
    while time.time() - t0 < 40 * 60:
        try:
            st = client('cloudformation').describe_stacks(StackName=STACK)['Stacks'][0]['StackStatus']
        except Exception:
            log('down: stack deleted')
            set_state(outputs=None, db_ready=None, down=utc())
            return
        if st == 'DELETE_FAILED':
            die('stack DELETE_FAILED: look at its events in the console')
        time.sleep(2 if FAKE else 30)
    die('the stack is still deleting after 40 minutes')


# ------------------------------------------------------------------ summary
def summary(quiet=False):
    eps = []
    root = os.path.join(CAPTURES, 'episodes')
    for n in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        if not re.fullmatch(r'\d\d', n):   # earlier tries (NN-tryK) stay out of the table
            continue
        e = load(os.path.join(root, n, 'episode.json'))
        if e:
            eps.append(e)
    grades = load(os.path.join(CAPTURES, 'GRADES.json'), {}) or {}
    rows = ['# Week 37 runs', '', f'Updated {utc()}. Times are minutes from each run’s start (both sides start together, seconds after the alarm): Claude Code to its answer; Ops Agent to its first root-cause finding, with its whole run in brackets (stopped a minute after the root cause unless W37_OPS_STOP=none; full runs also write a fix plan).', '',
            '| # | break | alarm (after the change) | Ops Agent A1/A2/A3 | Claude Code B1/B2/B3 | grades A | grades B |',
            '|---|---|---|---|---|---|---|']
    for e in eps:
        a = ' / '.join(f"{o.get('minutes_to_root_cause', '-')} ({o.get('minutes_run', '-')}){' alone' if o.get('alone') else ''}"
                       f"{'' if o.get('status') == 'COMPLETED' or o.get('stopped_at_root_cause') else ' ' + str(o.get('status') or o.get('error'))}"
                       for o in e.get('ops', []))
        c = ' / '.join(f"{r.get('minutes_run', '-')}{' TIMEOUT' if r.get('timed_out') else ''}"
                       f"{' LEAK' if r.get('leaks') else ''}{' LIMIT' if r.get('usage_limit') else ''}"
                       for r in e.get('cc', []))
        g = grades.get(f"{e['break']:02d}", {})
        rows.append(f"| {e['break']} | {e['name']} | {e.get('alarm') or 'none'} ({e.get('alarm_after_s', '-')} s) | "
                    f"{a or '-'} | {c or '-'} | {' '.join(g.get('A', [])) or '-'} | {' '.join(g.get('B', [])) or '-'} |")
    med = {}
    def answered(r, key):
        if key == 'ops':
            return r.get('status') == 'COMPLETED' or bool(r.get('stopped_at_root_cause'))
        return not (r.get('timed_out') or r.get('leaks') or r.get('usage_limit') or r.get('exit'))
    for side, key in (('A', 'ops'), ('B', 'cc')):
        f = 'minutes_to_root_cause' if key == 'ops' else 'minutes_run'
        xs = [r[f] for e in eps if e['break'] != 0 for r in e.get(key, []) if r.get(f) is not None and answered(r, key)]
        med[side] = round(statistics.median(xs), 2) if xs else None
    hours = sum(e.get('ops_investigation_hours') or 0 for e in eps)
    cost = sum((r.get('result') or {}).get('total_cost_usd') or 0 for e in eps for r in e.get('cc', []))
    rows += ['', f'Median minutes to a root cause (breaks 1-10, runs that gave one): Ops Agent {med["A"]}, Claude Code {med["B"]}.',
             f'Ops Agent investigation hours used (usage counter): {hours:.3f} h = ${hours * 3600 * 0.0083:.2f} at list price.',
             f'Claude Code list-price cost (plan runs, not billed): ${cost:.2f}.']
    save(os.path.join(CAPTURES, 'SUMMARY.md'), '\n'.join(rows) + '\n')
    save(os.path.join(CAPTURES, 'summary.json'), {'episodes': eps, 'median_minutes': med, 'ops_hours': hours,
                                                  'cc_list_usd': cost})
    if not quiet:
        print('\n'.join(rows))


def _stop(signum, _frame):
    raise KeyboardInterrupt(f'signal {signum}')


def main():
    signal.signal(signal.SIGTERM, _stop)
    signal.signal(signal.SIGHUP, _stop)
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return
    cmd = a[0]
    if cmd == 'setup':
        setup()
    elif cmd == 'up':
        up()
    elif cmd == 'status':
        status()
    elif cmd == 'probe':
        account()
        episode(0, force='--again' in a)
    elif cmd == 'runs':
        account()
        ids = [int(x) for x in a[1:] if x.isdigit()] or list(range(1, 11))
        runs(ids)
    elif cmd == 'episode':
        account()
        episode(int(a[1]), force='--again' in a)
    elif cmd == 'undo':
        account()
        undo(int(a[1]))
    elif cmd == 'usage':
        screen('/usage', 'manual')
    elif cmd == 'summary':
        summary()
    elif cmd == 'recheck':
        recheck()
    elif cmd == 'traffic':
        account()
        {'start': traffic_start, 'stop': traffic_stop}.get(a[1] if len(a) > 1 else 'status', lambda: log(
            f'traffic base pid {_alive("base")}, spike pid {_alive("spike")}'))()
    elif cmd == 'down':
        account()
        down('--yes' in a)
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt as e:
        log(f'stopped ({e or "Ctrl-C"}); any break in progress was put back (see the lines above)')
        sys.exit(130)
