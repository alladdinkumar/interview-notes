#include <algorithm>
#include <cassert>
#include <climits>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <set>
#include <vector>

// @@ elevator
enum class Direction { Up, Down, Idle };

class Elevator {
public:
    explicit Elevator(int floor = 0) : floor_(floor) {}
    void add(int floor) { stops_.insert(floor); }

    /// One step of time: open the doors here, or move by one floor. Returns true if the doors opened.
    bool step() {
        if (stops_.erase(floor_)) { if (stops_.empty()) direction_ = Direction::Idle; return true; }
        if (stops_.empty()) { direction_ = Direction::Idle; return false; }
        bool above = *stops_.rbegin() > floor_, below = *stops_.begin() < floor_;
        if (direction_ == Direction::Idle) direction_ = above ? Direction::Up : Direction::Down;
        if (direction_ == Direction::Up && !above) direction_ = Direction::Down;        // LOOK: turn only when
        else if (direction_ == Direction::Down && !below) direction_ = Direction::Up;   // nothing is left there
        floor_ += direction_ == Direction::Up ? 1 : -1;
        return false;
    }
    /// Steps until this car could stop at `floor`.
    int cost(int floor) const {
        if (direction_ == Direction::Idle || stops_.empty()) return std::abs(floor - floor_);
        bool up = direction_ == Direction::Up;
        int turn = up ? std::max(*stops_.rbegin(), floor_) : std::min(*stops_.begin(), floor_);
        bool on_the_way = up ? floor >= floor_ : floor <= floor_;
        int way = on_the_way ? std::abs(floor - floor_) : std::abs(turn - floor_) + std::abs(turn - floor);
        return way + 2 * static_cast<int>(stops_.size());                               // each stop takes time
    }
    int floor() const { return floor_; }
    bool idle() const { return stops_.empty(); }
private:
    int floor_;
    Direction direction_ = Direction::Idle;
    std::set<int> stops_;                                   // sorted: first and last are the turning points
};
// @@ end

// @@ dispatcher
class Building {
public:
    Building(int cars, int floors) : cars_(cars), floors_(floors) {}
    size_t call(int floor) {                                // button outside: choose the cheapest car
        if (floor < 0 || floor >= floors_) return SIZE_MAX;
        auto best = std::min_element(cars_.begin(), cars_.end(),
                                     [&](auto& a, auto& b) { return a.cost(floor) < b.cost(floor); });
        best->add(floor);
        return static_cast<size_t>(best - cars_.begin());
    }
    std::vector<Elevator>& cars() { return cars_; }
private:
    std::vector<Elevator> cars_;
    int floors_;
};
// @@ end

int main() {
    Elevator e(4);
    e.add(8);
    e.step();                                               // on its way up: now on 5
    for (int f : {1, 6}) e.add(f);
    std::vector<int> order;
    for (int i = 0; i < 40 && !e.idle(); ++i) if (e.step()) order.push_back(e.floor());
    assert((order == std::vector<int>{6, 8, 1}));           // not 8, 1, 6

    Building b(2, 20);
    b.cars()[1] = Elevator(15);
    assert(b.call(3) == 0 && b.call(14) == 1 && b.call(99) == SIZE_MAX);

    std::mt19937 rng(1);                                    // random traffic: everybody is served
    Building busy(3, 30);
    std::vector<std::vector<std::pair<int, int>>> waiting(3);       // per car: floor, time of the call
    int served = 0, called = 0, longest = 0;
    for (int time = 0; time < 5000 || served < called; ++time) {
        assert(time < 6000);
        if (time < 5000 && rng() % 8 == 0) {
            int f = static_cast<int>(rng() % 30);
            waiting[busy.call(f)].push_back({f, time}); ++called;
        }
        for (size_t c = 0; c < 3; ++c) {
            auto& car = busy.cars()[c];
            bool open = car.step();
            assert(car.floor() >= 0 && car.floor() < 30);
            if (open) std::erase_if(waiting[c], [&](auto& w) {
                if (w.first != car.floor()) return false;
                ++served; longest = std::max(longest, time - w.second);
                return true;
            });
        }
    }
    assert(served == called && called > 500 && longest < 120);
    std::printf("ok, %d calls, longest wait %d steps\n", called, longest);
}
