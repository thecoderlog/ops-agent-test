#!/usr/bin/env python3
"""keys-from-csv.py: turn the IAM console's access-key downloads (shop-ops_accessKeys.csv,
oncall-readonly_accessKeys.csv) into profiles shop-ops and oncall-readonly in ~/.config/coderlog/w37/ (credentials +
config, folder 700, files 600), then move each CSV in there too. Prints no secret: only the key id's last 4 characters.

  python3 keys-from-csv.py                 (looks for both CSVs in ~/Downloads)
  python3 keys-from-csv.py <csv> [<csv>]   (the user name is read from the file name: <user>_accessKeys.csv)
"""
import configparser, csv, glob, os, shutil, sys

D = os.path.expanduser('~/.config/coderlog/w37')
USERS = ('shop-ops', 'oncall-readonly')


def write(path, text):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w') as f:
        f.write(text)
    os.chmod(path, 0o600)


def main():
    srcs = sys.argv[1:] or [p for u in USERS for p in sorted(glob.glob(os.path.expanduser(f'~/Downloads/{u}_accessKeys*.csv')))[-1:]]
    if not srcs:
        sys.exit('no shop-ops_accessKeys.csv or oncall-readonly_accessKeys.csv in ~/Downloads')
    os.makedirs(D, mode=0o700, exist_ok=True)
    os.chmod(D, 0o700)
    cred, conf = configparser.RawConfigParser(), configparser.RawConfigParser()
    cred.read(os.path.join(D, 'credentials'))
    conf.read(os.path.join(D, 'config'))
    for src in srcs:
        user = next((u for u in USERS if os.path.basename(src).startswith(u + '_')), None)
        if not user:
            sys.exit(f'{src}: the file name should start with shop-ops_ or oncall-readonly_')
        with open(src, newline='', encoding='utf-8-sig') as f:
            row = next(csv.DictReader(f))
        row = {k.strip().lower(): (v or '').strip() for k, v in row.items() if k}
        kid, secret = row.get('access key id', ''), row.get('secret access key', '')
        if not kid.startswith('AKIA') or len(secret) < 30:
            sys.exit(f'{src} does not look like an access-key CSV (columns: {", ".join(row)})')
        if not cred.has_section(user):
            cred.add_section(user)
        cred.set(user, 'aws_access_key_id', kid)
        cred.set(user, 'aws_secret_access_key', secret)
        sec = f'profile {user}'
        if not conf.has_section(sec):
            conf.add_section(sec)
        conf.set(sec, 'region', 'us-west-2')
        conf.set(sec, 'output', 'json')
        dest = os.path.join(D, os.path.basename(src))
        shutil.move(src, dest)
        os.chmod(dest, 0o600)
        print(f'saved profile {user} (key id ...{kid[-4:]}) in {D}; the CSV moved there too')
    for name, cp in (('credentials', cred), ('config', conf)):
        from io import StringIO
        buf = StringIO()
        cp.write(buf)
        write(os.path.join(D, name), buf.getvalue())


if __name__ == '__main__':
    main()
