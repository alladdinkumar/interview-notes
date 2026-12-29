#include <algorithm>
#include <cassert>
#include <cmath>
#include <numeric>
#include <utility>
#include <vector>
using namespace std;

// @@ spiral
vector<int> spiralOrder(const vector<vector<int>>& m) {
    vector<int> out;
    int top = 0, bottom = (int)m.size() - 1, left = 0, right = (int)m[0].size() - 1;
    while (top <= bottom && left <= right) {
        for (int c = left; c <= right; ++c) out.push_back(m[top][c]);
        for (int r = top + 1; r <= bottom; ++r) out.push_back(m[r][right]);
        if (top < bottom && left < right) {                 // not for a single row or column
            for (int c = right - 1; c >= left; --c) out.push_back(m[bottom][c]);
            for (int r = bottom - 1; r > top; --r) out.push_back(m[r][left]);
        }
        ++top, --bottom, ++left, --right;
    }
    return out;
}

// @@ rotate
void rotateImage(vector<vector<int>>& m) {
    for (size_t r = 0; r < m.size(); ++r)
        for (size_t c = 0; c < r; ++c) swap(m[r][c], m[c][r]);   // only below the diagonal
    for (auto& row : m) reverse(row.begin(), row.end());
}

// @@ zeroes
void setZeroes(vector<vector<int>>& m) {
    int rows = (int)m.size(), cols = (int)m[0].size();
    bool firstCol = false;
    for (int r = 0; r < rows; ++r) {
        firstCol |= m[r][0] == 0;
        for (int c = 1; c < cols; ++c)
            if (m[r][c] == 0) m[r][0] = m[0][c] = 0;        // marks in the first row and column
    }
    for (int r = rows - 1; r >= 0; --r) {                   // the marks in row 0 are used last
        for (int c = 1; c < cols; ++c)
            if (m[r][0] == 0 || m[0][c] == 0) m[r][c] = 0;
        if (firstCol) m[r][0] = 0;
    }
}

// @@ power
double myPow(double x, int n) {
    unsigned left = n < 0 ? 0u - (unsigned)n : (unsigned)n; // also right for the smallest int
    double result = 1;
    for (; left; left >>= 1, x *= x)                        // x, x^2, x^4, x^8 ...
        if (left & 1) result *= x;
    return n < 0 ? 1 / result : result;
}

// @@ primes
int countPrimes(int n) {                                    // primes smaller than n
    if (n < 3) return 0;
    vector<char> prime(n, 1);
    prime[0] = prime[1] = 0;
    for (long long p = 2; p * p < n; ++p)
        if (prime[p])
            for (long long x = p * p; x < n; x += p) prime[x] = 0;
    return (int)count(prime.begin(), prime.end(), 1);
}
int myGcd(int a, int b) {
    while (b) a = exchange(b, a % b);
    return a;
}
// @@ end

int main() {
    assert((spiralOrder({{1, 2, 3}, {4, 5, 6}, {7, 8, 9}}) == vector<int>{1, 2, 3, 6, 9, 8, 7, 4, 5}));
    assert((spiralOrder({{1, 2, 3, 4}, {5, 6, 7, 8}}) == vector<int>{1, 2, 3, 4, 8, 7, 6, 5}) && (spiralOrder({{1}, {2}}) == vector<int>{1, 2}));
    vector<vector<int>> m{{1, 2, 3}, {4, 5, 6}, {7, 8, 9}}, original = m;
    rotateImage(m);
    assert((m == vector<vector<int>>{{7, 4, 1}, {8, 5, 2}, {9, 6, 3}}));
    for (int i = 0; i < 3; ++i) rotateImage(m);
    assert(m == original);
    vector<vector<int>> z{{0, 1, 2, 0}, {3, 4, 5, 2}, {1, 3, 1, 5}}, y{{1, 1, 1}, {0, 1, 2}};
    setZeroes(z);
    setZeroes(y);
    assert((z == vector<vector<int>>{{0, 0, 0, 0}, {0, 4, 5, 0}, {0, 3, 1, 0}}) && (y == vector<vector<int>>{{0, 1, 1}, {0, 0, 0}}));
    assert(myPow(2, 10) == 1024 && myPow(2, -2) == 0.25 && myPow(1, -2147483647 - 1) == 1 && fabs(myPow(2.1, 3) - 9.261) < 1e-9);
    assert(countPrimes(10) == 4 && countPrimes(2) == 0 && countPrimes(3) == 1 && countPrimes(1000) == 168);
    for (int a = 0; a < 50; ++a)
        for (int b = 0; b < 50; ++b) assert(myGcd(a, b) == gcd(a, b));
}
