#include <algorithm>
#include <cassert>
#include <cstdio>
#include <functional>
#include <map>
#include <numeric>
#include <queue>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

// @@ split
using Shares = std::vector<long>;                           // amounts in the smallest unit
using Split = std::function<Shares(long amount, size_t people)>;

Split equal() {
    return [](long amount, size_t n) {
        Shares s(n, amount / static_cast<long>(n));
        for (long i = 0; i < amount % static_cast<long>(n); ++i) ++s[i];        // the remainder is not lost
        return s;
    };
}
Split exact(Shares given) {
    return [given](long amount, size_t n) {
        if (given.size() != n || std::accumulate(given.begin(), given.end(), 0L) != amount)
            throw std::invalid_argument("shares do not match the amount");
        return given;
    };
}
Split percent(Shares p) {
    return [p](long amount, size_t n) {
        if (p.size() != n || std::accumulate(p.begin(), p.end(), 0L) != 100)
            throw std::invalid_argument("not 100 per cent");
        Shares s;
        for (long x : p) s.push_back(amount * x / 100);
        s[0] += amount - std::accumulate(s.begin(), s.end(), 0L);
        return s;
    };
}
// @@ end

// @@ ledger
struct Payment { std::string from, to; long amount; };

class Ledger {
public:
    void expense(const std::string& payer, long amount, const std::vector<std::string>& people,
                 const Split& split) {
        if (amount <= 0 || people.empty()) throw std::invalid_argument("expense");
        Shares shares = split(amount, people.size());       // may throw: nothing has been changed yet
        balance_[payer] += amount;
        for (size_t i = 0; i < people.size(); ++i) balance_[people[i]] -= shares[i];
    }
    long balance(const std::string& who) const {
        auto it = balance_.find(who);
        return it == balance_.end() ? 0 : it->second;
    }
    long sum() const {                                      // invariant: always 0
        long total = 0;
        for (auto& [who, b] : balance_) total += b;
        return total;
    }
    std::vector<Payment> settle() const {                   // largest debtor pays largest creditor
        std::priority_queue<std::pair<long, std::string>> gets, owes;
        for (auto& [who, b] : balance_) {
            if (b > 0) gets.push({b, who});
            if (b < 0) owes.push({-b, who});
        }
        std::vector<Payment> result;
        while (!gets.empty()) {
            auto [credit, to] = gets.top(); gets.pop();
            auto [debt, from] = owes.top(); owes.pop();
            long amount = std::min(credit, debt);
            result.push_back({from, to, amount});
            if (credit > amount) gets.push({credit - amount, to});
            if (debt > amount) owes.push({debt - amount, from});
        }
        return result;
    }
private:
    std::map<std::string, long> balance_;                   // paid minus owed
};
// @@ end

int main() {
    assert((equal()(100, 3) == Shares{34, 33, 33}) && (percent({50, 25, 25})(101, 3) == Shares{51, 25, 25}));
    Ledger l;
    l.expense("asha", 300, {"asha", "ravi", "mia"}, equal());
    l.expense("ravi", 100, {"ravi", "mia"}, exact({40, 60}));
    assert(l.balance("asha") == 200 && l.balance("ravi") == -40 && l.balance("mia") == -160);
    auto p = l.settle();
    assert(p.size() == 2 && p[0].from == "mia" && p[0].to == "asha" && p[0].amount == 160 && p[1].amount == 40);
    try { l.expense("mia", 100, {"asha", "mia"}, exact({40, 50})); assert(false); } catch (const std::invalid_argument&) {}
    assert(l.balance("mia") == -160);                       // refused: nothing changed

    std::mt19937 rng(1);
    for (int round = 0; round < 1000; ++round) {            // invariants for random groups
        Ledger g;
        std::vector<std::string> all{"a", "b", "c", "d", "e", "f"};
        for (int i = 0; i < 10; ++i) {
            std::shuffle(all.begin(), all.end(), rng);
            std::vector<std::string> some(all.begin(), all.begin() + 1 + rng() % 6);
            g.expense(all[rng() % 6], 1 + rng() % 10000, some, equal());
        }
        assert(g.sum() == 0);
        auto payments = g.settle();
        assert(payments.size() <= 5);                       // at most n - 1
        std::map<std::string, long> after;
        for (auto& who : all) after[who] = g.balance(who);
        for (auto& x : payments) { after[x.from] += x.amount; after[x.to] -= x.amount; }
        for (auto& [who, rest] : after) assert(rest == 0);
    }
    std::puts("ok");
}
