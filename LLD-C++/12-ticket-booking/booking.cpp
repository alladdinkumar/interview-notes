#include <atomic>
#include <cassert>
#include <cstdio>
#include <functional>
#include <map>
#include <mutex>
#include <optional>
#include <string>
#include <thread>
#include <vector>

// @@ show
class Show {
public:
    using Clock = std::function<long()>;                        // seconds
    Show(int seats, long hold_time, Clock now) : seats_(seats), hold_time_(hold_time), now_(std::move(now)) {}

    std::optional<int> hold(const std::vector<int>& wanted) {   // all or none
        std::lock_guard g(m_);                                  // one lock per show
        for (int s : wanted)
            if (s < 0 || s >= static_cast<int>(seats_.size()) || !is_free(seats_[s])) return std::nullopt;
        ++last_;
        for (int s : wanted) seats_[s] = {last_, now_() + hold_time_, false};
        holds_[last_] = wanted;
        return last_;
    }
    bool confirm(int hold) {                                    // after payment: check AGAIN
        std::lock_guard g(m_);
        auto it = holds_.find(hold);
        if (it == holds_.end()) return false;
        for (int s : it->second) {
            bool mine = seats_[s].hold == hold;                 // also if expired, as long as nobody took it
            if (!mine && !is_free(seats_[s])) { release(it); return false; }        // caller must refund
        }
        for (int s : it->second) seats_[s] = {hold, 0, true};
        holds_.erase(it);
        return true;
    }
    void cancel(int hold) {
        std::lock_guard g(m_);
        if (auto it = holds_.find(hold); it != holds_.end()) release(it);
    }
    int free() const {
        std::lock_guard g(m_);
        int n = 0;
        for (auto& s : seats_) n += is_free(s);
        return n;
    }
private:
    struct Seat { int hold = 0; long until = 0; bool sold = false; };
    bool is_free(const Seat& s) const { return !s.sold && s.until <= now_(); }      // expiry needs no timer
    void release(std::map<int, std::vector<int>>::iterator it) {
        for (int s : it->second) if (seats_[s].hold == it->first && !seats_[s].sold) seats_[s] = {};
        holds_.erase(it);
    }
    std::vector<Seat> seats_;
    std::map<int, std::vector<int>> holds_;
    long hold_time_; Clock now_;
    int last_ = 0;
    mutable std::mutex m_;
};
// @@ end

int main() {
    long time = 0;
    Show show(10, 300, [&] { return time; });
    auto asha = show.hold({3, 4});
    assert(asha && !show.hold({4, 5}) && show.free() == 8);         // 5 stays free: all or none
    assert(show.confirm(*asha) && !show.confirm(*asha));            // twice: refused

    auto slow = show.hold({5});
    time = 299; assert(!show.hold({5}));
    time = 300; auto quick = show.hold({5});                        // expired: somebody else takes it
    assert(quick && !show.confirm(*slow) && show.confirm(*quick));

    auto late = show.hold({6});
    time = 900; assert(show.confirm(*late));                        // expired, but nobody else wanted it
    auto off = show.hold({7, 8}); show.cancel(*off);
    assert(show.free() == 6 && !show.hold({10}));

    Show popular(100, 300, [] { return 0L; });
    std::atomic<int> winners{0};
    std::vector<std::thread> threads;
    for (int t = 0; t < 16; ++t)
        threads.emplace_back([&, t] {
            std::vector<int> pair = t % 2 ? std::vector{0, 1} : std::vector{1, 0};
            if (auto h = popular.hold(pair); h && popular.confirm(*h)) ++winners;
        });
    for (auto& t : threads) t.join();
    assert(winners == 1 && popular.free() == 98);
    std::puts("ok");
}
