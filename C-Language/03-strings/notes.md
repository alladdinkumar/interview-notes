---
title: Strings
priority: 1
jd: C / C++, Security testing
---
## Keywords to say
array of `char` with a zero at the end · `strlen` is O(n), without the zero · `sizeof` with it · buffer overflow · `snprintf` instead of `sprintf` · `strncpy` may leave out the zero · `memcpy` or `memmove` on overlap · `strtol` instead of `atoi` · `strtok` changes the text · format string attack

## 30-second answer
A string in C is an array of characters that ends with a **zero byte**. No length is stored. That causes most errors: one byte too few, no zero at the end, `strlen` in a loop. I use functions with a **size limit**, mostly `snprintf`, and I check its return value to detect truncation. For numbers `strtol` and not `atoi`, because `atoi` cannot report errors. If areas overlap, `memmove`. And text from outside never becomes the format string: `printf("%s", text)`, not `printf(text)`.

## Learn
### Write the library yourself
{{code: strings.c#library}}

### Reverse the words in a sentence
{{code: strings.c#words}}

### Safe copying and reading
{{code: strings.c#safe}}

## Interview questions
### `strlen` or `sizeof`?
For `char s[10] = "abc"`: `strlen` 3, `sizeof` 10. For a pointer `sizeof` is 8.

### Why is `strcpy` dangerous?
It does not know the size of the target. With a longer text it overwrites what lies behind: other variables, on the stack the return address. This is the classic buffer overflow.

### Is `strncpy` the solution?
Not quite: if the source is too long, the final **zero is missing**. And it fills the rest with zeros. `snprintf(to, size, "%s", from)` is clearer.

### `memcpy` or `memmove`?
`memmove` may overlap, `memcpy` not (undefined). When in doubt `memmove`, the difference is hardly measurable.

### What is wrong with `atoi`?
"abc" gives 0, just as "0" does. Overflow is undefined. `strtol` shows where it stopped, and sets `errno`.

### What is a format string attack?
`printf(input)`: with `%x` the attacker reads the stack, with `%n` they write to memory. Compiler warning: `-Wformat-security`.

### Why is `strtok` problematic?
It writes zeros into the text, remembers its state internally, and is thus not usable in several threads or nested. Alternative: `strtok_r`, or `strcspn`.

### How do you compare strings?
`strcmp`: 0 means **equal**. `==` compares only the addresses.

### How do you reverse a string in place?
Two pointers from outside to the middle. For UTF-8 this destroys characters with several bytes: worth mentioning.

### Why may you not change `"abc"`?
It lies in read-only memory, usually shared with other identical literals. Writing is undefined, mostly a crash.

### What is the complexity of `strcat` in a loop?
O(n²), since each call searches for the end again. Remember the end yourself.

### `fgets` or `gets`?
`gets` was removed in C11, as it cannot be used safely. `fgets` has a limit, but keeps the line break.

## Traps
- `char c = getchar();`: must be `int`, otherwise the end of file is not recognised reliably.
- `isalpha(c)` with a negative `char`: cast to `unsigned char`.
- Passing `sizeof(pointer)` as the buffer size.

## Lead angle
Test cases for any function with a buffer: empty, exactly size − 1, exactly size, size + 1, no zero, zero in the middle, UTF-8. Then a fuzzer with AddressSanitizer. This list convinces more than any definition.
