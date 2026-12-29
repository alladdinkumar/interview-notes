import random


class BadNetwork:
    """Loses and doubles datagrams, like a poor line."""
    def __init__(self, loss, double, seed):
        self.loss, self.double, self.rng, self.sent = loss, double, random.Random(seed), 0

    def carry(self, datagram):
        self.sent += 1
        if self.rng.random() < self.loss:
            return []
        return [datagram] * (2 if self.rng.random() < self.double else 1)


# @@ reliable
class Receiver:
    def __init__(self):
        self.expected, self.delivered = 0, []

    def on_datagram(self, number, data):
        if number == self.expected:                 # new: hand it over once
            self.delivered.append(data)
            self.expected += 1
        return self.expected                        # confirm: "I have everything before this number"


def send_all(messages, network, receiver, tries=50):
    """Stop and wait: the next message goes out only after the confirmation."""
    for number, data in enumerate(messages):
        for _ in range(tries):
            confirmed = 0
            for n, d in network.carry((number, data)):
                for ack in network.carry(receiver.on_datagram(n, d)):       # the ACK can get lost too
                    confirmed = max(confirmed, ack)
            if confirmed > number:
                break                               # otherwise: timeout, send it again
        else:
            raise TimeoutError(f"message {number} could not be delivered")
# @@ end


messages = [f"part {i}" for i in range(200)]
network, receiver = BadNetwork(loss=0.2, double=0.1, seed=4), Receiver()
send_all(messages, network, receiver)
assert receiver.delivered == messages               # complete, in order, nothing twice
assert network.sent > 2 * len(messages)             # paid for with repeats
try:
    send_all(["x"], BadNetwork(loss=1, double=0, seed=1), Receiver(), tries=5)
    raise SystemExit("must fail")
except TimeoutError:
    print("200 messages needed", network.sent, "datagrams")
