#include <cassert>
#include <cstdio>
#include <optional>
#include <string>
#include <string_view>
#include <type_traits>
#include <vector>

// @@ passing
int by_value(int x) { x += 1; return x; }               // a copy: the caller sees nothing of it
void by_reference(int& x) { x += 1; }                   // another name for the caller's variable
void by_pointer(int* x) { if (x) *x += 1; }             // may be "nothing"
size_t length(const std::string& s) { return s.size(); }        // read without copying
bool is_test(std::string_view name) { return name.starts_with("test_"); }

std::optional<int> find(const std::vector<int>& v, int wanted) {        // "perhaps no result" as a type
    for (size_t i = 0; i < v.size(); ++i) if (v[i] == wanted) return static_cast<int>(i);
    return std::nullopt;
}
// @@ end

// @@ const
constexpr int square(int x) { return x * x; }
static_assert(square(12) == 144);                       // checked while compiling

class Account {
public:
    explicit Account(int start) : balance_(start) {}
    int balance() const { return balance_; }            // promises: changes nothing
    void deposit(int n) { balance_ += n; }
private:
    int balance_;
};
// @@ end

int calls() { static int n = 0; return ++n; }           // one variable for all calls

int main() {
    int a = 5;
    assert(by_value(a) == 6 && a == 5);
    by_reference(a); by_pointer(&a); by_pointer(nullptr); assert(a == 7);
    assert(length("lamp") == 4 && is_test("test_login") && !is_test("login"));
    assert(find({4, 5, 6}, 6) == 2 && !find({4}, 9));

    const Account c(10);
    assert(c.balance() == 10);                          // c.deposit(1) would not compile
    calls(); calls(); assert(calls() == 3);

    // @@ init
    int n{3};                                           // int n{3.7} is an error, int n = 3.7 gives 3
    std::vector<int> two{5, 1}, five(5, 1);             // elements 5 and 1 / five times 1
    assert(n == 3 && two.size() == 2 && five.size() == 5);

    std::vector<std::string> names{"asha"};
    auto copy = names[0];                               // auto drops the reference: this is a copy
    const auto& same = names[0];
    copy += "!";
    assert(names[0] == "asha" && &same == &names[0]);
    static_assert(!std::is_convertible_v<int, Account>);    // thanks to explicit
    // @@ end
    std::puts("ok");
}
