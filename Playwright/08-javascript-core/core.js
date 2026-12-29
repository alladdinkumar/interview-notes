// check: node
import assert from 'node:assert/strict';

// @@ loop
const order = [];
setTimeout(() => order.push('timer'), 0);
Promise.resolve().then(() => order.push('promise'));
(async () => { order.push('async start'); await null; order.push('after await'); })();
order.push('end of script');
await new Promise(done => setTimeout(done, 20));
assert.deepEqual(order, ['async start', 'end of script', 'promise', 'after await', 'timer']);
// @@ end

// @@ basics
const counter = () => { let n = 0; return () => ++n; };         // closure
const next = counter(); next();
assert.equal(next(), 2);

const user = { name: 'Asha', hello() { return `Hi ${this?.name}`; } };
const lost = user.hello;                                        // "this" is lost
assert.equal(lost(), 'Hi undefined');
assert.equal(lost.call(user), 'Hi Asha');

const { name, role = 'tester', ...rest } = { name: 'Ravi', city: 'Pune' };     // destructuring
assert.deepEqual([name, role, rest], ['Ravi', 'tester', { city: 'Pune' }]);
assert.deepEqual([0 || 5, 0 ?? 5, user.address?.city], [5, 0, undefined]);
assert.deepEqual([10, 9, 1].sort(), [1, 10, 9]);                // sorted as text!
assert.deepEqual([10, 9, 1].sort((a, b) => a - b), [1, 9, 10]);
// @@ end

// @@ promises
const wait = (ms, value) => new Promise(done => setTimeout(() => done(value), ms));

async function withTimeout(promise, ms) {
  let timer;
  const late = new Promise((_, fail) => { timer = setTimeout(() => fail(new Error(`no answer in ${ms} ms`)), ms); });
  try { return await Promise.race([promise, late]); }
  finally { clearTimeout(timer); }                              // otherwise the process stays alive
}

async function pool(tasks, limit) {                             // at most `limit` at the same time
  const results = [], waiting = tasks.entries();
  const worker = async () => { for (const [i, task] of waiting) results[i] = await task(); };
  await Promise.all(Array.from({ length: limit }, worker));     // all workers share one iterator
  return results;
}
// @@ end

assert.equal(await withTimeout(wait(5, 'ok'), 500), 'ok');
await assert.rejects(withTimeout(wait(500), 10), /no answer in 10 ms/);
let running = 0, peak = 0;
const jobs = Array.from({ length: 10 }, (_, i) => async () => { peak = Math.max(peak, ++running); await wait(3); running--; return i; });
assert.deepEqual(await pool(jobs, 3), [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]);
assert.equal(peak, 3);
console.log('all checks passed');
