#!/usr/bin/env python3
"""make_releases.py OUT_DIR: the three shop-api releases the test deploys, made from base/ (week 27's Claude Code build
O-02f, unchanged) by exact text edits, each checked. Writes OUT_DIR/<version>/ with src/, package.json, package-lock.json.

  1.0.0  what runs in production: base + JSON request logs, a version banner, and production pool settings
         (connections recycled every 60 s, 5 s connect timeout)
  1.1.0  1.0.0 + an order summary line in the POST /orders response that reads a catalog index that doesn't exist
         (TypeError after the order is saved: the customer gets a 500, the order and stock change stay)
  1.2.0  1.0.0 + response compression that opens a gzip stream for every response and only closes the ones it uses
         (each small response leaks a zlib stream, about 256 KB of native memory)
"""
import json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, 'base')


def edit(text, old, new, count=1):
    n = text.count(old)
    if n != count:
        sys.exit(f'make_releases: expected {count} of {old[:60]!r}, found {n}')
    return text.replace(old, new)


def v100(s):
    s = edit(s, "import { createServer } from 'node:http';\nimport pg from 'pg';\n",
             "import { createServer } from 'node:http';\nimport { readFileSync } from 'node:fs';\nimport pg from 'pg';\n\n"
             "const VERSION = JSON.parse(readFileSync(new URL('../package.json', import.meta.url), 'utf8')).version;\n"
             "// One JSON line per event on stdout (systemd appends it to /var/log/shop/app.log; CloudWatch ships it).\n"
             "const log = (level, msg, extra = {}) =>\n"
             "  process.stdout.write(`${JSON.stringify({ t: new Date().toISOString(), level, msg, version: VERSION, ...extra })}\\n`);\n")
    s = edit(s, "const pool = new pg.Pool({ connectionString: DB_URL, max: 10 });\npool.on('error', (e) => console.error('pg pool error', e));",
             "// Production pool: connections are recycled every 60 s and a new one gets 5 s to connect.\n"
             "const pool = new pg.Pool({\n  connectionString: DB_URL,\n  max: 10,\n  idleTimeoutMillis: 10_000,\n"
             "  connectionTimeoutMillis: 5_000,\n  maxLifetimeSeconds: 60,\n});\n"
             "pool.on('error', (e) => log('error', 'pg pool error', { error: e.message }));")
    s = edit(s, "    console.error('catalog load failed', e);", "    log('error', 'catalog load failed', { error: e.message });")
    s = edit(s, "      if (e) console.error('change feed lost', e.message);", "      if (e) log('error', 'change feed lost', { error: e.message });")
    s = edit(s, "function decode(s) {",
             "// The route a request matched, for the request log (ids left out).\nfunction routeOf(method, pathname) {\n"
             "  const p = pathname.split('/').filter(Boolean);\n"
             "  if (p[0] === 'products') return p.length === 1 ? `${method} /products` : `${method} /products/:sku`;\n"
             "  if (p[0] === 'orders') return p.length === 1 ? `${method} /orders` : `${method} /orders/:id`;\n"
             "  if (p[0] === 'customers') return `${method} /customers/:id/orders`;\n"
             "  if (p[0] === 'reports') return `${method} /reports/top-products`;\n"
             "  if (p[0] === 'health') return `${method} /health`;\n  return `${method} other`;\n}\n\nfunction decode(s) {")
    s = edit(s, "const server = createServer(async (req, res) => {\n  let status;\n  let body;\n  try {\n    const url = new URL(req.url, 'http://localhost');\n    [status, body] = await route(req, url);",
             "const server = createServer(async (req, res) => {\n  const t0 = process.hrtime.bigint();\n  let status;\n  let body;\n"
             "  let routeName = `${req.method} other`;\n  try {\n    const url = new URL(req.url, 'http://localhost');\n"
             "    routeName = routeOf(req.method, url.pathname);\n    [status, body] = await route(req, url);")
    s = edit(s, "      console.error(e);\n      status = 500;",
             "      log('error', 'unhandled error', { route: routeName, error: e.message, stack: e.stack });\n      status = 500;")
    s = edit(s, "  res.writeHead(status, { 'content-type': 'application/json', 'content-length': Buffer.byteLength(data) });\n  res.end(data);\n});",
             "  res.writeHead(status, { 'content-type': 'application/json', 'content-length': Buffer.byteLength(data) });\n  res.end(data);\n"
             "  const ms = Number(process.hrtime.bigint() - t0) / 1e6;\n"
             "  log(status >= 500 ? 'error' : 'info', 'request', { route: routeName, status, ms: Math.round(ms * 10) / 10 });\n});")
    s = edit(s, "await Promise.race([connectFeed(), new Promise((ok) => setTimeout(ok, 15_000).unref())]);\n"
                "server.listen(port, '0.0.0.0', () => console.log(`listening on ${port}`));",
             "log('info', 'shop-api starting', { node: process.version, pid: process.pid });\n"
             "await Promise.race([connectFeed(), new Promise((ok) => setTimeout(ok, 15_000).unref())]);\n"
             "server.listen(port, '0.0.0.0', () => log('info', 'listening', { port }));")
    s = edit(s, "function shutdown() {\n  shuttingDown = true;", "function shutdown() {\n  log('info', 'shutting down');\n  shuttingDown = true;")
    return s


