"""The rules of Kafka in memory: partitions, offsets, groups, duplicates, dead letters."""
from zlib import crc32


# @@ log
class Topic:
    def __init__(self, partitions):
        self.partitions = [[] for _ in range(partitions)]

    def send(self, key, event):
        p = crc32(key.encode()) % len(self.partitions)      # same key, same partition: order per key
        self.partitions[p].append(event)
        return p, len(self.partitions[p]) - 1               # partition and offset


class Group:
    """Each partition belongs to one member. The group remembers how far it has read."""

    def __init__(self, topic, *members):
        self.topic, self.members = topic, list(members)
        self.committed = [0] * len(topic.partitions)

    def assigned(self, member):                             # a rebalance is just: members has changed
        i = self.members.index(member)
        return [p for p in range(len(self.committed)) if p % len(self.members) == i]

    def poll(self, member):
        return [(p, offset, event) for p in self.assigned(member)
                for offset, event in enumerate(self.topic.partitions[p]) if offset >= self.committed[p]]

    def lag(self):
        return sum(len(log) - done for log, done in zip(self.topic.partitions, self.committed))
# @@ end


# @@ consumer
class Payments:
    def __init__(self):
        self.balance, self.done, self.dead_letters = {}, set(), []

    def handle(self, event):
        if event["id"] in self.done:                        # idempotent: a repeat has no effect
            return
        if not isinstance(event["amount"], int):
            raise ValueError("amount is not a number")
        self.balance[event["user"]] = self.balance.get(event["user"], 0) + event["amount"]
        self.done.add(event["id"])                          # for real: in the same database transaction


def consume(group, member, service, dies_after=None):
    for n, (p, offset, event) in enumerate(group.poll(member), 1):
        try:
            service.handle(event)
        except ValueError as why:                           # aside, so that it does not block the rest
            service.dead_letters.append((event["id"], str(why)))
        if n == dies_after:
            return                                          # processed, but not yet committed
        group.committed[p] = offset + 1
# @@ end


if __name__ == "__main__":
    # @@ checks
    topic = Topic(partitions=4)
    for i in range(40):
        topic.send(f"user{i % 5}", {"id": i, "user": f"user{i % 5}", "amount": 10})
    p1, _ = topic.send("user1", {"id": 100, "user": "user1", "amount": "ten"})
    p2, _ = topic.send("user1", {"id": 101, "user": "user1", "amount": 5})
    assert p1 == p2                                         # order holds within one key

    group, service = Group(topic, "a"), Payments()
    assert group.lag() == 42
    consume(group, "a", service, dies_after=7)              # crash between processing and commit
    assert len(service.done) == 7 and group.lag() == 36     # number 7 will come again

    group.members = ["b", "c"]                              # rebalance: two new members take over
    assert sorted(group.assigned("b") + group.assigned("c")) == [0, 1, 2, 3]
    consume(group, "b", service)
    consume(group, "c", service)
    assert group.lag() == 0
    assert service.balance == {"user0": 80, "user1": 85, "user2": 80, "user3": 80, "user4": 80}
    assert service.dead_letters == [(100, "amount is not a number")]

    group.members = list("abcdef")                          # six members, four partitions
    assert [m for m in group.members if not group.assigned(m)] == ["e", "f"]
    # @@ end
    print("ok")
