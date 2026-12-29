#include <algorithm>
#include <cassert>
#include <cstdio>
#include <list>
#include <memory>
#include <mutex>
#include <optional>
#include <random>
#include <stdexcept>
#include <string>
#include <thread>
#include <unordered_map>
#include <vector>

// @@ lru
template <class K, class V> class LruCache {
public:
    explicit LruCache(size_t capacity) : capacity_(capacity) {
        if (capacity == 0) throw std::invalid_argument("capacity");
    }
    std::optional<V> get(const K& key) {
        auto it = where_.find(key);
        if (it == where_.end()) return std::nullopt;
        items_.splice(items_.begin(), items_, it->second);      // to the front, only pointers change
        return it->second->second;
    }
    void put(const K& key, V value) {
        if (auto it = where_.find(key); it != where_.end()) {   // known: update, nobody has to go
            it->second->second = std::move(value);
            items_.splice(items_.begin(), items_, it->second);
            return;
        }
        if (items_.size() == capacity_) {
            where_.erase(items_.back().first);                  // this is why the list stores the key too
            items_.pop_back();
        }
        items_.emplace_front(key, std::move(value));
        where_[key] = items_.begin();
    }
    size_t size() const { return items_.size(); }
private:
    size_t capacity_;
    std::list<std::pair<K, V>> items_;                          // front: used last
    std::unordered_map<K, typename std::list<std::pair<K, V>>::iterator> where_;
};
// @@ end

// @@ sharded
template <class K, class V> class ShardedCache {
public:
    ShardedCache(size_t shards, size_t capacity_each) {
        for (size_t i = 0; i < shards; ++i) shards_.push_back(std::make_unique<Shard>(capacity_each));
    }
    std::optional<V> get(const K& k) { auto& s = shard(k); std::lock_guard g(s.m); return s.cache.get(k); }
    void put(const K& k, V v) { auto& s = shard(k); std::lock_guard g(s.m); s.cache.put(k, std::move(v)); }
private:
    struct Shard { explicit Shard(size_t n) : cache(n) {} std::mutex m; LruCache<K, V> cache; };
    Shard& shard(const K& k) { return *shards_[std::hash<K>{}(k) % shards_.size()]; }
    std::vector<std::unique_ptr<Shard>> shards_;                // threads rarely want the same lock
};
// @@ end

int main() {
    LruCache<std::string, int> c(2);
    c.put("a", 1); c.put("b", 2);
    assert(c.get("a") == 1);                                    // now b is the oldest
    c.put("c", 3);
    assert(!c.get("b") && c.get("a") == 1 && c.get("c") == 3);
    c.put("a", 10);
    assert(c.size() == 2 && c.get("a") == 10 && c.get("c") == 3);

    std::mt19937 rng(1);                                        // random operations against a simple model
    LruCache<int, int> real(5);
    std::vector<std::pair<int, int>> model;                     // front: used last
    for (int i = 0; i < 20000; ++i) {
        int key = static_cast<int>(rng() % 12);
        auto it = std::find_if(model.begin(), model.end(), [&](auto& p) { return p.first == key; });
        if (rng() % 2) {
            if (it != model.end()) model.erase(it); else if (model.size() == 5) model.pop_back();
            model.insert(model.begin(), {key, i});
            real.put(key, i);
        } else {
            std::optional<int> expected;
            if (it != model.end()) { auto p = *it; expected = p.second; model.erase(it); model.insert(model.begin(), p); }
            assert(real.get(key) == expected);
        }
        assert(real.size() == model.size());
    }

    ShardedCache<int, int> shared(8, 50);
    std::vector<std::thread> threads;
    for (int t = 0; t < 4; ++t)
        threads.emplace_back([&] { for (int i = 0; i < 20000; ++i) { shared.put(i % 300, i % 300 * 2); auto v = shared.get(i % 300); assert(!v || *v == i % 300 * 2); } });
    for (auto& t : threads) t.join();
    std::puts("ok");
}
