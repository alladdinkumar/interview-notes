#include <cassert>
#include <cstdio>
#include <utility>

// @@ shared
template <class T> class Shared {
public:
    explicit Shared(T* p = nullptr) : p_(p), count_(p ? new long(1) : nullptr) {}
    ~Shared() { release(); }
    Shared(const Shared& o) : p_(o.p_), count_(o.count_) { if (count_) ++*count_; }
    Shared(Shared&& o) noexcept : p_(std::exchange(o.p_, nullptr)), count_(std::exchange(o.count_, nullptr)) {}
    Shared& operator=(Shared o) noexcept {          // copy and swap: covers copying and moving
        std::swap(p_, o.p_);
        std::swap(count_, o.count_);
        return *this;
    }
    T& operator*() const { return *p_; }
    T* operator->() const { return p_; }
    explicit operator bool() const { return p_; }
    long use_count() const { return count_ ? *count_ : 0; }
private:
    void release() {
        if (count_ && --*count_ == 0) { delete p_; delete count_; }     // the last one switches off the light
    }
    T* p_;
    long* count_;                                   // the real one: atomic, and a second counter for weak_ptr
};
// @@ end

int alive = 0;
struct Thing { int value = 5; Thing() { ++alive; } ~Thing() { --alive; } };

int main() {
    {
        Shared<Thing> a(new Thing);
        Shared<Thing> b = a, c;
        assert(a.use_count() == 2 && b->value == 5 && !c);
        c = b;
        assert(a.use_count() == 3);
        Shared<Thing> d = std::move(c);
        assert(a.use_count() == 3 && !c);
        a = Shared<Thing>(new Thing);
        assert(alive == 2 && a.use_count() == 1 && b.use_count() == 2);
        Shared<Thing>& same = a;
        a = same;
        assert(alive == 2 && a.use_count() == 1);
    }
    assert(alive == 0);
    std::puts("ok");
}
