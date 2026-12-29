#include <algorithm>
#include <atomic>
#include <cassert>
#include <cstdio>
#include <functional>
#include <memory>
#include <mutex>
#include <random>
#include <string>
#include <thread>
#include <unordered_map>
#include <vector>

// @@ bucket
class TokenBucket {
public:
    TokenBucket(double rate, double capacity, double now)
        : rate_(rate), capacity_(capacity), tokens_(capacity), at_(now) {}

    /// 0 = allowed. Otherwise the seconds until the next token.
    double take(double now) {
        std::lock_guard g(m_);
        refill(now);
        if (tokens_ < 1) return (1 - tokens_) / rate_;
        tokens_ -= 1;
        return 0;
    }
    bool full(double now) { std::lock_guard g(m_); refill(now); return tokens_ >= capacity_; }
private:
    void refill(double now) {                               // no timer: calculate what has been added
        tokens_ = std::min(capacity_, tokens_ + std::max(0.0, now - at_) * rate_);
        at_ = std::max(at_, now);
    }
    double rate_, capacity_, tokens_, at_;
    std::mutex m_;
};
// @@ end

// @@ limiter
class RateLimiter {
public:
    using Clock = std::function<double()>;                  // seconds, steady_clock in production
    RateLimiter(double rate, double capacity, Clock now)
        : rate_(rate), capacity_(capacity), now_(std::move(now)) {}

    double take(const std::string& key) {
        std::shared_ptr<TokenBucket> bucket;                // stays alive even if clean() removes it now
        {
            std::lock_guard g(m_);                          // held only for the search
            auto& slot = buckets_[key];
            if (!slot) slot = std::make_shared<TokenBucket>(rate_, capacity_, now_());
            bucket = slot;
        }
        return bucket->take(now_());
    }
    bool allow(const std::string& key) { return take(key) == 0; }

    size_t clean() {                                        // a full bucket is the same as none
        std::lock_guard g(m_);
        double now = now_();
        std::erase_if(buckets_, [&](const auto& x) { return x.second.use_count() == 1 && x.second->full(now); });
        return buckets_.size();
    }
private:
    double rate_, capacity_;
    Clock now_;
    std::mutex m_;
    std::unordered_map<std::string, std::shared_ptr<TokenBucket>> buckets_;
};
// @@ end

int main() {
    double time = 0;
    RateLimiter l(2, 5, [&] { return time; });              // 2 per second, burst of 5
    for (int i = 0; i < 5; ++i) assert(l.allow("asha"));
    assert(l.take("asha") == 0.5 && l.allow("ravi"));       // refused with waiting time, ravi is independent
    time = 0.4; assert(!l.allow("asha"));
    time = 0.5; assert(l.allow("asha") && !l.allow("asha"));
    time = 1000; int n = 0;
    while (l.allow("asha")) ++n;
    assert(n == 5);                                         // a long pause does not give more than the capacity
    assert(l.clean() == 1);                                 // ravi's bucket is full again: removed

    std::mt19937 rng(1);                                    // property: never more than capacity + rate * time
    time = 0;
    RateLimiter p(2, 5, [&] { return time; });
    for (int i = 0, allowed = 0; i < 20000; ++i) {
        time += (rng() % 100) / 100.0 * (rng() % 5 == 0);
        allowed += p.allow("x");
        assert(allowed <= 5 + 2 * time + 1e-6);
    }

    RateLimiter shared(1, 100, [] { return 0.0; });
    std::atomic<int> ok{0};
    std::vector<std::thread> threads;
    for (int t = 0; t < 8; ++t) threads.emplace_back([&] { for (int i = 0; i < 1000; ++i) ok += shared.allow("k"); });
    for (auto& t : threads) t.join();
    assert(ok == 100);
    std::puts("ok");
}
