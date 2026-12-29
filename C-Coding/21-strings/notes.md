### In C
- A string is an array of `char` with a terminating `'\0'`. Reserve one more place for it.
- `strlen` is O(n). `strcpy` and `strcat` do not check the size. Use `snprintf`, which always terminates and returns the wanted length.
- `strncpy` does **not** terminate when the text is too long.
- Text literals are read-only: `char *s = "abc"; s[0] = 'x';` is undefined behaviour. `char s[] = "abc"` is a copy.
- Favourite tasks: write `strlen`, `strcpy`, `strcmp`, `strstr`, `atoi`, `memmove`.
