#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

// @@ valid-parentheses
bool is_valid(const char *s) {
    size_t n = strlen(s), top = 0;
    char *st = malloc(n + 1);
    if (!st) return false;
    bool ok = true;
    for (size_t i = 0; i < n && ok; i++) {
        char c = s[i];
        if (c == '(') st[top++] = ')';            /* push the closer we expect */
        else if (c == '[') st[top++] = ']';
        else if (c == '{') st[top++] = '}';
        else ok = top > 0 && st[--top] == c;
    }
    ok = ok && top == 0;
    free(st);                                     /* one exit, one free */
    return ok;
}

// @@ min-stack
typedef struct { int value, min; } Item;
typedef struct { Item *items; int size, cap; } MinStack;

bool ms_push(MinStack *s, int x) {
    if (s->size == s->cap) {
        int cap = s->cap ? s->cap * 2 : 8;
        Item *bigger = realloc(s->items, cap * sizeof *bigger);
        if (!bigger) return false;                /* the old block is still valid */
        s->items = bigger;
        s->cap = cap;
    }
    int low = s->size && s->items[s->size - 1].min < x ? s->items[s->size - 1].min : x;
    s->items[s->size++] = (Item){x, low};
    return true;
}
void ms_pop(MinStack *s) { s->size--; }
int ms_top(const MinStack *s) { return s->items[s->size - 1].value; }
int ms_min(const MinStack *s) { return s->items[s->size - 1].min; }

// @@ daily-temperatures
int *daily_temperatures(const int *t, int n) {
    int *answer = calloc(n ? n : 1, sizeof *answer);
    int *st = malloc((n ? n : 1) * sizeof *st);   /* indexes still waiting */
    int top = 0;
    if (!answer || !st) { free(answer); free(st); return NULL; }
    for (int i = 0; i < n; i++) {
        while (top && t[st[top - 1]] < t[i]) {
            int day = st[--top];
            answer[day] = i - day;
        }
        st[top++] = i;
    }
    free(st);
    return answer;                                /* the caller frees it */
}

// @@ largest-rectangle
int largest_rectangle(const int *h, int n) {
    int *st = malloc((n + 1) * sizeof *st);
    int top = 0, best = 0;
    if (!st) return -1;
    for (int i = 0; i <= n; i++) {
        int cur = i == n ? 0 : h[i];              /* the 0 flushes the stack */
        while (top && h[st[top - 1]] >= cur) {
            int height = h[st[--top]];
            int left = top ? st[top - 1] : -1;
            int area = height * (i - left - 1);
            if (area > best) best = area;
        }
        if (i < n) st[top++] = i;
    }
    free(st);
    return best;
}

// @@ eval-rpn
int eval_rpn(const char *const *tokens, int n) {
    int *st = malloc((n + 1) * sizeof *st), top = 0;
    if (!st) return 0;
    for (int i = 0; i < n; i++) {
        const char *t = tokens[i];
        if (t[1] == '\0' && strchr("+-*/", t[0])) {   /* "-3" is a number, "-" is not */
            int b = st[--top], a = st[--top];
            st[top++] = t[0] == '+' ? a + b : t[0] == '-' ? a - b : t[0] == '*' ? a * b : a / b;
        } else {
            st[top++] = atoi(t);
        }
    }
    int result = st[0];
    free(st);
    return result;
}
// @@ end

int main(void) {
    assert(is_valid("()[]{}") && is_valid("") && !is_valid("(]") && !is_valid("(") && !is_valid(")"));
    MinStack m = {0};
    ms_push(&m, 2); ms_push(&m, 0); ms_push(&m, 0);
    ms_pop(&m); assert(ms_min(&m) == 0);
    ms_pop(&m); assert(ms_min(&m) == 2 && ms_top(&m) == 2);
    for (int i = 0; i < 100; i++) assert(ms_push(&m, i));
    assert(ms_min(&m) == 0);
    free(m.items);
    int t[] = {73, 74, 75, 71, 69, 72, 76, 73}, want[] = {1, 1, 4, 2, 1, 1, 0, 0};
    int *got = daily_temperatures(t, 8);
    assert(got && !memcmp(got, want, sizeof want));
    free(got);
    int h[] = {2, 1, 5, 6, 2, 3}, same[] = {2, 2, 2};
    assert(largest_rectangle(h, 6) == 10 && largest_rectangle(same, 3) == 6 && largest_rectangle(NULL, 0) == 0);
    const char *a[] = {"2", "1", "+", "3", "*"}, *b[] = {"7", "-3", "/"};
    assert(eval_rpn(a, 5) == 9 && eval_rpn(b, 3) == -2);
    return 0;
}
