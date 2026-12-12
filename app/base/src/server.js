import { createServer } from 'node:http';
import pg from 'pg';

// bigint (int8) -> JS number; ids and sums here stay well inside 2^53.
pg.types.setTypeParser(20, (v) => Number(v));

const DB_URL = process.env.DATABASE_URL;
const pool = new pg.Pool({ connectionString: DB_URL, max: 10 });
pool.on('error', (e) => console.error('pg pool error', e));

// A prepared (named) statement: parsed and planned once per connection.
const q = (name, text, values) => pool.query({ name, text, values });

// Byte-by-byte string order, like COLLATE "C".
const cmpC = (a, b) => Buffer.compare(Buffer.from(a), Buffer.from(b));

// ---------------------------------------------------------------------------------------------------------
// Caches. The server keeps the product catalog (sku, name, category: the API never changes these) and the
// results of daily reports in memory. Orders placed through this server update the report cache directly;
// any other change to the tables arrives as a notification on channel shop_changes (triggers in
// src/migrate.js). The caches are used only while that notification connection is up.

let feed = null; // the connected, listening client, or null

let catalog = null; // { all: entries sorted by name, sku (COLLATE "C"), byCategory: Map } or null
let catalogGen = 0;
const searchCache = new Map(); // JSON [category or null, lowercased q] -> matching entries, in catalog order
const SEARCH_CACHE_MAX = 500;

const reports = new Map(); // date -> top 50 items
const REPORTS_MAX = 5000;
const dayVersion = new Map(); // date -> count of changes seen for that day
let reportEpoch = 0; // bumped when all cached reports are dropped
const reportsInFlight = new Map();
const REPORT_TOP = 50;

function dropCatalog() {
  catalog = null;
  catalogGen++;
  searchCache.clear();
}

function dropReports() {
  reportEpoch++;
  reports.clear();
  dayVersion.clear();
}

function dayChanged(date) {
  dayVersion.set(date, (dayVersion.get(date) || 0) + 1);
  reports.delete(date);
}

function onChange(payload) {
  if (payload === 'products') {
    // names feed the reports too
    dropCatalog();
    dropReports();
    loadCatalog();
  } else if (payload.startsWith('days:')) {
    for (const d of payload.slice(5).split(',')) dayChanged(d);
  } else {
    dropReports();
  }
}

async function loadCatalog() {
  const gen = catalogGen;
  try {
    const { rows } = await pool.query(
      'SELECT sku, name, category FROM products ORDER BY name COLLATE "C", sku COLLATE "C"',
    );
    if (gen !== catalogGen || !feed) return; // changed while loading; a newer load is on its way
    const all = rows.map((r) => ({ sku: r.sku, name: r.name, lname: r.name.toLowerCase(), category: r.category }));
    const byCategory = new Map();
    for (const e of all) {
      let list = byCategory.get(e.category);
      if (!list) byCategory.set(e.category, (list = []));
      list.push(e);
    }
    catalog = { all, byCategory };
  } catch (e) {
    console.error('catalog load failed', e);
    if (gen === catalogGen && feed) setTimeout(() => gen === catalogGen && feed && loadCatalog(), 1000);
  }
}

function connectFeed() {
  return new Promise((ready) => {
    const c = new pg.Client({ connectionString: DB_URL });
    let dead = false;
    const die = (e) => {
      if (dead) return;
      dead = true;
      if (e) console.error('change feed lost', e.message);
      if (feed === c) feed = null;
      dropCatalog();
      dropReports();
      c.end().catch(() => {});
      if (!shuttingDown) setTimeout(connectFeed, 1000).unref();
      ready();
    };
    c.on('error', die);
    c.on('end', () => die());
    c.on('notification', (m) => onChange(m.payload || ''));
    c.connect()
      .then(() => c.query('LISTEN shop_changes'))
      .then(async () => {
        if (dead) return;
        // Listen first, then load: a change after the load's snapshot is still heard.
        dropCatalog();
        dropReports();
        feed = c;
        await loadCatalog();
        ready();
      }, die);
  });
}

class HttpError extends Error {
  constructor(status, error, extra = {}) {
    super(error);
    this.status = status;
    this.body = { error, ...extra };
  }
}
const badRequest = () => new HttpError(400, 'bad_request');
const notFound = (extra) => new HttpError(404, 'not_found', extra);

