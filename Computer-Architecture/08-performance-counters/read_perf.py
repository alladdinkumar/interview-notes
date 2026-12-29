# @@ read
def read(text):
    """Output of: perf stat -x, -e cycles,instructions,branches,branch-misses,LLC-load-misses cmd"""
    values = {}
    for line in text.strip().splitlines():
        count, _, event, *_ = line.split(",")
        values[event.split(":")[0]] = None if count.startswith("<") else int(count)     # <not supported>
    return values


def ratios(v):
    per_1000 = lambda event: None if v.get(event) is None else round(v[event] / v["instructions"] * 1000, 1)
    return {"ipc": round(v["instructions"] / v["cycles"], 2),
            "branch_mpki": per_1000("branch-misses"), "llc_mpki": per_1000("LLC-load-misses")}
# @@ end


# @@ verdict
def verdict(r):
    if r["llc_mpki"] is not None and r["llc_mpki"] > 5 and r["ipc"] < 1:
        return "waits for memory: check working set, layout of the data, NUMA"
    if r["branch_mpki"] is not None and r["branch_mpki"] > 10:
        return "many wrong guesses: check the data, consider code without branches"
    if r["ipc"] > 2:
        return "really calculating: reduce the work, or use vectors"
    return "no clear picture: continue with top-down"
# @@ end


chasing_pointers = """80000000,,cycles:u,20000000,100.00,,
24000000,,instructions:u,20000000,100.00,0.30,insn per cycle
4000000,,branches:u,20000000,100.00,,
8000,,branch-misses:u,20000000,100.00,0.20,of all branches
480000,,LLC-load-misses:u,20000000,100.00,,"""
random_if = """30000000,,cycles,1,100.00,,
36000000,,instructions,1,100.00,,
600000,,branch-misses,1,100.00,,
<not supported>,,LLC-load-misses,0,100.00,,"""

assert ratios(read(chasing_pointers)) == {"ipc": 0.3, "branch_mpki": 0.3, "llc_mpki": 20.0}
assert verdict(ratios(read(chasing_pointers))).startswith("waits for memory")
assert ratios(read(random_if)) == {"ipc": 1.2, "branch_mpki": 16.7, "llc_mpki": None}
assert verdict(ratios(read(random_if))).startswith("many wrong guesses")
assert verdict({"ipc": 3.1, "branch_mpki": 0.1, "llc_mpki": 0.1}).startswith("really calculating")
assert verdict({"ipc": 1.5, "branch_mpki": 1, "llc_mpki": 1}).startswith("no clear picture")
print("all checks passed")
