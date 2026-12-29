#include <cassert>
#include <cstdio>
#include <string>
#include <utility>
#include <vector>

// @@ counter
int copies = 0, moves = 0;

template <bool Safe> struct Item {                      // Safe: is moving noexcept?
    std::string data = "a long text that needs memory on the heap";
    Item() = default;
    Item(const Item& o) : data(o.data) { ++copies; }
    Item(Item&& o) noexcept(Safe) : data(std::move(o.data)) { ++moves; }
    Item& operator=(const Item&) = default;
};
using Good = Item<true>;
using Bad = Item<false>;
// @@ end

Good make() { Good g; g.data += "!"; return g; }

struct Keeper {
    Good item;
    explicit Keeper(Good g) : item(std::move(g)) {}     // keeps the value: by value, then move
};

// @@ forward
std::string kind(const std::string&) { return "copy"; }
std::string kind(std::string&&) { return "move"; }

template <class T> std::string without(T&& x) { return kind(x); }                       // x has a name: lvalue
template <class T> std::string with(T&& x) { return kind(std::forward<T>(x)); }         // as it came in
// @@ end

template <class T> void grow() {
    copies = moves = 0;
    std::vector<T> v(1);
    v.reserve(1);
    v.reserve(100);                                     // moves to larger memory
}

int main() {
    // @@ cases
    Good a;
    Good b = a;                 assert(copies == 1 && moves == 0);
    Good c = std::move(a);      assert(copies == 1 && moves == 1);
    copies = moves = 0;
    Good d = make();            assert(copies == 0);        // built directly at its destination
    copies = moves = 0;
    Keeper k1(b);               assert(copies == 1 && moves == 1);
    Keeper k2(std::move(b));    assert(copies == 1 && moves == 3);

    const Good fixed;
    copies = moves = 0;
    Good e = std::move(fixed);  assert(copies == 1 && moves == 0);      // const: silently copied

    grow<Good>();               assert(copies == 0 && moves == 1);
    grow<Bad>();                assert(copies == 1 && moves == 0);      // noexcept is missing: copied!
    // @@ end

    std::string s = "x";
    assert(with(s) == "copy" && with(std::string("y")) == "move" && without(std::string("y")) == "copy");

    std::vector<int> big(1'000'000, 7);
    const int* where = big.data();
    std::vector<int> taken = std::move(big);
    assert(taken.data() == where);                          // the same memory, nothing copied
    assert(c.data.size() == 41 && d.data.back() == '!' && e.data == k1.item.data && !k2.item.data.empty());
    std::puts("ok");
}
