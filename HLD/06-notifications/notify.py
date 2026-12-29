import heapq


# @@ accept
URGENT, NORMAL = 0, 1


class Notifications:
    def __init__(self, preferences):
        self.preferences, self.seen = preferences, set()
        self.queues, self.number = {"email": [], "sms": []}, 0

    def accept(self, key, user, text, urgent=False):
        """key: chosen by the caller. The same key is never processed twice."""
        if key in self.seen:
            return "duplicate"
        self.seen.add(key)                              # in the database: unique index
        channels = self.preferences[user] if not urgent else {"sms"}
        for channel in sorted(channels):
            self.number += 1
            job = (URGENT if urgent else NORMAL, self.number, {"user": user, "text": text, "tries": 0})
            heapq.heappush(self.queues[channel], job)
        return "accepted" if channels else "not wanted"
# @@ end


# @@ worker
class Worker:
    def __init__(self, queue, provider, max_tries=3):
        self.queue, self.provider, self.max_tries = queue, provider, max_tries
        self.sent, self.dead, self.waits = [], [], []

    def run(self):
        while self.queue:
            priority, number, job = heapq.heappop(self.queue)
            answer = self.provider(job)
            job["tries"] += 1
            if answer == "ok":
                self.sent.append(job["text"])
            elif answer == "temporary" and job["tries"] < self.max_tries:
                self.waits.append(2 ** job["tries"])            # seconds, in reality plus jitter
                heapq.heappush(self.queue, (priority, number, job))
            else:
                self.dead.append(job["text"])                   # a person or a report looks at it
# @@ end


n = Notifications({"asha": {"email", "sms"}, "ravi": {"email"}, "mia": set()})
assert n.accept("order-1-sent", "asha", "Order 1 is on its way") == "accepted"
assert n.accept("order-1-sent", "asha", "Order 1 is on its way") == "duplicate"
assert n.accept("sale-ravi", "ravi", "Sale") == "accepted" and n.accept("sale-mia", "mia", "Sale") == "not wanted"
assert n.accept("code-ravi", "ravi", "Code 4711", urgent=True) == "accepted"

sms = Worker(n.queues["sms"], lambda job: "ok")
sms.run()
assert sms.sent == ["Code 4711", "Order 1 is on its way"]       # the code overtakes

answers = iter(["temporary", "ok", "permanent"])
email = Worker(n.queues["email"], lambda job: next(answers))
email.run()
assert email.sent == ["Order 1 is on its way"] and email.dead == ["Sale"] and email.waits == [2]

down = Worker([(NORMAL, 1, {"user": "asha", "text": "x", "tries": 0})], lambda job: "temporary")
down.run()
assert down.dead == ["x"] and down.waits == [2, 4]
print("all checks passed")
