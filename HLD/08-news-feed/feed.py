import heapq
from collections import defaultdict, deque


# @@ feed
class Feed:
    def __init__(self, celebrity_from=1000, keep=500):
        self.celebrity_from, self.posts, self.next_id, self.writes = celebrity_from, {}, 1, 0
        self.followers, self.follows = defaultdict(set), defaultdict(set)
        self.own = defaultdict(list)                            # posts per author
        self.lists = defaultdict(lambda: deque(maxlen=keep))    # prepared feed: IDs only

    def follow(self, user, author):
        self.followers[author].add(user)
        self.follows[user].add(author)

    def is_celebrity(self, author):
        return len(self.followers[author]) >= self.celebrity_from

    def post(self, author, text):
        number, self.next_id = self.next_id, self.next_id + 1   # rises with time
        self.posts[number] = (author, text)
        self.own[author].append(number)
        if not self.is_celebrity(author):                       # fan-out on write
            for user in self.followers[author]:
                self.lists[user].append(number)
                self.writes += 1
        return number

    def read(self, user, before=None, limit=10):
        before = before or self.next_id
        sources = [self.lists[user], self.own[user]]
        sources += [self.own[a] for a in self.follows[user] if self.is_celebrity(a)]        # fan-out on read
        ids = {n for source in sources for n in source if n < before and n in self.posts}   # deleted: gone
        return heapq.nlargest(limit, ids)                       # the smallest of them is the next cursor
# @@ end


# @@ check
f = Feed(celebrity_from=1000)
for i in range(5000):
    f.follow(f"user{i}", "star")
f.follow("user1", "friend")

first = f.post("friend", "hello")
big = f.post("star", "new film")
mine = f.post("user1", "my own")
assert f.writes == 1                                    # not 5,001
assert f.read("user1") == [mine, big, first]            # merged, newest first
assert f.read("user2") == [big]

numbers = [f.post("friend", f"post {i}") for i in range(25)]
page1 = f.read("user1")
f.post("friend", "arrives while reading")
page2 = f.read("user1", before=page1[-1])
assert page1 + page2 == numbers[::-1][:20]              # no duplicate, no gap
del f.posts[big]
assert big not in f.read("user2")
# @@ end
print("all checks passed")
