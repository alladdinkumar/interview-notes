#include <cassert>
#include <cstdio>
#include <memory>
#include <string>
#include <vector>

// @@ relations
struct Vehicle { virtual ~Vehicle() = default; virtual int wheels() const = 0; };   // interface
struct Car : Vehicle { int wheels() const override { return 4; } };                 // Car ..|> Vehicle

struct Floor { int number; };
struct Attendant { std::string name; };

class ParkingLot {
public:
    explicit ParkingLot(int floors) { for (int i = 0; i < floors; ++i) floors_.push_back({i}); }
    void hire(Attendant& a) { staff_.push_back(&a); }
    int tyres(const Vehicle& v) const { return v.wheels(); }    // dependency: only used briefly
    size_t floors() const { return floors_.size(); }
private:
    std::vector<Floor> floors_;                                 // composition: destroyed with the lot
    std::vector<Attendant*> staff_;                             // aggregation: they live on
};
// @@ end

int main() {
    Attendant ravi{"Ravi"};
    {
        ParkingLot lot(3);
        lot.hire(ravi);
        assert(lot.floors() == 3 && lot.tyres(Car{}) == 4);
    }                                                           // lot and floors are gone
    assert(ravi.name == "Ravi");
    std::puts("ok");
}