const isInt = (v) => typeof v === 'number' && Number.isInteger(v);
const INT4_MAX = 2147483647;

// A query parameter that must be a whole number in [min, max]; returns def when absent.
function intParam(params, name, min, max, def) {
  const all = params.getAll(name);
  if (all.length === 0) return def;
  if (all.length > 1) throw badRequest();
  const s = all[0];
  if (!/^\d{1,10}$/.test(s)) throw badRequest();
  const n = Number(s);
  if (n < min || n > max) throw badRequest();
  return n;
}

function strParam(params, name) {
  const all = params.getAll(name);
  if (all.length === 0) return undefined;
  if (all.length > 1) throw badRequest();
  return all[0];
}

// A path id that must be a whole number; one too large to exist is simply not found.
function pathId(s, max) {
  if (!/^\d+$/.test(s)) throw badRequest();
  const n = Number(s);
  if (s.length > 19 || n > max) throw notFound();
  return n;
}

const productView = (r) => ({ sku: r.sku, name: r.name, category: r.category, price_cents: r.price_cents, stock: r.stock });

async function readJson(req) {
  const chunks = [];
  let size = 0;
  for await (const c of req) {
    size += c.length;
    if (size > 1_000_000) throw badRequest();
    chunks.push(c);
  }
  try {
    return JSON.parse(Buffer.concat(chunks).toString('utf8'));
  } catch {
    throw badRequest();
  }
}

async function getProduct(sku) {
  const { rows } = await q('product', 'SELECT sku, name, category, price_cents, stock FROM products WHERE sku = $1', [sku]);
  if (!rows.length) throw notFound();
  return productView(rows[0]);
}

async function searchProducts(params) {
  const text = strParam(params, 'q');
  const category = strParam(params, 'category');
  const limit = intParam(params, 'limit', 1, 100, 20);
  const offset = intParam(params, 'offset', 0, INT4_MAX, 0);
  if (catalog) return searchCatalog(catalog, text, category, limit, offset);
  return searchSql(text, category, limit, offset);
}

function catalogMatches(cat, text, category) {
  const list = category === undefined ? cat.all : cat.byCategory.get(category) || [];
  if (text === undefined || text === '') return list;
  const needle = text.toLowerCase();
  const key = JSON.stringify([category ?? null, needle]);
  let hit = searchCache.get(key);
  if (hit) {
    searchCache.delete(key); // keep recently used keys at the end
  } else {
    hit = list.filter((e) => e.lname.includes(needle));
    if (searchCache.size >= SEARCH_CACHE_MAX) searchCache.delete(searchCache.keys().next().value);
  }
  searchCache.set(key, hit);
  return hit;
}

// Find the page in memory, then read those products (current price and stock) from the database.
async function searchCatalog(cat, text, category, limit, offset) {
  const matches = catalogMatches(cat, text, category);
  const page = matches.slice(offset, offset + limit);
  if (!page.length) return { total: matches.length, items: [] };
  const { rows } = await q(
    'products_by_sku',
    'SELECT sku, name, category, price_cents, stock FROM products WHERE sku = ANY($1::text[])',
    [page.map((e) => e.sku)],
  );
  const bySku = new Map(rows.map((r) => [r.sku, r]));
  const items = [];
  for (const e of page) {
    const r = bySku.get(e.sku);
    if (r) items.push(productView(r));
  }
  return { total: matches.length, items };
}

// Used while the catalog isn't loaded (startup, or right after a change made outside the API).
async function searchSql(text, category, limit, offset) {
  const where = [];
  const vals = [];
  if (text !== undefined && text !== '') {
    vals.push(text);
    where.push(`strpos(lower(name), lower($${vals.length})) > 0`);
  }
  if (category !== undefined) {
    vals.push(category);
    where.push(`category = $${vals.length}`);
  }
  const w = where.length ? `WHERE ${where.join(' AND ')}` : '';
  const filterVals = [...vals];
  vals.push(limit, offset);
  const { rows } = await pool.query(
    `SELECT sku, name, category, price_cents, stock, count(*) OVER () AS total
       FROM products ${w}
      ORDER BY name COLLATE "C", sku COLLATE "C"
      LIMIT $${vals.length - 1} OFFSET $${vals.length}`,
    vals,
  );
  let total;
  if (rows.length) total = rows[0].total;
  else if (offset === 0) total = 0;
  else total = (await pool.query(`SELECT count(*)::int AS n FROM products ${w}`, filterVals)).rows[0].n;
  return { total, items: rows.map(productView) };
}

