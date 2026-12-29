---
title: Functions, closures and decorators
priority: 1
jd: Python, Automation framework design
---
## Keywords to say
functions are objects · `*args`, `**kwargs` · keyword-only · default evaluated once · LEGB scope · closure · decorator = function that takes and returns a function · `functools.wraps` · decorator with parameters = three levels · `lru_cache` · late binding

## 30-second answer
Functions are objects: I can pass them, return them and store them. A **closure** is a function that remembers variables of the function around it. A **decorator** uses both: it takes a function and returns a wrapper that does something before or after, such as retry, timing or logging. `@retry` above a function is only short for `f = retry(f)`. I always add `functools.wraps`, so that name and documentation stay, because pytest and logs depend on them.

## Learn
### Parameters
```python
def request(method, path, /, *parts, timeout=10, **headers): ...
#           positional only    rest   keyword only   other names
```

### Scope: LEGB
A name is searched in **L**ocal, **E**nclosing function, **G**lobal, **B**uilt-in. If a function assigns to a name anywhere, that name is local in the **entire** function. To change an outer one, use `nonlocal` or `global`.

### A decorator, step by step
{{code: decorators.py#timed}}

### With parameters: three levels
The outer function takes the settings, the middle one the function, the inner one runs at each call.

{{code: decorators.py#retry}}

### A closure with state
{{code: decorators.py#closure}}

### Ready decorators
`@property`, `@staticmethod`, `@classmethod`, `@functools.lru_cache`, `@functools.cached_property`, `@contextlib.contextmanager`, `@dataclass`, `@pytest.fixture`, `@pytest.mark.parametrize`.

## Interview questions
### What is a decorator, and where did you use one?
A function that takes a function and returns a new one with extra behaviour. In frameworks: retry for a flaky service, timing, a screenshot when a step fails, checking the login, registering tests.

### Why `functools.wraps`?
Without it the wrapper hides `__name__`, `__doc__` and the signature. pytest reads the signature to find fixtures, so a decorator without `wraps` breaks fixture injection.

### Write a decorator that works with and without brackets.
Give it an optional first parameter: `def timed(func=None, *, unit="s")`. If `func` is `None`, it was called with brackets, so return `partial(timed, unit=unit)`.

### In which order do several decorators run?
They are **applied** from the bottom up, and the calls run from the top down. `@a @b def f` means `f = a(b(f))`.

### Why is a mutable default argument dangerous?
The default is created **once**, when `def` runs. All calls share the same list. Use `None` and create the list inside.

### What is a closure?
An inner function together with the variables it uses from outside. It keeps the **variable**, not its value at that time. That is why lambdas made in a loop all see the last value.

### `*args` and `**kwargs`?
They collect additional positional arguments in a tuple and named ones in a dict. Useful for wrappers that pass everything on. In normal functions they hide the interface.

### What does `lru_cache` do, and where is the danger?
It stores results by arguments, which must be hashable. Dangers: on methods it keeps `self` alive, it returns the **same** mutable object to all callers, and in tests the old results stay until `cache_clear()`.

### Lambda or def?
A lambda is one expression without a name, good as a `key=`. Everything else is a `def`: it can have a name in the traceback, a docstring and several lines.

### How would you decorate an async function?
The wrapper must be `async def` and must `await` the function. A normal wrapper returns the coroutine at once, so it measures almost 0 seconds and never catches an error.

### What is a class decorator?
It takes a class and returns it changed, as `@dataclass` does. A decorator can also **be** a class with `__call__`, which is practical when it needs state.

## Traps
- Forgetting `return` in the wrapper: the decorated function gives `None`.
- Retrying on `Exception`: it repeats real defects and hides them.
- Work at decoration time that belongs to call time: it runs on import.
- `UnboundLocalError`: reading a global name and assigning to it later in the same function.

## Lead angle
A retry decorator on **tests** hides product defects. I allow it around infrastructure calls only, with a log line and a counter for each retry. If the number rises, there is a ticket and not a higher limit.
