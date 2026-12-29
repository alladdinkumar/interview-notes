#include <cassert>
#include <cstdio>

// @@ manual
struct Animal;
struct Table {                                              // one per class
    int (*legs)(const Animal*);
    const char* (*sound)(const Animal*);
};

struct Animal { const Table* table; int lost_legs; };       // the vptr comes first, one per object

int dog_legs(const Animal* a) { return 4 - a->lost_legs; }
int bird_legs(const Animal*) { return 2; }
const char* woof(const Animal*) { return "woof"; }
const char* peep(const Animal*) { return "peep"; }

const Table dog{dog_legs, woof}, bird{bird_legs, peep};

int legs(const Animal* a) { return a->table->legs(a); }     // exactly what a->legs() does in C++
// @@ end

int main() {
    Animal rex{&dog, 1}, tweety{&bird, 0};
    assert(legs(&rex) == 3 && legs(&tweety) == 2);
    assert(tweety.table->sound(&tweety)[0] == 'p');
    std::puts("ok");
}