async function loadOrder(id) {
  const { rows } = await q(
    'order',
    `SELECT o.id, o.customer_id, o.created_at, o.total_cents, l.sku, l.qty, l.price_cents
       FROM orders o LEFT JOIN order_lines l ON l.order_id = o.id
      WHERE o.id = $1
      ORDER BY l.sku COLLATE "C"`,
    [id],
  );
  if (!rows.length) return null;
  const r = rows[0];
  return {
    id: r.id,
    customer_id: r.customer_id,
    created_at: r.created_at.toISOString(),
    total_cents: r.total_cents,
    lines: r.sku === null ? [] : rows.map((x) => ({ sku: x.sku, qty: x.qty, price_cents: x.price_cents })),
  };
}

function validateOrder(body) {
  if (!body || typeof body !== 'object' || Array.isArray(body)) throw badRequest();
  const { customer_id, lines } = body;
  if (!isInt(customer_id) || customer_id < 1 || customer_id > INT4_MAX) throw badRequest();
  if (!Array.isArray(lines) || lines.length < 1 || lines.length > 10) throw badRequest();
  const seen = new Set();
  for (const l of lines) {
    if (!l || typeof l !== 'object' || Array.isArray(l)) throw badRequest();
    if (typeof l.sku !== 'string' || l.sku === '') throw badRequest();
    if (!isInt(l.qty) || l.qty < 1 || l.qty > 20) throw badRequest();
    if (seen.has(l.sku)) throw badRequest();
    seen.add(l.sku);
  }
  return { customer_id, lines: lines.map((l) => ({ sku: l.sku, qty: l.qty })) };
}

async function placeOrder(body) {
  const { customer_id, lines } = validateOrder(body);
  const skus = lines.map((l) => l.sku);
  const qtys = lines.map((l) => l.qty);
  // One statement, so one transaction and one round trip: see shop_place_order in src/migrate.js.
  const { rows } = await q(
    'place_order',
    'SELECT * FROM shop_place_order($1::int, $2::text[], $3::int[])',
    [customer_id, skus, qtys],
  );
  const r = rows[0];
  if (r.o_error === 'not_found') throw notFound({ sku: r.o_sku });
  if (r.o_error === 'out_of_stock') throw new HttpError(409, 'out_of_stock', { sku: r.o_sku });
  if (r.o_error) throw badRequest();
  const created = r.o_created.toISOString();
  dayChanged(created.slice(0, 10)); // committed: that day's cached report is stale now
  return {
    id: r.o_id,
    customer_id,
    created_at: created,
    total_cents: r.o_total,
    lines: lines
      .map((l, i) => ({ sku: l.sku, qty: l.qty, price_cents: r.o_prices[i] }))
      .sort((a, b) => cmpC(a.sku, b.sku)),
  };
}

async function getOrder(idStr) {
  const id = pathId(idStr, Number.MAX_SAFE_INTEGER);
  const order = await loadOrder(id);
  if (!order) throw notFound();
  return order;
}

async function customerOrders(idStr, params) {
  const id = pathId(idStr, INT4_MAX);
  const limit = intParam(params, 'limit', 1, 50, 10);
  const { rows } = await q(
    'customer_orders',
    `SELECT id, created_at, total_cents FROM orders WHERE customer_id = $1
      ORDER BY created_at DESC, id DESC LIMIT $2`,
    [id, limit],
  );
  return { items: rows.map((r) => ({ id: r.id, created_at: r.created_at.toISOString(), total_cents: r.total_cents })) };
}

async function topProducts(params) {
  const date = strParam(params, 'date');
  if (date === undefined || !/^\d{4}-\d{2}-\d{2}$/.test(date)) throw badRequest();
  const start = new Date(`${date}T00:00:00.000Z`);
  if (Number.isNaN(start.getTime()) || start.toISOString().slice(0, 10) !== date) throw badRequest();
  const limit = intParam(params, 'limit', 1, 50, 10);
  const items = await dailyTop(date, start);
  return { date, items: items.slice(0, limit) };
}

