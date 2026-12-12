#!/bin/bash
# w37.sh: week 37's kit (AWS Ops Agent vs Claude Code, 10 breaks on a real shop app). See ops37.py for every step.
#   bash w37.sh venv          .venv for the kit's own Python: boto3 1.44.22 (the first with the Ops Agent API) + certifi
#   bash w37.sh setup         Claude Code for these runs, the agents' AWS CLI, both AWS profiles checked, Max sign-in
#   bash w37.sh up            the shop-prod stack, releases, database, traffic (~35 min, creates things on AWS)
#   bash w37.sh status | probe | runs [ids] | undo <id> | usage | summary | traffic start|stop|status | down --yes
# AWS keys live only in ~/.config/coderlog/w37/ (never in ~/.aws, never printed). k6 from Homebrew: brew install k6
cd "$(dirname "$0")" || exit 1
PY=.venv/bin/python
case "$1" in
  venv)
    [ -x "$PY" ] || python3 -m venv .venv || exit 1
    "$PY" -m pip install -q --upgrade pip >/dev/null
    "$PY" -m pip install -q "boto3==1.44.22" certifi && \
      "$PY" -c "import boto3; boto3.Session().get_available_services().index('devops-agent'); print('venv ok, boto3', boto3.__version__, 'with devops-agent')"
    ;;
  "")
    [ -x "$PY" ] && exec "$PY" ops37.py || exec python3 ops37.py
    ;;
  *)
    [ -x "$PY" ] || bash "$0" venv || exit 1
    export SSL_CERT_FILE="$("$PY" -c 'import certifi; print(certifi.where())')"
    if command -v caffeinate >/dev/null; then exec caffeinate -i "$PY" ops37.py "$@"; fi
    exec "$PY" ops37.py "$@"
    ;;
esac
