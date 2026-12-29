from collections import deque

jobs = [("report", 0, 10), ("click", 1, 1), ("mail", 2, 2), ("save", 3, 1)]        # name, arrival, duration


# @@ methods
def run_to_end(jobs, choose):
    """No interruption. `choose` says which of the waiting jobs is next."""
    now, waiting, coming, result = 0, [], deque(sorted(jobs, key=lambda j: j[1])), {}
    while waiting or coming:
        while coming and coming[0][1] <= now:
            waiting.append(coming.popleft())
        if not waiting:
            now = coming[0][1]
            continue
        job = min(waiting, key=choose)
        waiting.remove(job)
        result[job[0]] = (now - job[1], now + job[2] - job[1])      # time until start, time until end
        now += job[2]
    return result


def round_robin(jobs, slice=1):
    now, queue, coming = 0, deque(), deque(sorted(jobs, key=lambda j: j[1]))
    left, start, result = {n: d for n, _, d in jobs}, {}, {}
    while queue or coming:
        while coming and coming[0][1] <= now:
            queue.append(coming.popleft())
        if not queue:
            now = coming[0][1]
            continue
        job = queue.popleft()
        name, arrived, _ = job
        start.setdefault(name, now - arrived)
        used = min(slice, left[name])
        now, left[name] = now + used, left[name] - used
        while coming and coming[0][1] <= now:                       # who came meanwhile is ahead
            queue.append(coming.popleft())
        if left[name]:
            queue.append(job)
        else:
            result[name] = (start[name], now - arrived)
    return result
# @@ end


def average(result, i):
    return sum(r[i] for r in result.values()) / len(result)


# @@ result
fcfs = run_to_end(jobs, choose=lambda j: j[1])                      # first come, first served
sjf = run_to_end(jobs, choose=lambda j: j[2])                       # shortest first
rr = round_robin(jobs)
assert (average(fcfs, 0), average(fcfs, 1)) == (7.0, 10.5)        # all wait behind the long report
assert (average(sjf, 0), average(sjf, 1)) == (6.75, 10.25)           # little better: it cannot interrupt
assert (average(rr, 0), average(rr, 1)) == (0.5, 5.5)              # everyone starts at once
assert rr["report"][1] > fcfs["report"][1]                          # the price: the report is later
# @@ end
print("fcfs", fcfs, "\nsjf", sjf, "\nrr", rr)