// The top REPORT_TOP sellers of a day, from the cache when it can be trusted.
function dailyTop(date, start) {
  const cached = feed && reports.get(date);
  if (cached) return cached;
  const version = dayVersion.get(date) || 0;
  const key = `${reportEpoch}/${version}/${date}`;
  let p = reportsInFlight.get(key);
  if (!p) {
    const epoch = reportEpoch;
    const f = feed;
    p = computeDailyTop(start)
      .then((items) => {
        // Keep it only if nothing about that day changed while it ran.
        if (f && f === feed && epoch === reportEpoch && (dayVersion.get(date) || 0) === version) {
          if (reports.size >= REPORTS_MAX) reports.delete(reports.keys().next().value);
          reports.set(date, items);
        }
        return items;
      })
      .finally(() => reportsInFlight.delete(key));
    reportsInFlight.set(key, p);
  }
  return p;
}

async function computeDailyTop(start) {
  const end = new Date(start.getTime() + 86_400_000);
  const { rows } = await q(
    'daily_top',
    `SELECT t.sku, p.name, t.units, t.revenue_cents
       FROM (SELECT l.sku, sum(l.qty)::bigint AS units, sum(l.qty::bigint * l.price_cents)::bigint AS revenue_cents
               FROM orders o
               JOIN order_lines l ON l.order_id = o.id
              WHERE o.created_at >= $1 AND o.created_at < $2
              GROUP BY l.sku
              ORDER BY units DESC, l.sku COLLATE "C"
              LIMIT $3) t
       JOIN products p ON p.sku = t.sku
      ORDER BY t.units DESC, t.sku COLLATE "C"`,
    [start.toISOString(), end.toISOString(), REPORT_TOP],
  );
  return rows.map((r) => ({ sku: r.sku, name: r.name, units: r.units, revenue_cents: r.revenue_cents }));
}

function decode(s) {
  try {
    return decodeURIComponent(s);
  } catch {
    throw badRequest();
  }
}

async function route(req, url) {
  const parts = url.pathname.split('/').filter(Boolean).map(decode);
  const m = req.method;
  const p = url.searchParams;
  if (m === 'GET' && parts.length === 1 && parts[0] === 'health') return [200, { ok: true }];
  if (parts[0] === 'products') {
    if (m === 'GET' && parts.length === 1) return [200, await searchProducts(p)];
    if (m === 'GET' && parts.length === 2) return [200, await getProduct(parts[1])];
  }
  if (parts[0] === 'orders') {
    if (m === 'POST' && parts.length === 1) return [201, await placeOrder(await readJson(req))];
    if (m === 'GET' && parts.length === 2) return [200, await getOrder(parts[1])];
  }
  if (m === 'GET' && parts[0] === 'customers' && parts.length === 3 && parts[2] === 'orders') {
    return [200, await customerOrders(parts[1], p)];
  }
  if (m === 'GET' && parts.length === 2 && parts[0] === 'reports' && parts[1] === 'top-products') {
    return [200, await topProducts(p)];
  }
  throw notFound();
}

const server = createServer(async (req, res) => {
  let status;
  let body;
  try {
    const url = new URL(req.url, 'http://localhost');
    [status, body] = await route(req, url);
  } catch (e) {
    if (e instanceof HttpError) {
      status = e.status;
      body = e.body;
    } else {
      console.error(e);
      status = 500;
      body = { error: 'internal' };
    }
  }
  const data = JSON.stringify(body);
  res.writeHead(status, { 'content-type': 'application/json', 'content-length': Buffer.byteLength(data) });
  res.end(data);
});

let shuttingDown = false;
const port = Number(process.env.PORT) || 8080;
// Load the catalog before taking traffic (give up waiting after 15 s; searches fall back to SQL meanwhile).
await Promise.race([connectFeed(), new Promise((ok) => setTimeout(ok, 15_000).unref())]);
server.listen(port, '0.0.0.0', () => console.log(`listening on ${port}`));

function shutdown() {
  shuttingDown = true;
  feed?.end().catch(() => {});
  server.close();
  pool.end().finally(() => process.exit(0));
  setTimeout(() => process.exit(0), 3000).unref();
}
process.on('SIGTERM', shutdown);
process.on('SIGINT', shutdown);
