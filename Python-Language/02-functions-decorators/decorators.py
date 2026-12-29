import functools
import inspect
import random
import time


# @@ timed
def timed(func):
    @functools.wraps(func)                      # keeps name, docs and signature
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)        # do not forget the return
        finally:                                # also when the function fails
            print(f"{func.__name__}: {time.perf_counter() - start:.3f} s")
    return wrapper


@timed                                          # the same as: login = timed(login)
def login(user):
    """Log in and return a token."""
    return f"token-{user}"


# @@ retry
def retry(times=3, on=(ConnectionError, TimeoutError), base=0.2, sleep=time.sleep):
    def decorate(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except on:
                    if attempt == times:
                        raise                   # the original error with its traceback
                    sleep(random.uniform(0, base * 2 ** attempt))
        return wrapper
    return decorate


# @@ closure
def counter():
    count = 0

    def add(n=1):
        nonlocal count                          # without this line: UnboundLocalError
        count += n
        return count
    return add
# @@ end


if __name__ == "__main__":
    assert login("asha") == "token-asha" and login.__name__ == "login" and "token" in login.__doc__
    assert list(inspect.signature(login).parameters) == ["user"]        # what pytest looks at
    calls = []

    @retry(times=3, sleep=lambda s: None)
    def flaky(until):
        calls.append(1)
        if len(calls) < until:
            raise ConnectionError("reset")
        return len(calls)

    assert flaky(3) == 3
    calls.clear()
    try:
        flaky(99)
        raise SystemExit("must fail")
    except ConnectionError:
        assert len(calls) == 3

    @retry(sleep=lambda s: None)
    def defect():
        calls.append(1)
        raise ValueError

    calls.clear()
    try:
        defect()
    except ValueError:
        assert len(calls) == 1                  # a defect is not repeated

    a, b = counter(), counter()
    a(), a(5)
    assert a() == 7 and b() == 1                # each closure has its own state
    late, fixed = [lambda: i for i in range(3)], [lambda i=i: i for i in range(3)]
    assert [f() for f in late] == [2, 2, 2] and [f() for f in fixed] == [0, 1, 2]
