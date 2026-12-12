// shop.js: steady shop traffic for the week 37 test (k6), the week 27 mix: 35% product pages, 20% search,
// 20% new orders (a quarter for the five popular products), 10% order lookups, 10% customer history, 5% daily report.
//   k6 run -e TARGET=http://<alb> -e RATE=20 -e DURATION=12h shop.js        (the steady background)
//   k6 run -e TARGET=http://<alb> -e RATE=800 -e DURATION=30m shop.js       (break 10, the traffic spike)
import http from 'k6/http';
import { check } from 'k6';

const TARGET = __ENV.TARGET || 'http://127.0.0.1:8080';
const RATE = Number(__ENV.RATE || 20);
const DURATION = __ENV.DURATION || '12h';
const PRODUCTS = Number(__ENV.PRODUCTS || 100000);
const MAX_ORDER = Number(__ENV.MAX_ORDER || 2000000);
const CUSTOMERS = Number(__ENV.CUSTOMERS || 200000);
const FIRST_DAY = Date.parse(`${__ENV.FIRST_DAY || '2025-11-19'}T00:00:00Z`);
const HOT = (__ENV.HOT || 'P000101,P000102,P000103,P000104,P000105').split(',');
const WORDS = ['mug', 'oak', 'lamp', 'blue', 'linen', 'chair', 'glass', 'rug', 'tea', 'copper', 'soft', 'vase', 'stone', 'bowl'];
const CATS = ['kitchen', 'dining', 'bath', 'bedroom', 'living', 'garden', 'office', 'kids', 'lighting', 'storage', 'decor', 'textiles'];

export const options = {
  scenarios: {
    shop: { executor: 'constant-arrival-rate', rate: RATE, timeUnit: '1s', duration: DURATION,
            preAllocatedVUs: Math.min(Math.max(RATE * 2, 20), 2000), maxVUs: Math.min(Math.max(RATE * 8, 100), 6000),
            exec: 'shop' },
  },
  discardResponseBodies: true,
  summaryTrendStats: ['avg', 'med', 'p(95)', 'p(99)', 'max'],
};

const pad = (n) => `P${String(n).padStart(6, '0')}`;
const rint = (lo, hi) => lo + Math.floor(Math.random() * (hi - lo + 1));
const popular = () => Math.min(PRODUCTS, Math.floor(PRODUCTS * Math.random() ** 2.2) + 1);

http.setResponseCallback(http.expectedStatuses(200, 201, 409));
const P = { timeout: '5s' };
const J = { headers: { 'content-type': 'application/json' }, timeout: '5s', tags: { name: 'POST /orders' } };

export function shop() {
  const x = Math.random() * 100;
  if (x < 20) { // search
    const q = Math.random() < 0.7 ? `q=${WORDS[rint(0, WORDS.length - 1)]}` : `category=${CATS[rint(0, CATS.length - 1)]}`;
    const r = http.get(`${TARGET}/products?${q}&limit=20&offset=${Math.random() < 0.8 ? 0 : rint(1, 5) * 20}`, { ...P, tags: { name: 'GET /products' } });
    check(r, { 'search 200': (res) => res.status === 200 });
  } else if (x < 55) { // one product
    const r = http.get(`${TARGET}/products/${pad(popular())}`, { ...P, tags: { name: 'GET /products/:sku' } });
    check(r, { 'product 200': (res) => res.status === 200 });
  } else if (x < 65) { // one order
    const r = http.get(`${TARGET}/orders/${rint(1, MAX_ORDER)}`, { ...P, tags: { name: 'GET /orders/:id' } });
    check(r, { 'order 200': (res) => res.status === 200 });
  } else if (x < 85) { // place an order; one in four asks for a hot product (5 of them, 500 in stock each)
    const hot = Math.random() < 0.25;
    const lines = [];
    const seen = new Set();
    if (hot) { const s = HOT[rint(0, HOT.length - 1)]; lines.push({ sku: s, qty: rint(1, 3) }); seen.add(s); }
    const extra = hot ? rint(0, 1) : rint(1, 3);
    while (lines.length < (hot ? 1 : 0) + extra) {
      const s = pad(popular());
      if (HOT.includes(s) || seen.has(s)) continue;
      seen.add(s);
      lines.push({ sku: s, qty: rint(1, 4) });
    }
    const r = http.post(`${TARGET}/orders`, JSON.stringify({ customer_id: rint(1, CUSTOMERS), lines }), J);
    check(r, { 'order placed or refused': (res) => res.status === 201 || res.status === 409 });
  } else if (x < 95) { // a customer's orders
    const r = http.get(`${TARGET}/customers/${rint(1, CUSTOMERS)}/orders`, { ...P, tags: { name: 'GET /customers/:id/orders' } });
    check(r, { 'customer 200': (res) => res.status === 200 });
  } else { // the daily report
    const day = new Date(FIRST_DAY + rint(0, 364) * 86400000).toISOString().slice(0, 10);
    const r = http.get(`${TARGET}/reports/top-products?date=${day}`, { ...P, tags: { name: 'GET /reports/top-products' } });
    check(r, { 'report 200': (res) => res.status === 200 });
  }
}

