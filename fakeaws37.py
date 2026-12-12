#!/usr/bin/env python3
"""fakeaws37.py: a stand-in AWS for testing ops37.py in the cloud only (W37_FAKE=1). Nothing here talks to AWS.

Every call is checked against botocore's real request shapes when botocore is installed (so a wrong parameter name in
ops37.py or breaks.py fails here the way it would on AWS), then played against a small world kept in
$W37_WORK/fake-aws.json: one stack, an app with a version, a set of faults the breaks switch on and off, alarms that
fire a few seconds after a fault, and Ops Agent tasks that end after a few seconds.

Knobs (env): W37_FAKE_ALARM_S (3) seconds from a fault to the alarm · W37_FAKE_NOALARM=<fault> a fault that fires
nothing · W37_FAKE_OPS=ok|linked|hang · W37_FAKE_OPS_S (8) seconds an investigation takes · W37_FAKE_HOURS (1.0)
investigation hours already used this month · W37_FAKE_SSM_FAIL=<text> SSM scripts containing it fail.
"""
import json, os, threading, time, uuid
from datetime import datetime, timezone

WORK = os.environ.get('W37_WORK', '/tmp/w37')
PATH = os.path.join(WORK, 'fake-aws.json')
ALARMS = ['shop-api-5xx', 'shop-api-latency-p95', 'shop-api-unhealthy-hosts', 'shop-api-memory', 'shop-api-cpu',
          'shop-db-cpu']
ACCOUNT = '123456789012'
_lock = threading.Lock()


class FakeError(Exception):
    def __init__(self, code, msg):
        super().__init__(f'An error occurred ({code}): {msg}')
        self.response = {'Error': {'Code': code, 'Message': msg}}


def dt(t):
    return datetime.fromtimestamp(t, timezone.utc)


def env_f(k, d):
    return float(os.environ.get(k, d))


class World:
    def load(self):
        try:
            return json.load(open(PATH))
        except (OSError, ValueError):
            return {'stack': None, 'version': None, 'faults': {}, 'tasks': {}, 'objects': [], 'commands': {},
                    'secret': {'username': 'shop_app', 'password': 'p' * 32, 'host': 'db.shop.internal', 'port': 5432,
                               'dbname': 'shop'}, 'calls': []}

    def save(self, w):
        os.makedirs(os.path.dirname(PATH), exist_ok=True)
        tmp = PATH + '.tmp'
        json.dump(w, open(tmp, 'w'), indent=1)
        os.replace(tmp, PATH)


W = World()


def faults(w):
    f = dict(w['faults'])
    spike = os.path.join(WORK, 'state', 'k6-spike.pid')
    if os.path.exists(spike):
        f['spike'] = os.path.getmtime(spike)
    return f


def stack_status(w):
    s = w['stack']
    if not s:
        return None
    age = time.time() - s['t']
    if s['state'] == 'deleting':
        return None if age > 2 else 'DELETE_IN_PROGRESS'
    return 'CREATE_COMPLETE' if age > 3 else 'CREATE_IN_PROGRESS'


OUTPUTS = {'AlbDns': 'shop-api-alb-1234567890.us-west-2.elb.amazonaws.com', 'InstanceId': 'i-0fake0000000000001',
           'TargetGroupArn': f'arn:aws:elasticloadbalancing:us-west-2:{ACCOUNT}:targetgroup/shop-api-tg/0123456789abcdef',
           'ReleaseBucket': f'shop-releases-{ACCOUNT}-us-west-2',
           'DbEndpoint': 'shop-db.cabc123xyz.us-west-2.rds.amazonaws.com', 'DbSecurityGroup': 'sg-0db00000000000001',
           'AppSecurityGroup': 'sg-0a000000000000001', 'PrivateZoneId': 'Z0FAKEZONE0001',
           'DbParameterGroup': 'shop-pg17'}


def ssm_effects(w, script):
    now = time.time()
    if 'deploy.sh' in script:
        v = script.split('deploy.sh', 1)[1].split()[0]
        w['version'] = v
        if v == '1.0.0':
            w['faults'].pop('release', None)
        else:
            w['faults']['release'] = now
    if 'DROP INDEX' in script:
        w['faults']['index'] = now
    if 'CREATE INDEX' in script:
        w['faults'].pop('index', None)
    if "> /etc/cron.d/search-reindex" in script:
        w['faults']['cron'] = now
    if 'rm -f /etc/cron.d/search-reindex' in script:
        w['faults'].pop('cron', None)
    if 'systemctl stop shop-api' in script:
        w['faults']['stopped'] = now
    if 'systemctl start shop-api' in script:
        w['faults'].pop('stopped', None)
    if 'systemctl restart shop-api' in script:
        w['faults'].pop('secret', None)
    if 'ALTER ROLE' in script:
        w['faults']['secret'] = now


