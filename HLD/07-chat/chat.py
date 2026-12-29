import random


# @@ chat
class Chat:
    def __init__(self):
        self.messages, self.known, self.online = {}, {}, {}     # table, client IDs, directory

    def send(self, conversation, client_id, text, members):
        if client_id in self.known:                     # sent again because the confirmation was lost
            return self.known[client_id]
        log = self.messages.setdefault(conversation, [])
        number = len(log) + 1                           # one place gives the number: clear order
        log.append((number, text))                      # 1. store
        self.known[client_id] = number
        for member in members:                          # 2. deliver, may fail without harm
            if member in self.online:
                self.online[member].receive(number, text)
        return number                                   # 3. confirm to the sender

    def after(self, conversation, number):
        return self.messages.get(conversation, [])[number:]


class Client:
    def __init__(self, loss=0.0):
        self.seen, self.loss = {}, loss

    def receive(self, number, text):
        if random.random() >= self.loss:                # the network may lose it
            self.seen[number] = text

    def last_complete(self):
        n = 0
        while n + 1 in self.seen:
            n += 1
        return n                                        # up to here there is no gap

    def catch_up(self, chat, conversation):
        self.seen.update(chat.after(conversation, self.last_complete()))
# @@ end


# @@ check
random.seed(3)
chat, asha, ravi = Chat(), Client(loss=0.3), Client()
chat.online = {"asha": asha}                                    # ravi is offline
for i in range(1, 201):
    chat.send("c1", f"id-{i}", f"text {i}", ["asha", "ravi"])
    if i % 10 == 0:
        assert chat.send("c1", f"id-{i}", f"text {i}", ["asha", "ravi"]) == i       # repeated: no second entry

assert 0 < len(asha.seen) < 200 and not ravi.seen
for client in (asha, ravi):
    client.catch_up(chat, "c1")
    assert [client.seen[n] for n in sorted(client.seen)] == [f"text {i}" for i in range(1, 201)]
# @@ end
print("all checks passed")
