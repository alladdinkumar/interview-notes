#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// @@ basics
void swap(int *a, int *b) { int t = *a; *a = *b; *b = t; }  // changes the caller's variables

size_t size_inside(const int *a) { return sizeof a; }       // an array parameter is only a pointer

int sum(const int *a, size_t n) {                           // so always pass the length as well
    int s = 0;
    for (const int *p = a; p != a + n; ++p) s += *p;        // + 1 moves by one int, not by one byte
    return s;
}
// @@ end

// @@ double
int make_copy(const char *from, char **out) {               // fills the caller's pointer
    char *p = malloc(strlen(from) + 1);                     // + 1 for the final zero
    if (!p) return -1;
    strcpy(p, from);
    *out = p;
    return 0;
}

typedef struct Node { int value; struct Node *next; } Node;

void remove_value(Node **link, int value) {                 // no special case for the first node
    while (*link) {
        Node *n = *link;
        if (n->value == value) { *link = n->next; free(n); }
        else link = &n->next;
    }
}
// @@ end

Node *add(Node *next, int value) {
    Node *n = malloc(sizeof *n);
    if (!n) abort();
    n->value = value;
    n->next = next;
    return n;
}

int main(void) {
    int x = 1, y = 2;
    swap(&x, &y);
    assert(x == 2 && y == 1);

    // @@ arrays
    int a[5] = {10, 20, 30, 40, 50};
    int *p = a;                                             // address of the first element
    assert(p[2] == 30 && *(p + 2) == 30);                   // the same thing
    assert(sizeof a == 5 * sizeof(int) && size_inside(a) == sizeof(int *));
    assert(&a[4] - &a[1] == 3);                             // distance in elements

    int (*whole)[5] = &a;                                   // pointer to the whole array
    assert((int)((char *)(whole + 1) - (char *)whole) == (int)sizeof a);

    int first = *p++;                                       // read, then the pointer moves
    assert(first == 10 && *p == 20);
    ++*p;                                                   // the value increases
    assert(a[1] == 21);
    // @@ end
    assert(sum(a, 5) == 151 && sum(a, 0) == 0);

    char *copy = NULL;
    assert(make_copy("lamp", &copy) == 0 && strcmp(copy, "lamp") == 0);
    free(copy);

    Node *head = add(add(add(NULL, 7), 3), 7);              // 7 3 7
    remove_value(&head, 7);
    assert(head->value == 3 && head->next == NULL);
    remove_value(&head, 3);
    assert(head == NULL);
    puts("ok");
    return 0;
}