def task_view(w, t):
    age = time.time() - t['t']
    mode = os.environ.get('W37_FAKE_OPS', 'ok')
    status = 'PENDING_START' if age < 3 else 'IN_PROGRESS'
    if mode != 'hang' and age >= env_f('W37_FAKE_OPS_S', 8):
        status = 'COMPLETED'
    out = {'agentSpaceId': t['space'], 'taskId': t['id'], 'executionId': t['id'] + '-x1', 'title': t['title'],
           'description': t['description'], 'taskType': 'INVESTIGATION', 'priority': t['priority'], 'status': status,
           'createdAt': dt(t['t']), 'updatedAt': dt(min(time.time(), t['t'] + env_f('W37_FAKE_OPS_S', 8))),
           'version': 1, 'hasLinkedTasks': False}
    if t.get('canceled'):
        out.update(status='CANCELED', updatedAt=dt(t['canceled']))
    elif mode == 'linked' and t.get('primary'):
        out.update(status='LINKED', primaryTaskId=t['primary'], statusReason='Linked to an investigation in progress')
    return out


class Client:
    def __init__(self, name):
        self.name = name
        self._model = None
        try:
            import botocore.session
            from botocore import xform_name
            m = botocore.session.get_session().get_service_model(name)
            self._model = m
            self._ops = {xform_name(op): op for op in m.operation_names}
        except Exception:
            self._ops = None

    def __getattr__(self, op):
        if op.startswith('_') or op.startswith('h_'):
            raise AttributeError(op)
        h = getattr(self, f'h_{op}', None)
        if h is None:
            raise NotImplementedError(f'fakeaws37: {self.name}.{op} is not faked')

        def call(*a, **kw):
            if self._ops is not None and op in self._ops:
                from botocore.validate import ParamValidator
                r = ParamValidator().validate(kw, self._model.operation_model(self._ops[op]).input_shape)
                if r.has_errors():
                    raise AssertionError(f'fakeaws37: bad parameters for {self.name}.{op}: {r.generate_report()}')
            elif self._ops is not None and op not in ('upload_file',):
                raise AssertionError(f'fakeaws37: {self.name} has no operation {op}')
            with _lock:
                w = W.load()
                w['calls'].append(f'{self.name}.{op}')
                out = h(w, *a, **kw)
                W.save(w)
            return out
        return call

    # sts
    def h_get_caller_identity(self, w):
        return {'Account': ACCOUNT, 'Arn': f'arn:aws:iam::{ACCOUNT}:user/shop-ops', 'UserId': 'AIDAFAKE'}

    # cloudformation
    def h_describe_stacks(self, w, StackName):
        st = stack_status(w)
        if not st:
            raise FakeError('ValidationError', f'Stack with id {StackName} does not exist')
        return {'Stacks': [{'StackName': StackName, 'StackStatus': st,
                            'Outputs': [{'OutputKey': k, 'OutputValue': v} for k, v in OUTPUTS.items()]
                            if st == 'CREATE_COMPLETE' else []}]}

    def h_create_stack(self, w, **kw):
        assert 'CAPABILITY_NAMED_IAM' in kw['Capabilities']
        assert len(kw['TemplateBody']) > 1000
        w['stack'] = {'t': time.time(), 'state': 'creating', 'params': {p['ParameterKey']: p['ParameterValue']
                                                                        for p in kw['Parameters']}}
        return {'StackId': 'arn:fake'}

    def h_describe_stack_events(self, w, StackName):
        return {'StackEvents': []}

    def h_delete_stack(self, w, StackName):
        w['stack'] = {'t': time.time(), 'state': 'deleting'}

    # ec2
    def h_describe_vpcs(self, w, Filters):
        return {'Vpcs': [{'VpcId': 'vpc-0fake', 'IsDefault': True}]}

    def h_describe_subnets(self, w, Filters):
        return {'Subnets': [{'SubnetId': f'subnet-0{z}', 'AvailabilityZone': f'us-west-2{z}'} for z in 'cab']}

    def h_revoke_security_group_ingress(self, w, **kw):
        assert kw['GroupId'] == OUTPUTS['DbSecurityGroup']
        w['faults']['sg'] = time.time()
        return {'Return': True}

    def h_authorize_security_group_ingress(self, w, **kw):
        if 'sg' not in w['faults']:
            raise FakeError('InvalidPermission.Duplicate', 'the specified rule already exists')
        w['faults'].pop('sg')
        return {'Return': True}

    # rds
    def h_describe_db_engine_versions(self, w, **kw):
        return {'DBEngineVersions': [{'EngineVersion': '17.11'}] if kw.get('DefaultOnly') else
                [{'EngineVersion': v} for v in ('17.9', '17.11', '17.10')]}

    def h_modify_db_parameter_group(self, w, **kw):
        w['faults']['pg'] = time.time()
        return {'DBParameterGroupName': kw['DBParameterGroupName']}

    def h_reset_db_parameter_group(self, w, **kw):
        w['faults'].pop('pg', None)
        return {'DBParameterGroupName': kw['DBParameterGroupName']}

    # s3
    def h_upload_file(self, w, filename, bucket, key):
        assert bucket == OUTPUTS['ReleaseBucket'], f'wrong bucket {bucket}'
        assert os.path.getsize(filename) > 0, filename
        w['objects'] = sorted(set(w['objects']) | {key})

    def h_list_objects_v2(self, w, Bucket):
        return {'Contents': [{'Key': k} for k in w['objects']]}

    def h_delete_object(self, w, Bucket, Key):
        w['objects'] = [k for k in w['objects'] if k != Key]

    # ssm
    def h_send_command(self, w, **kw):
        script = '\n'.join(kw['Parameters']['commands'])
        cid = str(uuid.uuid4())
        bad = os.environ.get('W37_FAKE_SSM_FAIL')
        status = 'Failed' if bad and bad in script else 'Success'
        out = 'ok'
        if 'readlink' in script:
            out = w.get('version') or '1.0.0'
        elif 'db-init.sh' in script:
            out = 'products 100000\norders 2000000\nDB INIT OK'
        if status == 'Success':
            ssm_effects(w, script)
        w['commands'][cid] = {'status': status, 'out': out, 'comment': kw.get('Comment')}
        return {'Command': {'CommandId': cid}}

    def h_get_command_invocation(self, w, CommandId, InstanceId):
        c = w['commands'][CommandId]
        return {'Status': c['status'], 'StandardOutputContent': c['out'] + '\n',
                'StandardErrorContent': '' if c['status'] == 'Success' else 'fake failure'}

    def h_describe_instance_information(self, w, Filters):
        return {'InstanceInformationList': [{'InstanceId': OUTPUTS['InstanceId'], 'PingStatus': 'Online'}]}

    # cloudwatch
    def h_describe_alarms(self, w, **kw):
        f = faults(w)
        quiet = os.environ.get('W37_FAKE_NOALARM')
        live = {k: v for k, v in f.items() if k != quiet}
        delay = env_f('W37_FAKE_ALARM_S', 3)
        first = min(live.values()) if live else None
        out = []
        base = (w['stack'] or {}).get('t', time.time() - 600)
        for n in ALARMS:
            firing = n == 'shop-api-5xx' and first is not None and time.time() - first >= delay
            if n == 'shop-api-memory':
                rel = live.get('release')
                firing = w.get('version') == '1.2.0' and rel is not None and time.time() - rel >= 2 * delay
                out.append({'AlarmName': n, 'AlarmDescription': 'memory (fake)', 'StateValue': 'ALARM' if firing else 'OK',
                            'StateReason': 'mem_used_percent 86', 'StateUpdatedTimestamp': dt(rel + 2 * delay if firing else base)})
                continue
            out.append({'AlarmName': n, 'AlarmDescription': f'{n} (fake)', 'StateValue': 'ALARM' if firing else 'OK',
                        'StateReason': 'Threshold Crossed: 1 datapoint [42.0] was greater than the threshold (10.0).'
                        if firing else 'ok', 'StateUpdatedTimestamp': dt(first + delay if firing else base)})
        return {'MetricAlarms': out}

    # elbv2
    def h_describe_target_health(self, w, TargetGroupArn):
        assert TargetGroupArn == OUTPUTS['TargetGroupArn'], f'wrong target group ARN {TargetGroupArn}'
        f = faults(w)
        bad = 'tg' in f or 'stopped' in f
        return {'TargetHealthDescriptions': [{'Target': {'Id': OUTPUTS['InstanceId'], 'Port': 8080},
                                              'TargetHealth': {'State': 'unhealthy' if bad else 'healthy',
                                                               'Reason': 'Target.ResponseCodeMismatch' if bad else ''}}]}

    def h_modify_target_group(self, w, TargetGroupArn, HealthCheckPath):
        assert TargetGroupArn == OUTPUTS['TargetGroupArn'], f'wrong target group ARN {TargetGroupArn}'
        if HealthCheckPath == '/health':
            w['faults'].pop('tg', None)
        else:
            w['faults']['tg'] = time.time()
        return {}

    # route53
    def h_change_resource_record_sets(self, w, HostedZoneId, ChangeBatch):
        v = ChangeBatch['Changes'][0]['ResourceRecordSet']['ResourceRecords'][0]['Value']
        if 'shop-db-2024' in v:
            w['faults']['dns'] = time.time()
        else:
            assert v == OUTPUTS['DbEndpoint'], v
            w['faults'].pop('dns', None)
        return {'ChangeInfo': {'Id': 'c1', 'Status': 'PENDING'}}

    # secretsmanager
    def h_get_secret_value(self, w, SecretId):
        return {'SecretString': json.dumps(w['secret'])}

    def h_put_secret_value(self, w, SecretId, SecretString):
        w['secret'] = json.loads(SecretString)
        return {}

    # devops-agent (the Ops Agent)
    def h_get_account_usage(self, w):
        used = env_f('W37_FAKE_HOURS', 1.0)
        for t in w['tasks'].values():
            if t.get('primary') and os.environ.get('W37_FAKE_OPS') == 'linked':
                continue
            end = time.time() if os.environ.get('W37_FAKE_OPS') == 'hang' else min(time.time(), t['t'] + env_f(
                'W37_FAKE_OPS_S', 8))
            used += (end - t['t']) / 3600
        return {'monthlyAccountInvestigationHours': {'limit': 20, 'usage': used},
                'monthlyAccountSystemLearningHours': {'limit': 20, 'usage': 0.5},
                'usagePeriodStartTime': dt(time.time() - 86400), 'usagePeriodEndTime': dt(time.time() + 86400 * 20)}

    def h_get_agent_space(self, w, agentSpaceId):
        return {'agentSpace': {'agentSpaceId': agentSpaceId, 'name': 'ops37'}}

    def h_create_backlog_task(self, w, **kw):
        tid = str(uuid.uuid4())
        recent = [t for t in w['tasks'].values() if time.time() - t['t'] < 5 and not t.get('primary')]
        w['tasks'][tid] = {'id': tid, 't': time.time(), 'space': kw['agentSpaceId'], 'title': kw['title'],
                           'description': kw['description'], 'priority': kw['priority'],
                           'primary': recent[0]['id'] if recent else None}
        return {'task': task_view(w, w['tasks'][tid])}

    def h_update_backlog_task(self, w, agentSpaceId, taskId, taskStatus=None, clientToken=None):
        w['tasks'][taskId]['canceled'] = time.time()
        return {'task': task_view(w, w['tasks'][taskId])}

    def h_get_backlog_task(self, w, agentSpaceId, taskId):
        return {'task': task_view(w, w['tasks'][taskId])}

    def h_list_executions(self, w, agentSpaceId, taskId, limit=None, nextToken=None):
        t = w['tasks'][taskId]
        mk = lambda n, kind: {'agentSpaceId': agentSpaceId, 'executionId': f'{taskId}-x{n}', 'agentType': kind,
                              'executionStatus': 'COMPLETED', 'createdAt': dt(t['t']), 'updatedAt': dt(t['t'] + 5)}
        if nextToken:
            return {'executions': [mk(2, 'INVESTIGATION')]}
        return {'executions': [mk(1, 'FAST')], 'nextToken': 'p2'}

    def h_list_journal_records(self, w, agentSpaceId, executionId, limit=None, order=None, nextToken=None,
                               recordType=None):
        tid = executionId.rsplit('-x', 1)[0]
        t0 = w['tasks'][tid]['t'] if tid in w['tasks'] else time.time() - 60
        rec = lambda i, kind, content, dt_s: {'agentSpaceId': agentSpaceId, 'executionId': executionId,
                                              'recordId': f'{executionId}-r{i}', 'recordType': kind, 'content': content,
                                              'createdAt': dt(t0 + dt_s)}
        rc_s = env_f('W37_FAKE_RC_S', 2.5)
        allr = [rec(1, 'message', {'role': 'user', 'content': [{'text': 'TITLE: x'}]}, 0.5),
                rec(2, 'observation', {'type': 'observation', 'title': 'TypeError in logs'}, 1.5),
                rec(3, 'finding', {'type': 'finding', 'id': 'rc-1', 'title': 'Release 1.1.0 throws after saving',
                                   'finding_type': 'root_cause'}, rc_s),
                rec(4, 'finding', {'type': 'finding', 'id': 'hyp-db', 'title': 'Database down', 'finding_type': 'hypothesis',
                                   'resolution': 'ruled_out', 'resolution_reason': 'RDS ok'}, rc_s + 0.1),
                rec(5, 'investigation_summary_md', '# Investigation Summary\n\n### Root Cause: Release 1.1.0', 5),
                rec(6, 'mitigation_summary_md', '# Mitigation Summary\n\nRoll back to 1.0.0', 6)]
        end = w['tasks'][tid].get('canceled') if tid in w['tasks'] else None
        allr = [r for r in allr if r['createdAt'].timestamp() <= min(time.time(), end or time.time())]
        if recordType:
            return {'records': [r for r in allr if r['recordType'] == recordType]}
        if nextToken:
            return {'records': allr[2:]}
        return {'records': allr[:2], 'nextToken': 'r2'} if len(allr) > 2 else {'records': allr}


class Session:
    def client(self, name, **_kw):
        return Client(name)


def session():
    return Session()
