# @@ pipeline
def cycles(program, forwarding=True, stages=5):
    """program: list of (operation, target, sources). Counts the cycles of a simple 5-stage pipeline."""
    ready, start, stalls = {}, 0, 0                 # ready: when can a register be read at the earliest?
    for op, target, sources in program:
        earliest = max([start] + [ready.get(r, 0) for r in sources])
        stalls += earliest - start
        start = earliest + 1                        # one instruction begins per cycle
        if target:
            if forwarding:
                ready[target] = start + (1 if op == "load" else 0)      # loaded data come one cycle later
            else:
                ready[target] = start + 2           # only after writing back
    return len(program) + stages - 1 + stalls, stalls
# @@ end


# @@ examples
independent = [("add", f"r{i}", ["r9"]) for i in range(5)]
assert cycles(independent) == (9, 0)                # 5 instructions: 9 cycles, not 25

chain = [("add", "r1", ["r2"]), ("add", "r3", ["r1"]), ("add", "r4", ["r3"])]
assert cycles(chain, forwarding=False) == (11, 4)   # each waits two cycles for the one before
assert cycles(chain, forwarding=True) == (7, 0)     # results are passed on directly

load_use = [("load", "r1", ["r2"]), ("add", "r3", ["r1"]), ("add", "r5", ["r6"])]
better = [load_use[0], load_use[2], load_use[1]]    # the compiler puts something else in between
assert cycles(load_use) == (8, 1) and cycles(better) == (7, 0)
# @@ end


def amdahl(parallel, cores):
    return 1 / ((1 - parallel) + parallel / cores)


assert round(amdahl(0.95, 8), 1) == 5.9 and round(amdahl(0.95, 10**9)) == 20
print("all checks passed")
