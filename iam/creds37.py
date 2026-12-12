#!/usr/bin/env python3
"""creds37.py: credential_process for a profile kept in ~/.config/coderlog/w37/credentials, so a key is never
copied into a run folder.   credential_process = <python> creds37.py <credentials file> <profile>"""
import configparser, json, os, sys

path = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else '~/.config/coderlog/w37/credentials')
profile = sys.argv[2] if len(sys.argv) > 2 else 'oncall-readonly'
c = configparser.RawConfigParser()
if not c.read(path) or not c.has_section(profile):
    sys.exit(f'creds37: no profile {profile} in {path}')
s = c[profile]
out = {'Version': 1, 'AccessKeyId': s.get('aws_access_key_id', '').strip(),
       'SecretAccessKey': s.get('aws_secret_access_key', '').strip()}
if not out['AccessKeyId'] or not out['SecretAccessKey']:
    sys.exit(f'creds37: profile {profile} in {path} has no key')
print(json.dumps(out))
