---
title: Playwright Test with TypeScript
priority: 1
jd: JavaScript / TypeScript, Playwright
---
## Keywords to say
`await` every action · fixtures with `test.extend` · projects for browsers and set-up · `test.step` · `baseURL`, `use`, `webServer` · `expect.soft`, `expect.poll` · type or interface · `unknown` rather than `any` · ESLint: no floating promises

## 30-second answer
Playwright Test is the runner for TypeScript. The configuration describes **projects**, for example one per browser and one for the login, plus defaults such as base address, trace and retries. Shared set-up is written as **typed fixtures** with `test.extend`, not in long `beforeEach` blocks. Nearly everything returns a **promise**, so every action and every `expect` on a page needs `await`. A forgotten `await` is the most common mistake, and a lint rule finds it.

## Learn
### Configuration
{{code: playwright.config.ts}}

### Fixtures and tests
{{code: shop.spec.ts#tests}}

### TypeScript for testers
{{code: types.ts#types}}

### Commands
| Command | Use |
|---|---|
| `npx playwright test --ui` | interactive, with time travel |
| `npx playwright test shop.spec.ts:20 --debug` | one test, step by step |
| `npx playwright test --project=chrome --grep @smoke` | selection |
| `npx playwright test --last-failed` | only what failed |
| `npx playwright show-report` | the HTML report |

## Interview questions
### What happens if you forget `await`?
The test continues and may end before the action or the check is finished. It can pass although the check would fail. Use the ESLint rules `no-floating-promises` and those of the Playwright plugin.

### What are fixtures in Playwright Test?
Values that a test asks for by name in its parameter. They are built only when used, cleaned up in reverse order, and can have test or worker scope. `await use(value)` is the place where the test runs, like `yield` in pytest.

### How do you log in once for all tests?
A **set-up project** logs in and saves the storage state, and other projects depend on it. If tests change the account, use a worker fixture with one user per worker.

### `beforeEach` or fixture?
A fixture can be reused across files, combined, typed and is only run on demand. `beforeEach` is fine for a simple step in one file, such as `goto`.

### `interface` or `type`?
For object shapes both work. Interfaces can be extended and merged. Types can also describe unions, tuples and calculated types. Choose one style in the team.

### `any`, `unknown`, `never`?
`any` switches checking off. `unknown` accepts everything, but must be checked before use, which is right for JSON from an API. `never` is a value that cannot exist, useful for checking that all cases are handled.

### Do types exist at run time?
No, they are removed. An API answer typed with `as Product[]` is **not** checked. For real checks use a schema library such as zod.

### What is the difference between hard and soft assertions?
`expect` stops the test, `expect.soft` notes the failure and goes on. At the end the test fails. Good for several fields of one page.

### `expect.poll` or `toPass`?
`expect.poll(fn).toBe(x)` repeats a function until the value fits, for example an API state. `expect(async () => {…}).toPass()` repeats a whole block.

### How do you run code only for one browser?
`test.skip(({ browserName }) => browserName !== 'chromium', 'reason')`, or separate projects with `testMatch`.

## Traps
- `await` inside `forEach`: it does not wait. Use `for … of`.
- `Promise.all([page.waitForResponse(...), page.click(...)])`: the wait must come **first** in the list.
- `readonly rows = this.page.getByRole('row')` as a class field, together with `constructor(readonly page: Page) {}`. In modern JavaScript the fields are filled **first**, so `page` is still undefined. Assign locators inside the constructor.
- Test names that are built from random values: reports cannot compare them.

## Lead angle
If the front-end team writes TypeScript, a TypeScript suite in their repository has a large advantage: developers fix tests in the same change. That matters more than which language the testers like best.
