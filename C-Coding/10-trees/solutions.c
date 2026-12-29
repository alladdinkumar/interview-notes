#include <assert.h>
#include <limits.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

typedef struct Node { int value; struct Node *left, *right; } Node;

// @@ diameter
static int depth(const Node *node, int *best) {
    if (!node) return 0;
    int left = depth(node->left, best), right = depth(node->right, best);
    if (left + right > *best) *best = left + right;       /* path through this node */
    return 1 + (left > right ? left : right);             /* what the parent needs */
}
int diameter(const Node *root) {
    int best = 0;
    depth(root, &best);
    return best;
}

// @@ level-order
/* values needs n places, sizes one for each level. Returns the number of levels, or -1. */
int level_order(const Node *root, int n, int *values, int *sizes) {
    const Node **queue = malloc((n ? n : 1) * sizeof *queue);
    int head = 0, tail = 0, levels = 0;
    if (!queue) return -1;
    if (root) queue[tail++] = root;
    while (head < tail) {
        int left = sizes[levels++] = tail - head;         /* exactly one level is waiting */
        for (; left > 0; left--) {
            const Node *node = queue[head];
            values[head++] = node->value;
            if (node->left) queue[tail++] = node->left;
            if (node->right) queue[tail++] = node->right;
        }
    }
    free(queue);
    return levels;
}

// @@ valid-bst
static bool in_range(const Node *node, long long low, long long high) {
    if (!node) return true;
    return low < node->value && node->value < high
        && in_range(node->left, low, node->value)
        && in_range(node->right, node->value, high);
}
bool is_valid_bst(const Node *root) { return in_range(root, LLONG_MIN, LLONG_MAX); }

// @@ common-ancestor
Node *common_ancestor(Node *root, const Node *p, const Node *q) {
    if (!root || root == p || root == q) return root;
    Node *left = common_ancestor(root->left, p, q);
    Node *right = common_ancestor(root->right, p, q);
    if (left && right) return root;                       /* one on each side */
    return left ? left : right;
}

// @@ kth-smallest
static const Node *walk(const Node *node, int *k) {       /* in-order, stops at the kth */
    if (!node) return NULL;
    const Node *hit = walk(node->left, k);
    if (hit) return hit;
    if (--*k == 0) return node;
    return walk(node->right, k);
}
const Node *kth_smallest(const Node *root, int k) { return walk(root, &k); }
// @@ end

int main(void) {
    Node n4 = {4, NULL, NULL}, n5 = {5, NULL, NULL}, n3 = {3, NULL, NULL}, n2 = {2, &n4, &n5}, n1 = {1, &n2, &n3};
    int values[5], sizes[5];
    assert(diameter(&n1) == 3 && diameter(NULL) == 0);
    assert(level_order(&n1, 5, values, sizes) == 3 && level_order(NULL, 0, values + 5, sizes + 5) == 0);
    assert(!memcmp(values, (int[]){1, 2, 3, 4, 5}, sizeof values) && !memcmp(sizes, (int[]){1, 2, 2}, 3 * sizeof(int)));
    assert(common_ancestor(&n1, &n4, &n5) == &n2 && common_ancestor(&n1, &n2, &n5) == &n2 && common_ancestor(&n1, &n4, &n3) == &n1);
    Node t4 = {4, NULL, NULL}, t8 = {8, NULL, NULL}, t1 = {1, NULL, NULL}, t7 = {7, &t4, &t8}, trap = {5, &t1, &t7};
    assert(!is_valid_bst(&trap) && is_valid_bst(NULL));   /* 4 is right of 5, but smaller */
    t4.value = 6;
    assert(is_valid_bst(&trap));
    for (int k = 1; k <= 5; k++) assert((kth_smallest(&trap, k)->value == (int[]){1, 5, 6, 7, 8}[k - 1]));
    assert(!kth_smallest(&trap, 6));
    return 0;
}
