#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>

typedef struct Node { int value; struct Node *next; } Node;

// @@ reverse
Node *reverse(Node *head) {
    Node *done = NULL;
    while (head) {
        Node *next = head->next;                          /* save it first */
        head->next = done;
        done = head;
        head = next;
    }
    return done;
}

// @@ cycle-start
Node *cycle_start(Node *head) {
    Node *slow = head, *fast = head;
    while (fast && fast->next) {
        slow = slow->next;
        fast = fast->next->next;
        if (slow == fast) {                               /* there is a cycle */
            for (slow = head; slow != fast; slow = slow->next) fast = fast->next;
            return slow;
        }
    }
    return NULL;
}

// @@ merge-lists
Node *merge(Node *a, Node *b) {
    Node *head = NULL, **end = &head;                     /* the link to fill next */
    while (a && b) {
        Node **smaller = a->value <= b->value ? &a : &b;
        *end = *smaller;
        end = &(*end)->next;
        *smaller = (*smaller)->next;
    }
    *end = a ? a : b;                                     /* the rest is sorted */
    return head;
}

// @@ remove-nth
Node *remove_nth_from_end(Node *head, int n) {
    Node **at = &head, *lead = head;
    while (n-- > 0) lead = lead->next;
    for (; lead; lead = lead->next) at = &(*at)->next;
    Node *gone = *at;
    *at = gone->next;                                     /* also right for the head */
    free(gone);
    return head;
}

// @@ palindrome
bool is_palindrome(Node *head) {
    Node *slow = head, *fast = head;
    while (fast && fast->next) {
        slow = slow->next;
        fast = fast->next->next;
    }
    Node *back = reverse(slow);                           /* second half, turned round */
    bool same = true;
    for (Node *a = head, *b = back; b && same; a = a->next, b = b->next) same = a->value == b->value;
    reverse(back);                                        /* leave the list as it was */
    return same;
}
// @@ end

static Node *make(const int *a, int n) {
    Node *head = NULL;
    while (n-- > 0) {
        Node *node = malloc(sizeof *node);
        assert(node);
        *node = (Node){a[n], head};
        head = node;
    }
    return head;
}
static bool take_equal(Node *head, const int *want, int n) {   /* compares and frees */
    bool same = true;
    while (head) {
        Node *next = head->next;
        same = same && n-- > 0 && head->value == *want++;
        free(head);
        head = next;
    }
    return same && n == 0;
}

int main(void) {
    int a[] = {1, 2, 3}, b[] = {1, 2, 2, 1};
    assert(take_equal(reverse(make(a, 3)), (int[]){3, 2, 1}, 3) && !reverse(NULL));
    assert(take_equal(merge(make(a, 3), make((int[]){0, 2, 9}, 3)), (int[]){0, 1, 2, 2, 3, 9}, 6) && !merge(NULL, NULL));
    assert(take_equal(remove_nth_from_end(make(a, 3), 1), (int[]){1, 2}, 2));
    assert(take_equal(remove_nth_from_end(make(a, 3), 3), (int[]){2, 3}, 2) && !remove_nth_from_end(make(a, 1), 1));
    Node *p = make(b, 4), *q = make(a, 3);
    assert(is_palindrome(p) && !is_palindrome(q) && is_palindrome(NULL));
    assert(take_equal(p, b, 4) && take_equal(q, a, 3));
    Node z = {3, NULL}, y = {2, &z}, x = {1, &y};
    assert(!cycle_start(&x));
    z.next = &y;
    assert(cycle_start(&x) == &y);
    return 0;
}
