#include <algorithm>
#include <array>
#include <atomic>
#include <cassert>
#include <cstdio>
#include <functional>
#include <map>
#include <mutex>
#include <optional>
#include <set>
#include <thread>
#include <vector>

// @@ types
enum Size { Bike, Car, Truck };                                     // order matters: small to large

struct Ticket { int id; int spot; Size size; long entered; };       // times in minutes

struct FeeRule { virtual ~FeeRule() = default; virtual int fee(long minutes, Size size) const = 0; };

struct Hourly : FeeRule {                                           // each started hour, limit per day
    int fee(long minutes, Size size) const override {
        static constexpr std::array rate{10, 20, 50};
        long days = minutes / 1440, hours = (minutes % 1440 + 59) / 60;
        return static_cast<int>(rate[size] * (days * 8 + std::min(hours, 8L)));
    }
};
// @@ end

// @@ lot
class ParkingLot {
public:
    using Clock = std::function<long()>;
    ParkingLot(std::vector<Size> spots, const FeeRule& rule, Clock now)
        : spots_(std::move(spots)), rule_(rule), now_(std::move(now)) {
        for (int i = 0; i < static_cast<int>(spots_.size()); ++i) free_[spots_[i]].insert(i);
    }

    std::optional<Ticket> enter(Size vehicle) {
        std::lock_guard g(m_);                                      // find AND occupy in one step
        for (int s = vehicle; s <= Truck; ++s) {                    // own size first, then larger
            if (free_[s].empty()) continue;
            int spot = *free_[s].begin();                           // smallest number: nearest to the gate
            free_[s].erase(free_[s].begin());
            Ticket t{++last_, spot, vehicle, now_()};
            inside_[t.id] = t;
            return t;
        }
        return std::nullopt;                                        // full: expected, so no exception
    }

    std::optional<int> leave(int ticket) {
        std::lock_guard g(m_);
        auto it = inside_.find(ticket);
        if (it == inside_.end()) return std::nullopt;               // unknown or already used
        Ticket t = it->second;
        inside_.erase(it);
        free_[spots_[t.spot]].insert(t.spot);
        return rule_.fee(now_() - t.entered, t.size);
    }

    size_t free(Size s) const { std::lock_guard g(m_); return free_[s].size(); }
    bool consistent() const {                                       // invariant: free + occupied = all
        std::lock_guard g(m_);
        return free_[0].size() + free_[1].size() + free_[2].size() + inside_.size() == spots_.size();
    }
private:
    std::vector<Size> spots_;
    std::array<std::set<int>, 3> free_;                             // free spots per size
    std::map<int, Ticket> inside_;
    const FeeRule& rule_;
    Clock now_;
    int last_ = 0;
    mutable std::mutex m_;
};
// @@ end

int main() {
    Hourly rule;
    assert(rule.fee(0, Car) == 0 && rule.fee(1, Car) == 20 && rule.fee(60, Car) == 20 && rule.fee(61, Car) == 40);
    assert(rule.fee(10 * 60, Car) == 160 && rule.fee(1440 + 1, Car) == 180);

    long time = 0;
    ParkingLot lot({Bike, Car, Car, Truck}, rule, [&] { return time; });
    auto a = lot.enter(Car), b = lot.enter(Car), c = lot.enter(Car);
    assert(a->spot == 1 && b->spot == 2 && c->spot == 3);           // the third car takes the truck spot
    assert(!lot.enter(Car) && !lot.enter(Truck) && lot.enter(Bike)->spot == 0);
    time = 90;
    assert(lot.leave(a->id) == 40 && !lot.leave(a->id));            // the second time: refused
    assert(lot.enter(Car)->spot == 1 && lot.consistent());

    ParkingLot busy(std::vector<Size>(100, Car), rule, [] { return 0L; });
    std::atomic<int> let_in{0};
    std::array<std::atomic<int>, 100> used{};
    std::vector<std::thread> gates;
    for (int g = 0; g < 8; ++g)
        gates.emplace_back([&] { for (int i = 0; i < 100; ++i) if (auto t = busy.enter(Car)) { ++let_in; ++used[t->spot]; } });
    for (auto& g : gates) g.join();
    assert(let_in == 100 && busy.free(Car) == 0 && busy.consistent());
    for (auto& u : used) assert(u == 1);                            // no spot given twice
    std::puts("ok");
}
