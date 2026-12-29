import threading
import time


# @@ cache
class Cache:
    def __init__(self, load, ttl):
        self.load, self.ttl = load, ttl                 # load: slow question to the database
        self.data, self.locks, self.guard = {}, {}, threading.Lock()

    def get(self, key):
        hit = self.data.get(key)
        if hit and hit[1] > time.monotonic():
            return hit[0]
        with self.guard:
            lock = self.locks.setdefault(key, threading.Lock())
        with lock:                                      # one loads, the others wait for it
            hit = self.data.get(key)
            if hit and hit[1] > time.monotonic():       # someone was quicker
                return hit[0]
            value = self.load(key)
            self.data[key] = (value, time.monotonic() + self.ttl)
            return value

    def forget(self, key):                              # call after each change in the database
        self.data.pop(key, None)
# @@ end


if __name__ == "__main__":
    questions = []

    def database(key):
        questions.append(key)
        time.sleep(0.05)
        return key.upper()

    cache = Cache(database, ttl=60)
    results = []
    threads = [threading.Thread(target=lambda: results.append(cache.get("lamp"))) for _ in range(50)]
    [t.start() for t in threads], [t.join() for t in threads]
    assert results == ["LAMP"] * 50 and questions == ["lamp"]       # 50 requests, 1 question
    cache.forget("lamp")
    assert cache.get("lamp") == "LAMP" and len(questions) == 2
    print("all checks passed")
