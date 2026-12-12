#!/bin/bash
# db-init.sh RELEASES_URL: run once on the app instance (as root, by SSM). Creates database shop and role shop_app (its
# password is the one in secret shop/db/app), runs release 1.0.0's migration as shop_app, loads the week 27 "big" shop
# (100,000 products, 2,000,000 orders over a year, the same every time), ANALYZE. Safe to run again: it starts over.
set -euo pipefail
REL="$1"
REGION=us-west-2
sec() { aws secretsmanager get-secret-value --secret-id "$1" --region "$REGION" --query SecretString --output text; }
M=$(sec shop/db/master); A=$(sec shop/db/app)
HOST=$(jq -r .host <<<"$A"); DB=$(jq -r .dbname <<<"$A"); APPU=$(jq -r .username <<<"$A"); APPP=$(jq -r .password <<<"$A")
MU=$(jq -r .username <<<"$M"); MP=$(jq -r .password <<<"$M")
export PGCONNECT_TIMEOUT=10
MASTER="postgresql://$MU:$MP@$HOST:5432/postgres"
APPURL="postgresql://$APPU:$APPP@$HOST:5432/$DB"
for i in $(seq 1 60); do psql "$MASTER" -qtAc 'select 1' >/dev/null 2>&1 && break; sleep 5; done
systemctl stop shop-api 2>/dev/null || true
psql "$MASTER" -v ON_ERROR_STOP=1 -q <<SQL
DO \$\$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = '$APPU') THEN CREATE ROLE $APPU LOGIN; END IF;
END \$\$;
GRANT $APPU TO $MU;
DROP DATABASE IF EXISTS $DB WITH (FORCE);
ALTER ROLE $APPU PASSWORD '$APPP';
CREATE DATABASE $DB OWNER $APPU;
SQL
psql "postgresql://$MU:$MP@$HOST:5432/$DB" -v ON_ERROR_STOP=1 -qc 'CREATE EXTENSION IF NOT EXISTS pg_stat_statements'
W=/var/tmp/shop-init; rm -rf "$W"; mkdir -p "$W/app" "$W/seed"
aws s3 cp --only-show-errors "$REL/shop-api-1.0.0.tgz" "$W/app.tgz" --region "$REGION"
aws s3 cp --only-show-errors "${REL%/releases}/tools/gen27.py" "$W/gen27.py" --region "$REGION"
tar xzf "$W/app.tgz" -C "$W/app"
(cd "$W/app" && DATABASE_URL="$APPURL" /usr/local/bin/node src/migrate.js)
t0=$(date +%s)
python3 "$W/gen27.py" big "$W/seed" >/dev/null
t1=$(date +%s)
psql "$APPURL" -v ON_ERROR_STOP=1 -q <<SQL
\copy products (sku, name, category, price_cents, stock) FROM '$W/seed/products.csv' WITH (FORMAT csv, HEADER true)
\copy orders (id, customer_id, created_at, total_cents) FROM '$W/seed/orders.csv' WITH (FORMAT csv, HEADER true)
\copy order_lines (order_id, sku, qty, price_cents) FROM '$W/seed/order_lines.csv' WITH (FORMAT csv, HEADER true)
SELECT setval(pg_get_serial_sequence('orders', 'id'), (SELECT max(id) FROM orders));
ANALYZE;
SQL
t2=$(date +%s)
psql "$APPURL" -qtAc "select 'products ' || (select count(*) from products) || ', orders ' || (select count(*) from orders) || ', lines ' || (select count(*) from order_lines)"
rm -rf "$W"
echo "DB INIT OK generate $((t1-t0))s load $((t2-t1))s"