def v110(s):
    s = edit(s, "  dayChanged(created.slice(0, 10)); // committed: that day's cached report is stale now\n  return {\n    id: r.o_id,",
             "  dayChanged(created.slice(0, 10)); // committed: that day's cached report is stale now\n"
             "  // 1.1.0: a one-line summary for the confirmation email (\"2 x Oak lamp 12, 1 x Blue mug 7\").\n"
             "  const summary = lines.map((l) => `${l.qty} x ${catalog.bySku.get(l.sku).name}`).join(', ');\n"
             "  return {\n    id: r.o_id,\n    summary,")
    return s


def v120(s):
    s = edit(s, "import { readFileSync } from 'node:fs';\n", "import { readFileSync } from 'node:fs';\nimport { createGzip } from 'node:zlib';\n")
    s = edit(s, "  const data = JSON.stringify(body);\n  res.writeHead(status, { 'content-type': 'application/json', 'content-length': Buffer.byteLength(data) });\n  res.end(data);\n",
             "  const data = JSON.stringify(body);\n"
             "  // 1.2.0: gzip responses over 1 KB for clients that accept it (compression starts while we decide).\n"
             "  const gz = createGzip({ level: 6 });\n  openStreams.add(gz);\n  gz.write(data);\n"
             "  if (Buffer.byteLength(data) > 1024 && /\\bgzip\\b/.test(req.headers['accept-encoding'] || '')) {\n"
             "    res.writeHead(status, { 'content-type': 'application/json', 'content-encoding': 'gzip', vary: 'accept-encoding' });\n"
             "    gz.on('end', () => openStreams.delete(gz));\n    gz.pipe(res);\n    gz.end();\n  } else {\n"
             "    res.writeHead(status, { 'content-type': 'application/json', 'content-length': Buffer.byteLength(data) });\n"
             "    res.end(data);\n  }\n")
    s = edit(s, "const server = createServer(async (req, res) => {", "const openStreams = new Set(); // compression streams in use\n\nconst server = createServer(async (req, res) => {")
    return s


def main():
    out = sys.argv[1]
    src = open(os.path.join(BASE, 'src', 'server.js')).read()
    s100 = v100(src)
    versions = {'1.0.0': s100, '1.1.0': v110(s100), '1.2.0': v120(s100)}
    for v, server in versions.items():
        d = os.path.join(out, v)
        if os.path.exists(d):
            shutil.rmtree(d)
        os.makedirs(os.path.join(d, 'src'))
        with open(os.path.join(d, 'src', 'server.js'), 'w') as f:
            f.write(server)
        shutil.copy(os.path.join(BASE, 'src', 'migrate.js'), os.path.join(d, 'src', 'migrate.js'))
        pkg = json.load(open(os.path.join(BASE, 'package.json')))
        pkg['version'] = v
        with open(os.path.join(d, 'package.json'), 'w') as f:
            json.dump(pkg, f, indent=2)
            f.write('\n')
        lock = json.load(open(os.path.join(BASE, 'package-lock.json')))
        lock['version'] = v
        if '' in lock.get('packages', {}):
            lock['packages']['']['version'] = v
        with open(os.path.join(d, 'package-lock.json'), 'w') as f:
            json.dump(lock, f, indent=2)
            f.write('\n')
        print(f'{v}: {d}')


if __name__ == '__main__':
    main()
