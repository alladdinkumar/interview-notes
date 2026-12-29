#include <algorithm>
#include <cassert>
#include <functional>
#include <stack>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>
using namespace std;

// @@ valid-parentheses
bool isValid(const string& s) {
    const unordered_map<char, char> open{{')', '('}, {']', '['}, {'}', '{'}};
    stack<char> st;
    for (char c : s) {
        auto it = open.find(c);
        if (it == open.end()) { st.push(c); continue; }   // opening bracket
        if (st.empty() || st.top() != it->second) return false;
        st.pop();
    }
    return st.empty();                                     // nothing left open
}

// @@ min-stack
class MinStack {
    vector<pair<int, int>> st;                             // value, minimum so far
public:
    void push(int x) { st.push_back({x, st.empty() ? x : min(x, st.back().second)}); }
    void pop() { st.pop_back(); }
    int top() const { return st.back().first; }
    int getMin() const { return st.back().second; }
};

// @@ daily-temperatures
vector<int> dailyTemperatures(const vector<int>& t) {
    vector<int> answer(t.size(), 0), st;                   // st holds days still waiting
    for (int i = 0; i < (int)t.size(); ++i) {
        while (!st.empty() && t[st.back()] < t[i]) {
            answer[st.back()] = i - st.back();
            st.pop_back();
        }
        st.push_back(i);
    }
    return answer;
}

// @@ largest-rectangle
int largestRectangleArea(vector<int> h) {
    h.push_back(0);                                        // flushes the stack at the end
    vector<int> st;
    int best = 0;
    for (int i = 0; i < (int)h.size(); ++i) {
        while (!st.empty() && h[st.back()] >= h[i]) {
            int height = h[st.back()];
            st.pop_back();
            int left = st.empty() ? -1 : st.back();        // first shorter bar on the left
            best = max(best, height * (i - left - 1));
        }
        st.push_back(i);
    }
    return best;
}

// @@ eval-rpn
int evalRPN(const vector<string>& tokens) {
    const unordered_map<string, function<int(int, int)>> op{
        {"+", plus<>()}, {"-", minus<>()}, {"*", multiplies<>()}, {"/", divides<>()}};
    vector<int> st;
    for (const string& t : tokens) {
        auto it = op.find(t);
        if (it == op.end()) { st.push_back(stoi(t)); continue; }
        int b = st.back(); st.pop_back();                  // right operand comes off first
        st.back() = it->second(st.back(), b);
    }
    return st.back();
}
// @@ end

int main() {
    assert(isValid("()[]{}") && isValid("") && !isValid("(]") && !isValid("(") && !isValid(")"));
    MinStack m;
    m.push(2); m.push(0); m.push(0);
    assert(m.getMin() == 0);
    m.pop(); assert(m.getMin() == 0);
    m.pop(); assert(m.getMin() == 2 && m.top() == 2);
    assert((dailyTemperatures({73, 74, 75, 71, 69, 72, 76, 73}) == vector<int>{1, 1, 4, 2, 1, 1, 0, 0}));
    assert(dailyTemperatures({}).empty());
    assert(largestRectangleArea({2, 1, 5, 6, 2, 3}) == 10 && largestRectangleArea({2, 2, 2}) == 6 && largestRectangleArea({}) == 0);
    assert(evalRPN({"2", "1", "+", "3", "*"}) == 9 && evalRPN({"4", "13", "5", "/", "+"}) == 6 && evalRPN({"7", "-3", "/"}) == -2);
}
