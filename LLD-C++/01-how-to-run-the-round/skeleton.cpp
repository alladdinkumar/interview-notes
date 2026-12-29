#include <algorithm>
#include <cassert>
#include <cstdio>
#include <functional>
#include <map>
#include <mutex>
#include <optional>
#include <string>

// @@ values
enum class State { Free, Lent };                                    // 1. values: small, no behaviour
struct Loan { std::string book, reader; long due; };

struct FeeRule {                                                    // 2. interface: this will vary
    virtual ~FeeRule() = default;
    virtual int fee(long days_late) const = 0;
};
struct PerDay : FeeRule {
    int fee(long days_late) const override { return static_cast<int>(days_late) * 5; }
};
// @@ end

// @@ service
class Library {                                                     // 3. service: owns the state
public:
    using Clock = std::function<long()>;
    Library(const FeeRule& rule, Clock today) : rule_(rule), today_(std::move(today)) {}

    void add(const std::string& book) { std::lock_guard g(m_); books_[book] = State::Free; }

    std::optional<Loan> lend(const std::string& book, const std::string& reader) {
        std::lock_guard g(m_);                                      // check AND change under one lock
        auto it = books_.find(book);
        if (it == books_.end() || it->second == State::Lent) return std::nullopt;
        it->second = State::Lent;
        return Loan{book, reader, today_() + 14};
    }
    int give_back(const Loan& loan) {
        std::lock_guard g(m_);
        books_.at(loan.book) = State::Free;
        return rule_.fee(std::max(0L, today_() - loan.due));
    }
private:
    const FeeRule& rule_;                                           // used, not owned
    Clock today_;                                                   // from outside: testable
    std::mutex m_;
    std::map<std::string, State> books_;
};
// @@ end

int main() {
    // @@ proof
    long day = 100;                                                 // 4. proof: my own clock, no waiting
    PerDay rule;
    Library library(rule, [&] { return day; });
    library.add("Clean Code");
    auto loan = library.lend("Clean Code", "Asha");
    assert(loan && loan->due == 114);
    assert(!library.lend("Clean Code", "Ravi"));                    // invariant: one book, one reader
    assert(!library.lend("Unknown", "Ravi"));
    day = 117;
    assert(library.give_back(*loan) == 15);                         // three days late
    assert(library.lend("Clean Code", "Ravi"));
    // @@ end
    std::puts("ok");
}
