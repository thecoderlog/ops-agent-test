#!/usr/bin/env python3
"""check-profiles.py: both week 37 AWS profiles answer, as the right users. Prints user names only (no account id,
no keys). Run with the kit's venv: .venv/bin/python iam/check-profiles.py"""
import os, sys
D = os.path.expanduser('~/.config/coderlog/w37')
os.environ['AWS_CONFIG_FILE'] = os.path.join(D, 'config')
os.environ['AWS_SHARED_CREDENTIALS_FILE'] = os.path.join(D, 'credentials')
for k in ('AWS_PROFILE', 'AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY', 'AWS_SESSION_TOKEN'):
    os.environ.pop(k, None)
import boto3  # noqa: E402
ok = True
for p in ('shop-ops', 'oncall-readonly'):
    try:
        arn = boto3.Session(profile_name=p, region_name='us-west-2').client('sts').get_caller_identity()['Arn']
        user = arn.split('/')[-1]
        print(f'{p}: signs in as user {user}' + ('' if user == p else '  <-- WRONG USER'))
        ok &= user == p
    except Exception as e:
        print(f'{p}: FAILED {type(e).__name__}: {str(e)[:200]}')
        ok = False
print('PROFILES OK' if ok else 'PROFILES NOT OK')
sys.exit(0 if ok else 1)
