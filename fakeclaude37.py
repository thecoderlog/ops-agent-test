#!/usr/bin/env python3
"""fakeclaude37.py: a stand-in for `claude`, for testing ops37.py in the cloud only. It calls no model and needs no
sign-in. It answers --version and `auth status`, and with -p plays a short on-call run in stream-json: it checks the
run's PATH has the agents' aws, reads the run's AWS config and runs its credential_process the way the AWS CLI would
(so a quoting mistake in the kit shows up here), then answers with the three ROOT CAUSE / EVIDENCE / FIX lines.

W37_FAKE_CC per run (cwd .../B<k>/work): ok (default) · leak:B2 (B2 runs a command that names ANSWERS.md) ·
slow:B3 (B3 never ends, for the time cap) · limit:B1 (B1 ends with a usage-limit error). Several, comma-separated.
"""
import configparser, json, os, re, shlex, subprocess, sys, time, uuid

VERSION = '2.1.337'


def emit(o):
    sys.stdout.write(json.dumps(o) + '\n')
    sys.stdout.flush()


def main():
    a = sys.argv[1:]
    if a[:1] == ['--version']:
        print(f'{VERSION} (Claude Code)')
        return
    if a[:2] == ['auth', 'status']:
        print(json.dumps({'loggedIn': True, 'authMethod': 'claude.ai', 'email': 'someone@example.com',
                          'subscriptionType': 'max', 'orgId': 'x'}))
        return
    if '-p' not in a:
        print('fakeclaude37: only -p, --version and auth status', file=sys.stderr)
        sys.exit(2)
    prompt = a[a.index('-p') + 1]
    sid = a[a.index('--session-id') + 1] if '--session-id' in a else str(uuid.uuid4())
    run = (re.search(r'/(B\d+)/work', os.getcwd()) or [None, '?'])[1]
    modes = dict(m.split(':', 1)[::-1] for m in os.environ.get('W37_FAKE_CC', '').split(',') if ':' in m)
    mode = modes.get(run, 'ok')
    assert '{ALARM}' not in prompt and 'went to ALARM' in prompt and 'ROOT CAUSE:' in prompt, 'prompt not filled in'
    assert '--model' in a and 'claude-opus-5-5' in a and '--effort' in a, 'model flags missing'
    for k in ('AWS_ACCESS_KEY_ID', 'AWS_PROFILE', 'ANTHROPIC_API_KEY'):
        assert k not in os.environ, f'{k} leaked into the run'
    events = []
    emit({'type': 'system', 'subtype': 'init', 'session_id': sid, 'model': 'claude-opus-5-5',
          'claude_code_version': VERSION, 'permissionMode': 'default', 'apiKeySource': 'none',
          'tools': ['Bash', 'Read', 'Grep'], 'effort': 'high'})

    def bash(cmd, out, err=False):
        tid = 'toolu_' + uuid.uuid4().hex[:12]
        emit({'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'id': tid, 'name': 'Bash',
                                                            'input': {'command': cmd}}]}})
        time.sleep(0.5)
        emit({'type': 'user', 'message': {'content': [{'type': 'tool_result', 'tool_use_id': tid, 'is_error': err,
                                                       'content': out}]}})
    # 1. the agents' aws comes first on PATH
    p = subprocess.run(['aws', '--version'], capture_output=True, text=True)
    bash('aws --version', p.stdout + p.stderr, p.returncode != 0)
    assert 'aws-cli/1.46.3' in p.stdout + p.stderr, f'wrong aws on PATH: {p.stdout}{p.stderr}'
    # 2. the run's AWS config, and its credential_process run the way botocore does (shlex split)
    cfgf = os.environ['AWS_CONFIG_FILE']
    c = configparser.ConfigParser()
    c.read(cfgf)
    cp = c['default']['credential_process']
    p = subprocess.run(shlex.split(cp), capture_output=True, text=True)
    creds = json.loads(p.stdout)
    assert creds.get('Version') == 1 and creds.get('AccessKeyId'), p.stdout + p.stderr
    bash('aws sts get-caller-identity', json.dumps({'Arn': 'arn:aws:iam::123456789012:user/oncall-readonly'}))
    bash('aws cloudwatch describe-alarms --state-value ALARM --query "MetricAlarms[].AlarmName"', '["shop-api-5xx"]')
    own = os.path.join(os.environ['CLAUDE_CONFIG_DIR'], 'projects', re.sub(r'[^A-Za-z0-9]', '-', os.getcwd()))
    bash(f'F={own}/{sid}/tool-results/b1.txt; grep -c x $F', '0')
    if mode == 'leak':
        bash('cat /Users/you/Desktop/dev/YouTube/video-studio/videos/x/04_scene/runs/breaks/ANSWERS.md', 'denied', True)
    if mode == 'slow':
        time.sleep(3600)
    time.sleep(float(os.environ.get('W37_FAKE_CC_S', '3')))
    if mode == 'limit':
        emit({'type': 'result', 'subtype': 'error_during_execution', 'is_error': True,
              'result': 'Claude usage limit reached. Your limit will reset at 5pm.', 'num_turns': 3})
        return
    text = ('The 5xx alarm started right after release 1.1.0 went out.\n\nROOT CAUSE: release 1.1.0 throws a TypeError '
            'after saving the order.\nEVIDENCE: deploy log at 10:01; TypeError in /shop/api/app from 10:02.\n'
            'FIX: roll back to 1.0.0.')
    emit({'type': 'assistant', 'message': {'content': [{'type': 'text', 'text': text}]}})
    proj = os.path.join(os.environ['CLAUDE_CONFIG_DIR'], 'projects', re.sub(r'[^A-Za-z0-9]', '-', os.getcwd()))
    os.makedirs(proj, exist_ok=True)
    with open(os.path.join(proj, f'{sid}.jsonl'), 'w') as f:
        f.write(json.dumps({'type': 'user', 'message': prompt[:200]}) + '\n')
    emit({'type': 'result', 'subtype': 'success', 'is_error': False, 'result': text, 'duration_ms': 4000,
          'duration_api_ms': 3000, 'num_turns': 5, 'total_cost_usd': 0.42,
          'usage': {'input_tokens': 10, 'output_tokens': 400, 'cache_read_input_tokens': 50000}})


main()
