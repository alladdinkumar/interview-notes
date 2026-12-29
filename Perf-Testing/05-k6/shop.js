// Run the practice server first, then:  k6 run shop.js     or    k6 run -e PROFILE=stress shop.js
import http from 'k6/http';
import { check, group, sleep } from 'k6';
import { SharedArray } from 'k6/data';
import { Counter, Trend } from 'k6/metrics';

const BASE = __ENV.BASE_URL || 'http://localhost:8000';
const orderTime = new Trend('order_time', true);          // true: the values are times
const ordersFailed = new Counter('orders_failed');

// Read once and shared, so 1,000 users do not hold 1,000 copies.
const users = new SharedArray('users', () => Array.from({ length: 500 }, (_, i) => ({ name: `user${i}` })));

const profiles = {
  smoke: { executor: 'constant-vus', vus: 2, duration: '5s' },
  load: {                                                  // open model: 50 new journeys a second, whatever happens
    executor: 'constant-arrival-rate', rate: 50, timeUnit: '1s', duration: '20s',
    preAllocatedVUs: 60, maxVUs: 200,
  },
  stress: {                                                // climb until it breaks
    executor: 'ramping-arrival-rate', startRate: 50, timeUnit: '1s', preAllocatedVUs: 100, maxVUs: 600,
    stages: [{ target: 150, duration: '10s' }, { target: 300, duration: '15s' }],
  },
};

export const options = {
  scenarios: { shop: profiles[__ENV.PROFILE || 'smoke'] },
  thresholds: {                                            // these decide pass or fail, and the exit code
    http_req_failed: ['rate<0.01'],
    'http_req_duration{name:order}': ['p(95)<300', 'p(99)<600'],
    checks: ['rate>0.99'],
  },
};

export default function () {
  const user = users[__ITER % users.length];
  let token;
  group('login', () => {
    const r = http.post(`${BASE}/login`, JSON.stringify({ user: user.name }), { tags: { name: 'login' } });
    check(r, { 'logged in': (x) => x.status === 200 });
    token = r.json('token');                               // correlation: use what the server gave us
  });
  group('order', () => {
    const r = http.post(`${BASE}/orders`, JSON.stringify({ sku: 'BOOK-1' }),
      { headers: { Authorization: `Bearer ${token}` }, tags: { name: 'order' } });
    orderTime.add(r.timings.duration);
    if (!check(r, { 'order created': (x) => x.status === 201 })) ordersFailed.add(1);
  });
  if ((__ENV.PROFILE || 'smoke') === 'smoke') sleep(1);    // arrival-rate executors set the pace themselves
}
