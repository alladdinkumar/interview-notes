#include <cassert>
#include <concepts>
#include <cstdio>
#include <stdexcept>
#include <string>
#include <type_traits>
#include <vector>

// @@ basics
template <std::totally_ordered T>                       // concept: T can be compared
const T& larger(const T& a, const T& b) { return a < b ? b : a; }

template <class T, size_t Capacity> class Stack {       // type and value as parameters
public:
    void push(T x) { if (n_ == Capacity) throw std::overflow_error("full"); data_[n_++] = std::move(x); }
    T pop() { if (n_ == 0) throw std::underflow_error("empty"); return std::move(data_[--n_]); }
    size_t size() const { return n_; }
private:
    T data_[Capacity]{};
    size_t n_ = 0;
};

template <class T> struct Name { static std::string get() { return "something"; } };
template <> struct Name<int> { static std::string get() { return "int"; } };                    // full
template <class T> struct Name<T*> {                                                            // partial
    static std::string get() { return "pointer to " + Name<T>::get(); }
};
// @@ end

// @@ variadic
template <class... Ts> auto sum(Ts... xs) { return (xs + ... + 0); }        // fold expression

template <class T> std::string to_text(const T& x) {
    if constexpr (std::is_arithmetic_v<T>) return std::to_string(x);        // other branch is not compiled
    else if constexpr (requires { x.begin(); x.end(); } && !std::is_convertible_v<T, std::string>) {
        std::string s = "[";
        for (const auto& e : x) s += to_text(e) + " ";
        return s + "]";
    }
    else return x;
}
// @@ end

// @@ crtp
template <class Self> struct Comparable {               // the base knows the derived type
    bool less(const Self& other) const { return static_cast<const Self&>(*this).key() < other.key(); }
};
struct Test : Comparable<Test> {                        // no vtable, the call can be inlined
    int priority;
    explicit Test(int p) : priority(p) {}
    int key() const { return priority; }
};
// @@ end

// @@ constraint
template <class T, std::enable_if_t<std::is_integral_v<T>, int> = 0>
bool even_old(T x) { return x % 2 == 0; }               // before C++20

template <std::integral T> bool even(T x) { return x % 2 == 0; }            // today
bool even(auto) = delete;                               // everything else: a clear refusal
// @@ end

int main() {
    assert(larger(3, 7) == 7 && larger(std::string("a"), std::string("b")) == "b");
    Stack<std::string, 2> s;
    s.push("x"); s.push("y");
    try { s.push("z"); assert(false); } catch (const std::overflow_error&) {}
    assert(s.pop() == "y" && s.size() == 1);
    assert(Name<int>::get() == "int" && Name<double>::get() == "something");
    assert(Name<int**>::get() == "pointer to pointer to int");
    assert(sum() == 0 && sum(1, 2, 3) == 6 && sum(1, 2.5) == 3.5);
    assert(to_text(5) == "5" && to_text(std::vector{1, 2}) == "[1 2 ]" && to_text(std::string("a")) == "a");
    assert(Test(1).less(Test(2)) && !Test(2).less(Test(1)));
    static_assert(sizeof(Test) == sizeof(int));
    assert(even_old(4) && !even(7));
    std::puts("ok");
}
