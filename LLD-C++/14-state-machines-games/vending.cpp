#include <cassert>
#include <climits>
#include <cstdio>
#include <map>
#include <memory>
#include <optional>
#include <random>
#include <string>
#include <vector>

// @@ change
using Coins = std::map<int, int>;                           // value -> number

/// Fewest coins from a limited stock. nullopt: not possible exactly.
std::optional<Coins> change(int amount, const Coins& stock) {
    std::vector<int> fewest(amount + 1, INT_MAX);
    std::vector<Coins> used(amount + 1);
    fewest[0] = 0;
    for (auto [value, count] : stock)
        for (int k = 0; k < count; ++k)                     // every single coin at most once
            for (int a = amount; a >= value; --a)
                if (fewest[a - value] != INT_MAX && fewest[a - value] + 1 < fewest[a]) {
                    fewest[a] = fewest[a - value] + 1;
                    used[a] = used[a - value];
                    ++used[a][value];
                }
    if (fewest[amount] == INT_MAX) return std::nullopt;
    return used[amount];
}
// @@ end

// @@ states
class Machine;
struct State {                                              // each state answers every event
    virtual ~State() = default;
    virtual std::string coin(Machine&, int) { return "refused"; }
    virtual std::string choose(Machine&, const std::string&) { return "refused"; }
    virtual std::string cancel(Machine&) { return "nothing to cancel"; }
};
struct Waiting : State { std::string coin(Machine&, int) override; };
struct HasMoney : State {
    std::string coin(Machine&, int) override;
    std::string choose(Machine&, const std::string&) override;
    std::string cancel(Machine&) override;
};

class Machine {
public:
    struct Product { int price, count; };
    std::map<std::string, Product> products;
    Coins box, inserted;
    int credit = 0, returned = 0;

    Machine() { go<Waiting>(); }
    std::string coin(int v) { return state_->coin(*this, v); }
    std::string choose(const std::string& p) { return state_->choose(*this, p); }
    std::string cancel() { return state_->cancel(*this); }
    template <class S> void go() { static S one; state_ = &one; }       // states without data can be shared
    int cash() const { int sum = 0; for (auto [v, n] : box) sum += v * n; return sum; }
private:
    State* state_ = nullptr;
};

std::string Waiting::coin(Machine& m, int v) { m.go<HasMoney>(); return m.coin(v); }
std::string HasMoney::coin(Machine& m, int v) { m.credit += v; ++m.inserted[v]; ++m.box[v]; return "ok"; }

std::string HasMoney::choose(Machine& m, const std::string& name) {
    auto it = m.products.find(name);
    if (it == m.products.end() || it->second.count == 0) return "sold out";
    if (m.credit < it->second.price) return "add " + std::to_string(it->second.price - m.credit);
    auto back = change(m.credit - it->second.price, m.box);
    if (!back) return "no change, exact amount please";     // check BEFORE giving out
    for (auto [v, n] : *back) { m.box[v] -= n; m.returned += v * n; }
    --it->second.count;
    m.credit = 0; m.inserted.clear();
    m.go<Waiting>();
    return name;
}
std::string HasMoney::cancel(Machine& m) {                  // the same coins back
    for (auto [v, n] : m.inserted) { m.box[v] -= n; m.returned += v * n; }
    m.credit = 0; m.inserted.clear();
    m.go<Waiting>();
    return "returned";
}
// @@ end

int main() {
    assert((change(60, {{50, 1}, {20, 3}}) == Coins{{20, 3}}));     // greedy would take 50 and fail
    assert(!change(30, {{20, 5}}) && change(0, {})->empty());

    Machine m;
    m.products = {{"tea", {30, 2}}, {"juice", {45, 1}}};
    m.box = {{10, 2}, {5, 1}};
    assert(m.choose("tea") == "refused" && m.cancel() == "nothing to cancel");
    assert(m.coin(20) == "ok" && m.choose("tea") == "add 10" && m.coin(20) == "ok");
    assert(m.choose("tea") == "tea" && m.returned == 10 && m.choose("tea") == "refused");
    m.coin(50); assert(m.choose("juice") == "juice" && m.choose("juice") == "refused");
    m.coin(50); assert(m.choose("juice") == "sold out" && m.cancel() == "returned");

    std::mt19937 rng(1);                                            // random events, the money must be right
    Machine r;
    r.products = {{"tea", {30, 500}}, {"juice", {45, 500}}};
    r.box = {{5, 10}, {10, 10}};
    int start = r.cash(), in = 0;
    const int values[] = {5, 10, 20, 50};
    for (int i = 0; i < 5000; ++i) {
        int v = values[rng() % 4];
        switch (rng() % 4) {
            case 0: case 1: if (r.coin(v) == "ok") in += v; break;
            case 2: r.choose(rng() % 2 ? "tea" : "juice"); break;
            default: if (rng() % 5 == 0) r.cancel();
        }
        assert(r.cash() == start + in - r.returned);
        for (auto [value, n] : r.box) assert(n >= 0);
    }
    std::puts("ok");
}
