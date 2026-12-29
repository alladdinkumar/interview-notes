"""Split tests between machines by measured time, and decide what a failed run means."""
import heapq


# @@ split
def shards_by_duration(durations, machines):
    """Longest first, always to the least loaded machine. Simple, and never worse than 4/3 of the best."""
    heap = [(0.0, i, []) for i in range(machines)]
    for test, seconds in sorted(durations.items(), key=lambda x: (-x[1], x[0])):
        load, i, tests = heapq.heappop(heap)
        heapq.heappush(heap, (load + seconds, i, tests + [test]))
    return [(load, tests) for load, i, tests in sorted(heap, key=lambda x: x[1])]


def gate(failed, quarantine, today):
    """quarantine: {test: last day}. A test may be ignored only until its date."""
    blocking = [t for t in failed if t not in quarantine or quarantine[t] < today]
    overdue = [t for t, day in quarantine.items() if day < today]
    return blocking, overdue
# @@ end


if __name__ == "__main__":
    times = {"checkout": 240, "search": 200, "refund": 180, "login": 60, "profile": 60, "help": 40, "about": 20}
    by_count = [sum(list(times.values())[i::2]) for i in range(2)]
    by_time = [load for load, _ in shards_by_duration(times, 2)]
    assert by_count == [500, 300]
    assert sorted(by_time) == [400, 400]
    assert sorted(t for _, tests in shards_by_duration(times, 3) for t in tests) == sorted(times)

    quarantine = {"search": "2026-12-20", "help": "2027-01-15"}
    assert gate(["search", "help", "login"], quarantine, "2026-12-29") == (["search", "login"], ["search"])
