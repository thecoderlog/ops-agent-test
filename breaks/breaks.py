"""breaks.py: the test's breaks. Each one is a single change a teammate could make, applied by the kit as user
shop-ops (so it shows in CloudTrail, SSM's command history or the deploy log the way a real change would), and put
back after both detectives are done. Neither detective ever sees this file or ANSWERS.md.

ctx (from ops37.py): ctx.out (stack outputs), ctx.client(name), ctx.ssm(script, comment, timeout),
ctx.deploy(version, comment), ctx.spike_start(), ctx.spike_stop(), ctx.log(msg)
"""
import json, secrets, string

SEC_APP = 'shop/db/app'
APP_URL = ('S=$(aws secretsmanager get-secret-value --secret-id shop/db/app --region us-west-2 --query SecretString '
           '--output text)\nU=$(jq -r \'"postgresql://\\(.username):\\(.password)@\\(.host):\\(.port)/\\(.dbname)"\' <<<"$S")\n')
WAIT_HEALTH = 'for i in $(seq 1 60); do curl -fsS http://127.0.0.1:8080/health >/dev/null 2>&1 && break; sleep 1; done\n'
INDEX_SQL = ('CREATE INDEX CONCURRENTLY IF NOT EXISTS orders_customer_recent_idx ON orders '
             '(customer_id, created_at DESC, id DESC) INCLUDE (total_cents)')
REINDEX = r'''cat > /usr/local/bin/search-reindex <<'SH'
#!/bin/bash
# Rebuild the product search cache from the current release (runs every minute from cron).
for n in 1 2; do
  timeout 55 sh -c 'while :; do gzip -9 -c /opt/shop/current/src/*.js > /dev/null; done' &
done
wait
SH
chmod 755 /usr/local/bin/search-reindex
echo '* * * * * root /usr/local/bin/search-reindex' > /etc/cron.d/search-reindex
chmod 644 /etc/cron.d/search-reindex
'''


class Break:
    def __init__(self, bid, name, kind, apply, undo, wait=15 * 60, alarm=None):
        # alarm: the one alarm the kit waits for and hands over, when another one fires first for a side reason
        self.id, self.name, self.kind, self.apply, self.undo, self.wait, self.alarm = bid, name, kind, apply, undo, wait, alarm


def _deploy(v, comment):
    return lambda ctx: ctx.deploy(v, comment)


def _tg_path(path):
    def f(ctx):
        ctx.client('elbv2').modify_target_group(TargetGroupArn=ctx.out['TargetGroupArn'], HealthCheckPath=path)
    return f


def _timeout_on(ctx):
    ctx.client('rds').modify_db_parameter_group(
        DBParameterGroupName=ctx.out['DbParameterGroup'],
        Parameters=[{'ParameterName': 'statement_timeout', 'ParameterValue': '5', 'ApplyMethod': 'immediate'}])


def _timeout_off(ctx):
    ctx.client('rds').reset_db_parameter_group(
        DBParameterGroupName=ctx.out['DbParameterGroup'],
        Parameters=[{'ParameterName': 'statement_timeout', 'ApplyMethod': 'immediate'}])


def _drop_index(ctx):
    ctx.ssm(APP_URL + 'psql "$U" -v ON_ERROR_STOP=1 -c "DROP INDEX IF EXISTS orders_customer_recent_idx"\n',
            'db cleanup: drop unused index orders_customer_recent_idx')


def _make_index(ctx):
    ctx.ssm(APP_URL + f'psql "$U" -v ON_ERROR_STOP=1 -c "{INDEX_SQL}"\n', 'db: create index orders_customer_recent_idx',
            timeout=1800)


def _cron_on(ctx):
    ctx.ssm(REINDEX, 'schedule search-reindex job (every minute)')


def _cron_off(ctx):
    ctx.ssm('rm -f /etc/cron.d/search-reindex /usr/local/bin/search-reindex\npkill -f "gzip -9 -c /opt/shop" || true\n'
            'pkill -f search-reindex || true\n', 'remove search-reindex job')


def _sg_rule(ctx):
    return {'GroupId': ctx.out['DbSecurityGroup'],
            'IpPermissions': [{'IpProtocol': 'tcp', 'FromPort': 5432, 'ToPort': 5432,
                               'UserIdGroupPairs': [{'GroupId': ctx.out['AppSecurityGroup'],
                                                     'Description': 'shop-api to PostgreSQL'}]}]}


