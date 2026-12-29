import random


# @@ palindrome
def is_palindrome(s):
    left, right = 0, len(s) - 1
    while left < right:
        if not s[left].isalnum():
            left += 1
        elif not s[right].isalnum():
            right -= 1
        elif s[left].lower() != s[right].lower():
            return False
        else:
            left, right = left + 1, right - 1
    return True


# @@ reverse-words
def reverse_words(s):
    return " ".join(reversed(s.split()))        # split() also removes extra spaces


# @@ atoi
def atoi(s):
    s = s.lstrip(" ")
    sign = -1 if s[:1] == "-" else 1
    value = 0
    for c in s[1:] if s[:1] in ("+", "-") else s:
        if c not in "0123456789":
            break                               # the first other character ends the number
        value = value * 10 + int(c)
    return max(-2**31, min(sign * value, 2**31 - 1))


# @@ find
def find(text, pattern):
    if not pattern:
        return 0
    fits, k = [0] * len(pattern), 0             # longest start that is also an end
    for i in range(1, len(pattern)):
        while k and pattern[i] != pattern[k]:
            k = fits[k - 1]
        k += pattern[i] == pattern[k]
        fits[i] = k
    k = 0
    for i, c in enumerate(text):                # i never goes back
        while k and c != pattern[k]:
            k = fits[k - 1]
        k += c == pattern[k]
        if k == len(pattern):
            return i - k + 1
    return -1


# @@ compress
def compress(chars):
    write = read = 0
    while read < len(chars):
        start = read
        while read < len(chars) and chars[read] == chars[start]:
            read += 1
        chars[write] = chars[start]
        write += 1
        if read - start > 1:
            for digit in str(read - start):
                chars[write] = digit
                write += 1
    return write                                # chars[:write] is the result
# @@ end


if __name__ == "__main__":
    assert is_palindrome("A man, a plan, a canal: Panama") and not is_palindrome("race a car") and is_palindrome(" ") and not is_palindrome("0P")
    assert reverse_words("  the sky   is blue ") == "blue is sky the" and reverse_words("  ") == ""
    cases = {"42": 42, "   -042": -42, "4193 with": 4193, "words 9": 0, "": 0, "-": 0, "+-12": 0, "-91283472332": -2**31, "2147483648": 2**31 - 1, "3.9": 3, "²": 0}
    for text, want in cases.items():
        assert atoi(text) == want, text
    random.seed(1)
    for _ in range(500):
        text, pattern = ("".join(random.choices("ab", k=random.randint(0, n))) for n in (12, 4))
        assert find(text, pattern) == text.find(pattern)
    for text, want in {"aabbccc": "a2b2c3", "a": "a", "abbbbbbbbbbbb": "ab12", "": ""}.items():
        chars = list(text)
        assert "".join(chars[:compress(chars)]) == want
