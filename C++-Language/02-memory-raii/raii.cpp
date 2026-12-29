#include <algorithm>
#include <cassert>
#include <cstdio>
#include <functional>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

std::vector<std::string> events;

// @@ guard
class Connection {                                          // a resource that has to be closed
public:
    explicit Connection(std::string n) : name_(std::move(n)) { events.push_back("open " + name_); }
    ~Connection() { events.push_back("close " + name_); }
    Connection(const Connection&) = delete;                 // exactly one owner
    Connection& operator=(const Connection&) = delete;
private:
    std::string name_;
};

void work(bool fail) {
    Connection db("db"), cache("cache");
    if (fail) throw std::runtime_error("broken");           // both are closed all the same
    events.push_back("work");
}
// @@ end

// @@ buffer
class Buffer {
public:
    explicit Buffer(size_t n) : size_(n), data_(new char[n]{}) {}
    ~Buffer() { delete[] data_; }                                               // 1 destructor
    Buffer(const Buffer& o) : size_(o.size_), data_(new char[o.size_]) {        // 2 copy: own memory
        std::copy(o.data_, o.data_ + size_, data_);
    }
    Buffer(Buffer&& o) noexcept                                                 // 3 move: take it over
        : size_(std::exchange(o.size_, 0)), data_(std::exchange(o.data_, nullptr)) {}
    Buffer& operator=(Buffer o) noexcept {                                      // 4 and 5: copy and swap
        std::swap(size_, o.size_);
        std::swap(data_, o.data_);
        return *this;                                                           // o releases the old memory
    }
    char& operator[](size_t i) { return data_[i]; }
    size_t size() const { return size_; }
private:
    size_t size_;                                                               // declared first: set first
    char* data_;
};
// @@ end

int main() {
    // @@ order
    work(false);
    assert((events == std::vector<std::string>{"open db", "open cache", "work", "close cache", "close db"}));
    events.clear();
    try { work(true); } catch (const std::runtime_error&) { events.push_back("caught"); }
    assert((events == std::vector<std::string>{"open db", "open cache", "close cache", "close db", "caught"}));
    // @@ end

    Buffer a(3);
    a[0] = 'x';
    Buffer b = a;                                           // copy
    b[0] = 'y';
    assert(a[0] == 'x' && b[0] == 'y');
    Buffer c = std::move(a);                                // move: a is empty now
    assert(c[0] == 'x' && a.size() == 0);
    b = c;
    Buffer& same = b;
    b = same;                                               // self-assignment does no harm
    assert(b[0] == 'x' && c[0] == 'x' && b.size() == 3);
    std::puts("ok");
}
