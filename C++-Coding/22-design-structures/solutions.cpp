#include <algorithm>
#include <cassert>
#include <condition_variable>
#include <iterator>
#include <list>
#include <mutex>
#include <optional>
#include <queue>
#include <random>
#include <string>
#include <thread>
#include <unordered_map>
#include <utility>
#include <vector>
using namespace std;

// @@ lru
class LRUCache {
    size_t capacity;
    list<pair<int, int>> order;                             // key and value, newest first
    unordered_map<int, list<pair<int, int>>::iterator> where;
public:
    explicit LRUCache(int capacity) : capacity(capacity) {}
    int get(int key) {
        auto it = where.find(key);
        if (it == where.end()) return -1;
        order.splice(order.begin(), order, it->second);     // to the front, O(1)
        return it->second->second;
    }
    void put(int key, int value) {
        if (get(key) != -1 || where.contains(key)) {        // get also moved it to the front
            order.front().second = value;
            return;
        }
        if (order.size() == capacity) {
            where.erase(order.back().first);                // out of BOTH structures
            order.pop_back();
        }
        order.emplace_front(key, value);
        where[key] = order.begin();
    }
};

// @@ random-set
class RandomizedSet {
    vector<int> items;
    unordered_map<int, size_t> place;                       // value -> index in items
    mt19937 rng{random_device{}()};
public:
    bool insert(int x) {
        if (!place.try_emplace(x, items.size()).second) return false;
        items.push_back(x);
        return true;
    }
    bool remove(int x) {
        auto it = place.find(x);
        if (it == place.end()) return false;
        items[it->second] = items.back();                   // the last one fills the gap
        place[items.back()] = it->second;
        items.pop_back();
        place.erase(x);                                     // last: x may be the last one itself
        return true;
    }
    int getRandom() { return items[uniform_int_distribution<size_t>(0, items.size() - 1)(rng)]; }
};

// @@ time-store
class TimeMap {
    unordered_map<string, vector<pair<int, string>>> history;   // times arrive in rising order
public:
    void set(const string& key, const string& value, int time) { history[key].emplace_back(time, value); }
    string get(const string& key, int time) const {
        auto it = history.find(key);
        if (it == history.end()) return "";
        auto later = upper_bound(it->second.begin(), it->second.end(), time,
                                 [](int t, const auto& entry) { return t < entry.first; });
        return later == it->second.begin() ? "" : prev(later)->second;
    }
};

// @@ blocking-queue
template <class T>
class BlockingQueue {
    queue<T> items;
    const size_t capacity;
    bool closed = false;
    mutex m;
    condition_variable notEmpty, notFull;
public:
    explicit BlockingQueue(size_t capacity) : capacity(capacity) {}
    bool put(T item) {                                      // false: the queue was closed
        {
            unique_lock lock(m);
            notFull.wait(lock, [&] { return items.size() < capacity || closed; });   // contains the loop
            if (closed) return false;
            items.push(move(item));
        }
        notEmpty.notify_one();
        return true;
    }
    optional<T> get() {                                     // nothing: closed and empty
        optional<T> item;
        {
            unique_lock lock(m);
            notEmpty.wait(lock, [&] { return !items.empty() || closed; });
            if (items.empty()) return nullopt;
            item = move(items.front());
            items.pop();
        }
        notFull.notify_one();
        return item;
    }
    void close() {
        { lock_guard lock(m); closed = true; }
        notEmpty.notify_all();
        notFull.notify_all();
    }
};
// @@ end

int main() {
    LRUCache c(2);
    c.put(1, 1); c.put(2, 2);
    assert(c.get(1) == 1);
    c.put(3, 3);                                            // 2 is the oldest now
    assert(c.get(2) == -1 && c.get(1) == 1 && c.get(3) == 3);
    c.put(1, -1); c.put(1, 10);                             // the value -1 must not confuse it
    c.put(4, 4);
    assert(c.get(3) == -1 && c.get(1) == 10 && c.get(4) == 4);
    RandomizedSet s;
    assert(s.insert(1) && !s.insert(1) && s.insert(2) && s.remove(1) && !s.remove(1) && s.getRandom() == 2 && s.remove(2) && s.insert(2));
    TimeMap t;
    t.set("a", "x", 1); t.set("a", "y", 4);
    assert(t.get("a", 0).empty() && t.get("a", 1) == "x" && t.get("a", 3) == "x" && t.get("a", 9) == "y" && t.get("b", 1).empty());
    BlockingQueue<int> q(2);
    vector<vector<int>> got(3);
    vector<thread> consumers, producers;
    for (auto& mine : got) consumers.emplace_back([&] { while (auto x = q.get()) mine.push_back(*x); });
    for (int k = 0; k < 3; ++k) producers.emplace_back([&, k] { for (int i = 0; i < 1000; ++i) q.put(k * 1000 + i); });
    for (auto& th : producers) th.join();
    q.close();
    for (auto& th : consumers) th.join();
    vector<int> all;
    for (auto& mine : got) all.insert(all.end(), mine.begin(), mine.end());
    sort(all.begin(), all.end());
    assert(all.size() == 3000 && all.front() == 0 && all.back() == 2999 && unique(all.begin(), all.end()) == all.end());
    assert(!q.put(1) && !q.get());
}
