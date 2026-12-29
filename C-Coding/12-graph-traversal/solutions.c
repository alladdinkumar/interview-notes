#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

static const int DR[] = {1, -1, 0, 0}, DC[] = {0, 0, 1, -1};

// @@ islands
/* g holds rows * cols characters. It is changed: the islands are sunk. */
int count_islands(char *g, int rows, int cols) {
    int *stack = malloc((size_t)rows * cols * sizeof *stack + 1);
    int islands = 0;
    if (!stack) return -1;
    for (int start = 0; start < rows * cols; start++) {
        if (g[start] != '1') continue;
        int top = 0;
        islands++;
        g[start] = '0';
        stack[top++] = start;
        while (top) {
            int cell = stack[--top], r = cell / cols, c = cell % cols;
            for (int d = 0; d < 4; d++) {
                int nr = r + DR[d], nc = c + DC[d];
                if (nr < 0 || nc < 0 || nr >= rows || nc >= cols || g[nr * cols + nc] != '1') continue;
                g[nr * cols + nc] = '0';                  /* mark when adding */
                stack[top++] = nr * cols + nc;
            }
        }
    }
    free(stack);
    return islands;
}

// @@ rotting
int minutes_to_rot(int *g, int rows, int cols) {
    int *queue = malloc((size_t)rows * cols * sizeof *queue + 1);
    int head = 0, tail = 0, fresh = 0, minutes = 0;
    if (!queue) return -2;
    for (int i = 0; i < rows * cols; i++) {
        if (g[i] == 2) queue[tail++] = i;                 /* all sources at once */
        fresh += g[i] == 1;
    }
    for (; fresh && head < tail; minutes++) {
        for (int ring_end = tail; head < ring_end; head++) {
            int r = queue[head] / cols, c = queue[head] % cols;
            for (int d = 0; d < 4; d++) {
                int nr = r + DR[d], nc = c + DC[d];
                if (nr < 0 || nc < 0 || nr >= rows || nc >= cols || g[nr * cols + nc] != 1) continue;
                g[nr * cols + nc] = 2;
                fresh--;
                queue[tail++] = nr * cols + nc;
            }
        }
    }
    free(queue);
    return fresh ? -1 : minutes;
}

// @@ clone
enum { MAX_NODES = 101, MAX_DEGREE = 100 };               /* values are 1 to 100 */
typedef struct Node { int value, degree; struct Node *neighbors[MAX_DEGREE]; } Node;

Node *clone_graph(const Node *node, Node *copy[MAX_NODES]) {
    if (!node) return NULL;
    if (copy[node->value]) return copy[node->value];
    Node *twin = calloc(1, sizeof *twin);
    if (!twin) return NULL;
    copy[node->value] = twin;                             /* BEFORE the neighbours */
    twin->value = node->value;
    twin->degree = node->degree;
    for (int i = 0; i < node->degree; i++) twin->neighbors[i] = clone_graph(node->neighbors[i], copy);
    return twin;
}

// @@ word-ladder
static bool one_letter_apart(const char *a, const char *b) {
    int different = 0;
    for (; *a && *b; a++, b++) different += *a != *b;
    return different == 1 && *a == *b;
}
/* Compares each pair of words: O(n^2 * length), simple and enough for a few thousand words. */
int ladder_length(const char *begin, const char *end, const char **words, int n) {
    int *distance = calloc(n ? n : 1, sizeof *distance), *queue = malloc((n ? n : 1) * sizeof *queue);
    int head = 0, tail = 0, answer = 0;
    if (distance && queue) {
        for (int i = 0; i < n; i++)
            if (one_letter_apart(begin, words[i])) { distance[i] = 2; queue[tail++] = i; }
        while (head < tail && !answer) {
            int at = queue[head++];
            if (!strcmp(words[at], end)) answer = distance[at];
            for (int i = 0; i < n; i++)
                if (!distance[i] && one_letter_apart(words[at], words[i])) {
                    distance[i] = distance[at] + 1;
                    queue[tail++] = i;
                }
        }
    }
    free(distance);
    free(queue);
    return answer;
}
// @@ end

int main(void) {
    char g[] = "11000" "11000" "00100" "00011";
    assert(count_islands(g, 4, 5) == 3 && count_islands(g, 4, 5) == 0);
    int a[] = {2, 1, 1, 1, 1, 0, 0, 1, 1}, b[] = {2, 1, 1, 0, 1, 1, 1, 0, 1}, c[] = {0, 2};
    assert(minutes_to_rot(a, 3, 3) == 4 && minutes_to_rot(b, 3, 3) == -1 && minutes_to_rot(c, 1, 2) == 0);
    static Node x = {1, 2, {0}}, y = {2, 2, {0}}, z = {3, 2, {0}};
    x.neighbors[0] = &y; x.neighbors[1] = &z;
    y.neighbors[0] = &x; y.neighbors[1] = &z;
    z.neighbors[0] = &x; z.neighbors[1] = &y;
    Node *copy[MAX_NODES] = {0}, *t = clone_graph(&x, copy);
    assert(t && t != &x && t->neighbors[0]->value == 2 && t->neighbors[0]->neighbors[0] == t && t->neighbors[1] == copy[3]);
    for (int i = 0; i < MAX_NODES; i++) free(copy[i]);
    const char *words[] = {"hot", "dot", "dog", "lot", "log", "cog"};
    assert(ladder_length("hit", "cog", words, 6) == 5 && ladder_length("hit", "cog", words, 5) == 0);
    return 0;
}
