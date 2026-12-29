import asyncio
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor


# @@ compare
def blocking_call(n):
    time.sleep(0.05)                    # stands for a request: waiting releases the GIL
    return n


async def async_call(n):
    await asyncio.sleep(0.05)
    return n


async def all_async(count):
    return await asyncio.gather(*(async_call(n) for n in range(count)))


def compare(count=20):
    times = {}
    start = time.perf_counter()
    one_by_one = [blocking_call(n) for n in range(count)]           # about 1.0 s
    times["one by one"] = time.perf_counter() - start

    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=count) as pool:             # about 0.05 s
        threads = list(pool.map(blocking_call, range(count)))
    times["threads"] = time.perf_counter() - start

    start = time.perf_counter()
    tasks = asyncio.run(all_async(count))                           # about 0.05 s
    times["asyncio"] = time.perf_counter() - start
    assert one_by_one == threads == tasks
    return times


# @@ limited
async def run_limited(calls, limit=100, timeout=5):
    gate = asyncio.Semaphore(limit)

    async def one(call):
        async with gate:                                            # at most `limit` at once
            async with asyncio.timeout(timeout):
                return await call()

    return await asyncio.gather(*(one(c) for c in calls), return_exceptions=True)


# @@ race
class Counter:
    def __init__(self):
        self.value, self.lock = 0, threading.Lock()

    def add_unsafe(self):
        old = self.value                # read
        time.sleep(0)                   # another thread may run here
        self.value = old + 1            # write: updates in between are lost

    def add_safe(self):
        with self.lock:
            self.add_unsafe()
# @@ end


if __name__ == "__main__":
    t = compare()
    print({k: round(v, 2) for k, v in t.items()}, "GIL:", getattr(sys, "_is_gil_enabled", lambda: True)())
    assert t["threads"] < t["one by one"] / 3 and t["asyncio"] < t["one by one"] / 3

    running = peak = 0

    async def call():
        global running, peak
        running += 1
        peak = max(peak, running)
        await asyncio.sleep(0.001)
        running -= 1
        return "ok"

    async def fails():
        raise ConnectionError("reset")

    results = asyncio.run(run_limited([call] * 300 + [fails], limit=25))
    assert results.count("ok") == 300 and isinstance(results[-1], ConnectionError) and peak == 25

    def hammer(method):
        threads = [threading.Thread(target=lambda: [method() for _ in range(200)]) for _ in range(8)]
        for th in threads:
            th.start()
        for th in threads:
            th.join()

    unsafe, safe = Counter(), Counter()
    hammer(unsafe.add_unsafe)
    hammer(safe.add_safe)
    print("expected 1600, without a lock:", unsafe.value, "with a lock:", safe.value)
    assert safe.value == 1600 and unsafe.value <= 1600
