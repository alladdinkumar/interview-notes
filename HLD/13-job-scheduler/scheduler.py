# @@ jobs
class Jobs:
    """The clock comes from outside, so tests need no waiting."""
    def __init__(self, lease=30, max_tries=3):
        self.lease, self.max_tries, self.rows = lease, max_tries, {}

    def add(self, name, at, every=None):
        self.rows[name] = {"next": at, "every": every, "until": 0, "token": 0, "tries": 0, "state": "waiting"}

    def take(self, now):
        """Reserve the job that has been due longest: one atomic step in the database."""
        due = [(r["next"], name) for name, r in self.rows.items()
               if r["next"] <= now and (r["state"] == "waiting" or r["state"] == "running" and r["until"] <= now)]
        if not due:
            return None
        name = min(due)[1]
        row = self.rows[name]
        row.update(state="running", until=now + self.lease, token=row["token"] + 1, tries=row["tries"] + 1)
        return name, row["token"]

    def finish(self, name, token, now, ok=True):
        row = self.rows[name]
        if token != row["token"] or row["state"] != "running":
            return False                                # someone else has taken over
        if not ok and row["tries"] < self.max_tries:
            row.update(state="waiting", next=now + 2 ** row["tries"])
        elif not ok:
            row["state"] = "dead"
        elif row["every"]:
            missed = max(0, now - row["next"]) // row["every"]      # skip missed runs, keep the rhythm
            row.update(state="waiting", next=row["next"] + (missed + 1) * row["every"], tries=0)
        else:
            row["state"] = "done"
        return True
# @@ end


# @@ check
j = Jobs()
j.add("invoice", at=100)
assert j.take(now=99) is None
name, slow_token = j.take(now=100)
assert j.take(now=110) is None                          # reserved: nobody else gets it
_, new_token = j.take(now=130)                          # worker 1 is silent, lease expired
assert j.finish("invoice", new_token, now=135)
assert not j.finish("invoice", slow_token, now=140)     # worker 1 wakes up: too late, refused
assert j.rows["invoice"]["state"] == "done"

j.add("report", at=0, every=60)
_, token = j.take(now=200)                              # was down: 0, 60, 120 and 180 are missed
j.finish("report", token, now=200)
assert j.rows["report"]["next"] == 240                  # once is enough, back in rhythm

j, times = Jobs(max_tries=3), []
j.add("broken", at=300)
for now in range(300, 400):
    if job := j.take(now):
        times.append(now)
        j.finish(*job, now, ok=False)
assert times == [300, 302, 306] and j.rows["broken"]["state"] == "dead"         # growing distance, then stop
# @@ end
print("all checks passed")
