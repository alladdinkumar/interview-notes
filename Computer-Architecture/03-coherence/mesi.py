# @@ mesi
class Line:
    """One memory line and its state in the cache of each core."""
    def __init__(self, cores):
        self.state, self.messages = ["I"] * cores, 0

    def read(self, core):
        if self.state[core] != "I":
            return "hit"
        self.messages += 1
        others = [i for i, s in enumerate(self.state) if s != "I"]
        for i in others:                            # M writes back, then all share it
            self.state[i] = "S"
        self.state[core] = "S" if others else "E"
        return "miss"

    def write(self, core):
        if self.state[core] in "ME":
            self.state[core] = "M"                  # nobody else has it: no message needed
            return "hit"
        self.messages += 1                          # tell all others: your copy is invalid
        self.state = ["I"] * len(self.state)
        self.state[core] = "M"
        return "invalidate"
# @@ end


# @@ trace
line = Line(cores=3)
steps = [(line.read, 0), (line.write, 0), (line.read, 1), (line.write, 1), (line.read, 0), (line.read, 2)]
states = []
for action, core in steps:
    action(core)
    states.append("".join(line.state))
assert states == ["EII", "MII", "SSI", "IMI", "SSI", "SSS"]

alone, together = Line(2), Line(2)
for _ in range(1000):
    alone.write(0)                                  # one core writes: silent after the first time
    together.write(0), together.write(1)            # two write in turn: a message every time
assert (alone.messages, together.messages) == (1, 2000)
# @@ end
print("all checks passed")
