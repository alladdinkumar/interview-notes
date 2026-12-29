---
title: Core JavaScript for test engineers
priority: 2
jd: JavaScript / TypeScript, Playwright
---
## Keywords to say
single thread and event loop · microtasks before timers · promise: pending, fulfilled, rejected · `async`/`await` · closure · hoisting, `let`/`const`/`var` · `===` · `this` depends on the call, arrow functions keep it · prototype · spread, destructuring, `??`, `?.`

## 30-second answer
JavaScript runs in **one thread** with an **event loop**: the current code finishes first, then all waiting promise callbacks (microtasks), then the next task, such as a timer. `await` pauses only the function, not the program. I use `const` and `let`, compare with `===`, and know that `this` depends on how a function is called, except in arrow functions. For testers the practical part is asynchronous code: every promise must be awaited or handled, otherwise tests pass by mistake.

## Learn
### Order of execution
{{code: core.js#loop}}

### Closures, this, objects
{{code: core.js#basics}}

### Working with promises
{{code: core.js#promises}}

| Function | Result |
|---|---|
| `Promise.all` | all values, fails at the first error |
| `Promise.allSettled` | all results including errors |
| `Promise.race` | the first to finish, good or bad |
| `Promise.any` | the first success |

## Interview questions
### What does the event loop do?
It takes the next task when the call stack is empty. After each task it empties the **microtask** queue (promises), and only then comes the next timer or event. So `setTimeout(f, 0)` runs after all ready promises.

### `var`, `let`, `const`?
`var` belongs to the function and is known before its line as `undefined`. `let` and `const` belong to the block and cannot be used before their line. `const` forbids a new assignment, but the object behind it can still change.

### `==` or `===`?
`==` converts types first: `'1' == 1` and `null == undefined` are true. `===` does not. Always `===`, except perhaps `x == null` for "null or undefined".

### What is a closure?
A function that keeps access to the variables around it. Classic question: a loop with `var` and `setTimeout` prints the last value three times. With `let` each round has its own variable.

### How does `this` work?
`obj.f()`: `this` is `obj`. `const g = obj.f; g()`: it is lost. `bind`, `call`, `apply` set it. Arrow functions have no own `this` and take it from outside.

### `null` or `undefined`?
`undefined`: not set. `null`: empty on purpose. `typeof null` is `'object'`, a historical mistake.

### What is the difference between `map`, `filter`, `reduce` and `forEach`?
`map` returns a new list of the same length, `filter` a shorter one, `reduce` one value, `forEach` nothing. `forEach` ignores returned promises.

### How do you copy an object?
`{...obj}` copies one level. `structuredClone(obj)` copies deeply, but no functions.

### What is hoisting?
Declarations are known at the start of their scope. Function declarations can be called before their line, `const f = () => …` cannot.

### `localStorage`, `sessionStorage`, cookie?
Local storage stays, session storage ends with the tab, both about 5 MB and only in the browser. Cookies are sent with each request, about 4 KB, and with `HttpOnly` scripts cannot read them.

### What is event bubbling?
An event goes from the element up to its parents. So one listener on a list can serve all its buttons (delegation). `stopPropagation` ends it.

### Debounce or throttle?
Debounce: run only after a pause, for example a search field. Throttle: at most once per interval, for example scrolling. For tests it means: the reaction comes later than the typing.

### CommonJS or ES modules?
`require` and `module.exports`, or `import` and `export`. New code uses ES modules.

## Traps
- `[10, 9, 1].sort()` gives `[1, 10, 9]`, because it sorts as text.
- `async` in `forEach`.
- `NaN === NaN` is false. Use `Number.isNaN`.
- `0 || 5` is 5, `0 ?? 5` is 0.

## Lead angle
You need enough JavaScript to read the front end: find out why a click does nothing, ask for a better test hook, and review a test. Say so honestly, and then explain the event loop with one drawing. That convinces more than a list of frameworks.
