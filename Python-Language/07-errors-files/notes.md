---
title: Errors, files, modules and typing
priority: 2
jd: Python
---
## Keywords to say
`try / except / else / finally` · catch the narrowest error · `raise … from` · context manager · `with` · logging, not print · pathlib · encoding · virtual environment, pinned versions · `subprocess.run(check=True, timeout=…)` · type hints

## 30-second answer
I catch the **narrowest** exception I can handle and let everything else go up, because an empty `except` hides defects. `else` runs without an error, `finally` always. Resources such as files, locks and browsers belong into a **context manager**, so cleanup also happens after an error. When I translate an error, I write `raise MyError(...) from e`, so the original cause stays visible. In libraries I log with the `logging` module and pass times, paths and encodings explicitly.

## Learn
### The full form
{{code: errors.py#full}}

### Context manager, two ways
{{code: errors.py#context}}

### Files
{{code: errors.py#files}}

### Running a program
{{code: errors.py#process}}

### Modules and packages
- `import` runs a module **once** and stores it in `sys.modules`.
- Search order: the directory of the script, `PYTHONPATH`, standard library, installed packages. A file of yours called `random.py` hides the real one.
- Circular import: A needs B while B still loads. Move the shared part into a third module.
- One virtual environment per project, versions pinned with a lock file, `pyproject.toml` as description.

## Interview questions
### Which parts can a try statement have?
`try`, any number of `except`, `else` (only without an exception), `finally` (always). Keep the `try` block short, so that it is clear which line may fail.

### What happens with `return` in `finally`?
It replaces the earlier return value and **swallows** a running exception. Since 3.14 Python warns about it.

### Why is `except:` bad?
It also catches `KeyboardInterrupt` and `SystemExit`. Even `except Exception` hides typing mistakes such as `NameError`. If a broad catch is necessary, at the top level of a worker for example, log with the traceback.

### How do you write your own exceptions?
One base class for the package, a few subclasses that callers can **treat differently**, and useful data as attributes. The message says what, where, and which value.

### What is `raise ... from`?
It sets the cause, and the traceback shows both. `from None` hides the original on purpose, for example when it contains a password.

### What are exception groups?
Several errors at once, for example from a `TaskGroup` (3.11). `except* TimeoutError` handles the matching part.

### How does `with` work?
It calls `__enter__`, runs the block, and always calls `__exit__` with the exception, if there was one. If `__exit__` returns a true value, the exception is suppressed.

### Why logging and not print?
Levels, time, module, output to several targets, and can be changed without touching the code. Use `log.exception("…")` inside `except` for the traceback. Pass values as arguments, `log.info("user %s", name)`, so text is only built when needed.

### Do type hints change how a program runs?
No. Tools such as mypy or pyright check them, and IDEs complete better. Libraries such as pydantic read them at runtime. In a framework they are the best documentation of fixtures.

### How do you read a configuration safely?
Defaults, then file, then environment variables. Check it once at the start and fail with a clear message. `yaml.safe_load`, never `yaml.load` with an unsafe loader, and never `eval`. `pickle` only for data you wrote yourself, since loading can run code.

## Traps
- `open(path)` without `encoding`: before 3.15 Windows used its own encoding, and tests failed only there.
- `shell=True` with user input: command injection.
- `subprocess` without a timeout: the pipeline hangs.
- `assert` for checking input: `python -O` removes it. In tests it is right.
- Naive `datetime.now()`. Use `datetime.now(timezone.utc)`.

## Lead angle
Good error messages save more time than fast tests. My rule for frameworks: a failure must say **what was expected, what came, and where to look**, for example the request ID. If somebody has to run it again to understand it, the message is a defect.
