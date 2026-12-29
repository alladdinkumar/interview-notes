import threading
import time


# @@ graph
def find_circle(waits_for):
    """waits_for: {"A": "B"} means that A waits for a lock that B holds."""
    for start in waits_for:
        path, node = [], start
        while node in waits_for and node not in path:
            path.append(node)
            node = waits_for[node]
        if node in path:
            return path[path.index(node):]
    return []


assert find_circle({"T1": "T2", "T2": "T3", "T3": "T1", "T4": "T1"}) == ["T1", "T2", "T3"]
assert find_circle({"T1": "T2", "T2": "T3"}) == []
# @@ end


class Account:
    def __init__(self, number, money):
        self.number, self.money, self.lock = number, money, threading.Lock()


# @@ order
def transfer_wrong(a, b, amount, wait=0.2):
    with a.lock:
        time.sleep(0.01)                                # makes the bad timing likely
        if not b.lock.acquire(timeout=wait):            # without the timeout: for ever
            raise TimeoutError("deadlock")
        try:
            a.money, b.money = a.money - amount, b.money + amount
        finally:
            b.lock.release()


def transfer(a, b, amount):
    if a is b:
        return                                          # otherwise the same lock twice
    first, second = sorted((a, b), key=lambda x: x.number)      # everyone takes the smaller number first
    with first.lock, second.lock:
        a.money, b.money = a.money - amount, b.money + amount
# @@ end


def at_the_same_time(*jobs):
    errors = []

    def run(job):
        try:
            job()
        except TimeoutError as e:
            errors.append(e)
    threads = [threading.Thread(target=run, args=(j,)) for j in jobs]
    [t.start() for t in threads]
    [t.join(timeout=10) for t in threads]
    assert not any(t.is_alive() for t in threads), "hangs"
    return errors


x, y = Account(1, 100), Account(2, 100)
assert at_the_same_time(lambda: transfer_wrong(x, y, 10), lambda: transfer_wrong(y, x, 10))     # stuck
x, y = Account(1, 100), Account(2, 100)
many = [lambda: [transfer(x, y, 1) for _ in range(2000)], lambda: [transfer(y, x, 1) for _ in range(2000)]] * 3
assert at_the_same_time(*many) == [] and (x.money, y.money) == (100, 100)
transfer(x, x, 5)
print("all checks passed")
