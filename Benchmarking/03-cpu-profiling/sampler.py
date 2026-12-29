import sys
import threading
import time
from collections import Counter


# @@ sampler
def profile(work, every=0.002):
    """Looks at the stack of `work` again and again. Returns {"main;f;g": samples}."""
    stacks, target, done = Counter(), threading.get_ident(), threading.Event()

    def look():
        while not done.wait(every):
            frame, names = sys._current_frames()[target], []
            while frame:
                names.append(frame.f_code.co_name)
                frame = frame.f_back
            stacks[";".join(reversed(names))] += 1

    watcher = threading.Thread(target=look)
    watcher.start()
    try:
        work()
    finally:
        done.set()
        watcher.join()
    return stacks


def self_share(stacks, name):                       # the function itself was running
    return sum(n for s, n in stacks.items() if s.endswith(";" + name)) / sum(stacks.values())


def total_share(stacks, name):                      # it or something that it called
    return sum(n for s, n in stacks.items() if name in s.split(";")) / sum(stacks.values())
# @@ end


def spin(seconds):
    end = time.perf_counter() + seconds
    while time.perf_counter() < end:
        pass


def parse(): spin_a = time.perf_counter() + 0.6; exec("while time.perf_counter() < e: pass", {"time": time, "e": spin_a})
def handle(): parse(); spin(0.3)


old = sys.getswitchinterval()
sys.setswitchinterval(0.0005)
result = profile(handle)
sys.setswitchinterval(old)
for stack, n in result.most_common(4):
    print(n, stack[-60:])
assert total_share(result, "handle") > 0.95
assert 0.45 < total_share(result, "parse") < 0.85
assert self_share(result, "handle") < 0.1           # wide, but only because of what it calls
assert 0.15 < self_share(result, "spin") < 0.5
