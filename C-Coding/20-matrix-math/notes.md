### In C
- A matrix as a parameter: `int m[][COLS]`, or since C99 `int rows, int cols, int m[rows][cols]`, where the sizes come first.
- Rows lie one after the other in memory. Let the **last** index change fastest.
- Integer division cuts towards zero, and `%` has the sign of the left number: `-7 % 3` is `-1`.
