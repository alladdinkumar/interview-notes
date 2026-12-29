#include <cassert>
#include <cstdio>
#include <memory>
#include <string>
#include <utility>
#include <vector>

int alive = 0;
struct Page {
    std::string name;
    explicit Page(std::string n) : name(std::move(n)) { ++alive; }
    ~Page() { --alive; }
};

// @@ unique
std::unique_ptr<Page> open(const std::string& name) { return std::make_unique<Page>(name); }

size_t title_length(const Page& p) { return p.name.size(); }        // only uses it: a reference
class Browser {
public:
    void take(std::unique_ptr<Page> p) { pages_.push_back(std::move(p)); }      // becomes the owner
    size_t count() const { return pages_.size(); }
private:
    std::vector<std::unique_ptr<Page>> pages_;
};
// @@ end

// @@ cycle
struct Employee;
struct Team { std::vector<std::shared_ptr<Employee>> members; ~Team() { --alive; } Team() { ++alive; } };
struct Employee {
    std::weak_ptr<Team> team;                       // with shared_ptr neither would ever be deleted
    Employee() { ++alive; }
    ~Employee() { --alive; }
};
// @@ end

int main() {
    {
        auto p = open("login");
        assert(title_length(*p) == 5);
        Browser b;
        b.take(std::move(p));                       // moved: p is empty now
        assert(!p && b.count() == 1 && alive == 1);
    }
    assert(alive == 0);                             // everything released without a single delete

    std::weak_ptr<Team> watcher;
    {
        auto team = std::make_shared<Team>();
        auto asha = std::make_shared<Employee>();
        team->members.push_back(asha);
        asha->team = team;
        watcher = team;
        assert(team.use_count() == 1 && asha.use_count() == 2);
        if (auto t = watcher.lock()) assert(t->members.size() == 1);        // alive: use it safely
    }
    assert(watcher.expired() && !watcher.lock() && alive == 0);

    std::string log;                                // own deleter for any resource
    { auto close = [&log](int* fd) { log += "closed " + std::to_string(*fd); delete fd; };
      std::unique_ptr<int, decltype(close)> fd(new int(7), close); }
    assert(log == "closed 7");
    static_assert(sizeof(std::unique_ptr<int>) == sizeof(int*));
    std::puts("ok");
}
