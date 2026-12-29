#include <algorithm>
#include <cassert>
#include <cctype>
#include <climits>
#include <string>
#include <utility>
#include <vector>
using namespace std;

// @@ palindrome
bool isPalindrome(const string& s) {
    auto usable = [](unsigned char c) { return isalnum(c); };
    int left = 0, right = (int)s.size() - 1;
    while (left < right) {
        if (!usable(s[left])) ++left;
        else if (!usable(s[right])) --right;
        else if (tolower((unsigned char)s[left++]) != tolower((unsigned char)s[right--])) return false;
    }
    return true;
}

// @@ reverse-words
string reverseWords(string s) {
    size_t write = 0;
    for (size_t read = 0; read < s.size(); ++read)          // keep one space between words
        if (s[read] != ' ' || (write && s[write - 1] != ' ')) s[write++] = s[read];
    if (write && s[write - 1] == ' ') --write;
    s.resize(write);
    reverse(s.begin(), s.end());                            // everything, then each word
    for (auto word = s.begin(); word != s.end();) {
        auto end = find(word, s.end(), ' ');
        reverse(word, end);
        word = end == s.end() ? end : end + 1;
    }
    return s;
}

// @@ atoi
int myAtoi(const string& s) {
    size_t i = 0;
    while (i < s.size() && s[i] == ' ') ++i;
    int sign = 1;
    if (i < s.size() && (s[i] == '+' || s[i] == '-')) sign = s[i++] == '-' ? -1 : 1;
    long long value = 0;
    for (; i < s.size() && s[i] >= '0' && s[i] <= '9'; ++i) {
        value = value * 10 + (s[i] - '0');
        if (value > INT_MAX) return sign > 0 ? INT_MAX : INT_MIN;   // check in every step
    }
    return (int)(sign * value);
}

// @@ find
int strStr(const string& text, const string& pattern) {
    if (pattern.empty()) return 0;
    vector<size_t> fits(pattern.size(), 0);                 // longest start that is also an end
    for (size_t i = 1, k = 0; i < pattern.size(); ++i) {
        while (k && pattern[i] != pattern[k]) k = fits[k - 1];
        fits[i] = k += pattern[i] == pattern[k];
    }
    for (size_t i = 0, k = 0; i < text.size(); ++i) {       // i never goes back
        while (k && text[i] != pattern[k]) k = fits[k - 1];
        k += text[i] == pattern[k];
        if (k == pattern.size()) return int(i + 1 - k);
    }
    return -1;
}

// @@ compress
int compress(vector<char>& chars) {
    size_t write = 0;
    for (size_t read = 0; read < chars.size();) {
        size_t start = read;
        while (read < chars.size() && chars[read] == chars[start]) ++read;
        chars[write++] = chars[start];
        if (read - start > 1)
            for (char digit : to_string(read - start)) chars[write++] = digit;
    }
    return (int)write;
}
// @@ end

int main() {
    assert(isPalindrome("A man, a plan, a canal: Panama") && !isPalindrome("race a car") && isPalindrome(" ") && !isPalindrome("0P"));
    assert(reverseWords("  the sky   is blue ") == "blue is sky the" && reverseWords("  ").empty() && reverseWords("a") == "a");
    for (auto [text, want] : vector<pair<string, int>>{{"42", 42}, {"   -042", -42}, {"4193 with", 4193}, {"words 9", 0}, {"", 0}, {"-", 0},
             {"+-12", 0}, {"-91283472332", INT_MIN}, {"2147483648", INT_MAX}, {"-2147483648", INT_MIN}, {"3.9", 3}})
        assert(myAtoi(text) == want);
    for (string text : {"", "a", "aabaabaaf", "abababac", "mississippi"})
        for (string pattern : {"", "a", "aabaaf", "ababac", "issip", "zz"})
            assert(strStr(text, pattern) == (int)text.find(pattern));
    vector<char> c{'a', 'b', 'b', 'b', 'b', 'b', 'b', 'b', 'b', 'b', 'b', 'b', 'b'};
    assert(string(c.data(), compress(c)) == "ab12");
}