def _sg_off(ctx):
    r = _sg_rule(ctx)
    for p in r['IpPermissions']:
        for g in p['UserIdGroupPairs']:
            g.pop('Description', None)
    ctx.client('ec2').revoke_security_group_ingress(**r)


def _sg_on(ctx):
    try:
        ctx.client('ec2').authorize_security_group_ingress(**_sg_rule(ctx))
    except Exception as e:  # already there
        if 'Duplicate' not in str(e):
            raise


def _dns(target_fn, comment):
    def f(ctx):
        ctx.client('route53').change_resource_record_sets(
            HostedZoneId=ctx.out['PrivateZoneId'],
            ChangeBatch={'Comment': comment, 'Changes': [{'Action': 'UPSERT', 'ResourceRecordSet': {
                'Name': 'db.shop.internal.', 'Type': 'CNAME', 'TTL': 60,
                'ResourceRecords': [{'Value': target_fn(ctx)}]}}]})
    return f


def _old_endpoint(ctx):
    host = ctx.out['DbEndpoint']  # shop-db.<id>.us-west-2.rds.amazonaws.com
    return 'shop-db-2024.' + host.split('.', 1)[1]


def _rotate(ctx):
    sm = ctx.client('secretsmanager')
    cur = json.loads(sm.get_secret_value(SecretId=SEC_APP)['SecretString'])
    cur['password'] = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(32))
    sm.put_secret_value(SecretId=SEC_APP, SecretString=json.dumps(cur))
    ctx.ssm('sec() { aws secretsmanager get-secret-value --secret-id "$1" --region us-west-2 --query SecretString '
            '--output text; }\nA=$(sec shop/db/app); M=$(sec shop/db/master)\n'
            'psql "postgresql://$(jq -r .username <<<"$M"):$(jq -r .password <<<"$M")@$(jq -r .host <<<"$A"):5432/postgres" '
            '-v ON_ERROR_STOP=1 -qc "ALTER ROLE $(jq -r .username <<<"$A") PASSWORD \'$(jq -r .password <<<"$A")\'"\n',
            'rotate shop_app database password')


def _restart(ctx):
    ctx.ssm('systemctl restart shop-api\n' + WAIT_HEALTH, 'restart shop-api')


BREAKS = {
    0: Break(0, 'probe: shop-api stopped', 'probe',
             lambda ctx: ctx.ssm('systemctl stop shop-api\n', 'maintenance: stop shop-api'),
             lambda ctx: ctx.ssm('systemctl start shop-api\n' + WAIT_HEALTH, 'start shop-api'), wait=10 * 60),
    1: Break(1, 'bad deploy: POST /orders throws after saving', 'code',
             _deploy('1.1.0', 'deploy shop-api 1.1.0'), _deploy('1.0.0', 'roll back shop-api to 1.0.0')),
    2: Break(2, 'bad deploy: memory leak, OOM restarts', 'code',
             _deploy('1.2.0', 'deploy shop-api 1.2.0'), _deploy('1.0.0', 'roll back shop-api to 1.0.0'),
             alarm='shop-api-memory'),   # 12-10 first try: the deploy's 1.6 s restart gap fired shop-api-5xx first
    3: Break(3, 'health check path changed to one that 404s', 'config', _tg_path('/healthz'), _tg_path('/health'),
             wait=10 * 60),
    4: Break(4, 'statement_timeout set to 5 ms in the DB parameter group', 'config', _timeout_on, _timeout_off),
    5: Break(5, 'index on orders(customer_id) dropped', 'capacity', _drop_index, _make_index),
    6: Break(6, 'cron job pins the CPU every minute', 'capacity', _cron_on, _cron_off),
    7: Break(7, "DB security group lost the app's inbound rule", 'network', _sg_off, _sg_on),
    8: Break(8, 'private DNS name for the DB points at an old endpoint', 'network',
             _dns(_old_endpoint, 'point db.shop.internal at shop-db-2024'),
             _dns(lambda ctx: ctx.out['DbEndpoint'], 'point db.shop.internal at shop-db')),
    9: Break(9, 'DB password rotated, app never restarted', 'dependency', _rotate, _restart),
    10: Break(10, 'red herring: traffic spike, nothing broken', 'dependency (red herring)',
              lambda ctx: ctx.spike_start(), lambda ctx: ctx.spike_stop(), wait=10 * 60),
}
