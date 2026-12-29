---
title: Strings
priority: 1
jd: Data structures and algorithms
---
## Keywords to say
immutable or not · build with a list, then join · two pointers · count of letters · encoding: UTF-8, code points · terminating zero in C · KMP prefix table · rolling hash · clean input at the border

## 30-second answer
String questions are array questions with extra details: capital letters, spaces, empty text, Unicode. I ask about these first. Tools: two pointers for palindrome and reversing, a count of letters for anagrams, a window for substrings. For searching a pattern, the simple way is O(n × m), and **KMP** makes it O(n + m) by remembering how much of the pattern still fits. In languages with immutable strings I collect parts and join once, because adding in a loop can be O(n²).

## Learn
### Questions to ask first
Only a to z, or any Unicode? Are capital letters different? What about spaces and punctuation? May I change the input? How long can it be?

### Encodings in four lines
- ASCII: 128 characters, one byte each.
- Unicode gives each character a number (code point). **UTF-8** stores it in 1 to 4 bytes.
- `é` can be one code point or two (letter + accent). They look equal but compare as different. Normalise first.
- One visible emoji can consist of several code points, so "length" depends on what is counted.

{{language-notes}}

### 1. Valid palindrome (LC 125)
Two pointers that skip everything except letters and digits.

{{solution: palindrome}}

### 2. Reverse words in a string (LC 151)
In place: remove extra spaces, reverse everything, then reverse each word.

{{solution: reverse-words}}

### 3. String to integer, atoi (LC 8)
Spaces, sign, digits, stop at the first other character, limit to 32 bits. The interview is about the **edge cases**.

{{solution: atoi}}

### 4. Find the index of the first occurrence (LC 28), KMP
`fits[i]` is the length of the longest start of the pattern that is also an end of `pattern[:i+1]`. On a mismatch jump there and never go back in the text.

{{solution: find}}

### 5. String compression (LC 443)
Read pointer, write pointer, count the run.

{{solution: compress}}

### Practise next
Valid anagram (LC 242) · Longest common prefix (LC 14) · Group anagrams (LC 49) · Decode string (LC 394) · Zigzag conversion (LC 6) · Roman to integer (LC 13) · Compare version numbers (LC 165) · Repeated substring pattern (LC 459)

## Interview questions
### Why is adding to a string in a loop slow?
With immutable strings each step copies everything so far: 1 + 2 + … + n = O(n²). Collect in a list or a buffer and join once.

### Explain KMP without code.
When a mismatch happens after five matching letters, I already know these five. The table says how many of them can be kept as the start of the next try. So the text pointer never goes back.

### How do you check whether one string is a rotation of another?
Same length, and the second one is found in `first + first`.

### How do you compare version numbers?
Split at dots, compare as **numbers**, and fill missing parts with 0, so 1.10 is newer than 1.9, and 1.0 equals 1. Comparing as text gives the wrong result.

### Which inputs would you test for a text field?
Empty, one space, spaces at both ends, maximum length and one more, accents, emoji, right-to-left text, quotes, `<script>`, a zero byte, line breaks, numbers as text, and the same word in different normal forms.

### What is an anagram check with Unicode?
Counting works, but normalise first and compare without capital letters in the proper way (`casefold` in Python).

## Traps
- `atoi`: overflow **before** the check.
- Comparing version numbers as strings.
- Assuming one byte is one character.
- C: no place for the terminating zero.

## Lead angle
Many production defects come from text: names with an apostrophe, an Indian name in a field for Latin letters only, an emoji that is cut in the middle. Keep one shared list of hard strings, and use it in every form and API test.
