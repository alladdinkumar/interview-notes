#include <algorithm>
#include <cassert>
#include <cstdio>
#include <functional>
#include <memory>
#include <string>
#include <vector>

// @@ strategy
using Price = std::function<int(int hours)>;            // in modern C++ often a function is enough

int bill(int hours, const Price& price) { return price(hours); }

const Price hourly = [](int h) { return h * 20; };
const Price capped = [](int h) { return std::min(h * 20, 100); };
// @@ end

// @@ observer
class Runner {
public:
    using Listener = std::function<void(const std::string& test, bool passed)>;
    int listen(Listener l) { listeners_.push_back({++last_, std::move(l)}); return last_; }
    void forget(int id) { std::erase_if(listeners_, [id](const auto& x) { return x.first == id; }); }
    void finished(const std::string& test, bool passed) {
        auto copy = listeners_;                         // someone may sign off while we notify
        for (auto& [id, l] : copy) l(test, passed);
    }
private:
    std::vector<std::pair<int, Listener>> listeners_;
    int last_ = 0;
};
// @@ end

// @@ command
struct Command { std::function<void()> execute, undo; };

class History {
public:
    void run(Command c) { c.execute(); done_.push_back(std::move(c)); undone_.clear(); }
    bool undo() {
        if (done_.empty()) return false;
        done_.back().undo();
        undone_.push_back(std::move(done_.back())); done_.pop_back();
        return true;
    }
    bool redo() {
        if (undone_.empty()) return false;
        undone_.back().execute();
        done_.push_back(std::move(undone_.back())); undone_.pop_back();
        return true;
    }
private:
    std::vector<Command> done_, undone_;
};
// @@ end

int main() {
    assert(bill(8, hourly) == 160 && bill(8, capped) == 100);

    Runner runner;
    int failed = 0, all = 0;
    int id = runner.listen([&](const std::string&, bool ok) { failed += !ok; });
    runner.listen([&](const std::string&, bool) { ++all; });
    runner.finished("login", true); runner.finished("cart", false);
    runner.forget(id);
    runner.finished("pay", false);
    assert(failed == 1 && all == 3);

    std::string text;
    History h;
    auto type = [&](char c) { return Command{[&text, c] { text += c; }, [&text] { text.pop_back(); }}; };
    h.run(type('a')); h.run(type('b'));
    assert(h.undo() && text == "a" && h.redo() && text == "ab");
    h.undo(); h.run(type('c'));
    assert(text == "ac" && !h.redo());                  // a new command empties the redo stack
    std::puts("ok");
}
