"""Polling with a time limit, and a webhook receiver that survives repeats and forged calls."""
import hashlib
import hmac
import json
import time


# @@ wait
def wait_until(check, timeout=10.0, every=0.1, clock=time.monotonic, sleep=time.sleep):
    """Returns the first true result of check(). The error shows the last value, which explains the failure."""
    end = clock() + timeout
    while True:
        last = check()
        if last:
            return last
        if clock() >= end:
            raise TimeoutError(f"not true after {timeout} s, last value: {last!r}")
        sleep(every)
# @@ end


# @@ webhook
class WebhookReceiver:
    def __init__(self, secret, handle, max_age=300, clock=time.time):
        self.secret, self.handle, self.max_age, self.clock = secret, handle, max_age, clock
        self.done = set()                                  # in real life: a table with a unique key

    def signature(self, timestamp, body):
        return hmac.new(self.secret, f"{timestamp}.".encode() + body, hashlib.sha256).hexdigest()

    def receive(self, body, timestamp, signature):
        if not hmac.compare_digest(self.signature(timestamp, body), signature):
            return 401                                     # check the raw bytes, before parsing
        if abs(self.clock() - timestamp) > self.max_age:
            return 401                                     # a correct but old message, sent again
        event = json.loads(body)
        if event["id"] not in self.done:
            self.handle(event)
            self.done.add(event["id"])                     # only after success, so a failure is repeated
        return 200                                         # also for a repeat, or the sender never stops
# @@ end


if __name__ == "__main__":
    now = [0.0]
    tick = dict(clock=lambda: now[0], sleep=lambda s: now.__setitem__(0, now[0] + s))
    assert wait_until(lambda: now[0] >= 3 and "ready", **tick) == "ready"
    try:
        wait_until(lambda: None, timeout=1, **tick)
        raise SystemExit("should have timed out")
    except TimeoutError as e:
        assert "last value: None" in str(e)

    handled = []
    hook = WebhookReceiver(b"s3cret", handled.append, clock=lambda: 1000)
    body = b'{"id": "evt-1", "type": "paid"}'
    good = hook.signature(1000, body)
    assert [hook.receive(body, 1000, good), hook.receive(body, 1000, good)] == [200, 200] and len(handled) == 1
    assert hook.receive(body.replace(b"paid", b"void"), 1000, good) == 401
    assert hook.receive(body, 600, hook.signature(600, body)) == 401
    assert hook.receive(body, 1000, "") == 401
