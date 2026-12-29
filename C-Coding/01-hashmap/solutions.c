#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

// @@ two-sum
typedef struct { int key, value; bool used; } Slot;
typedef struct { Slot *slots; unsigned mask; } Map;       /* open addressing, never full */

bool map_init(Map *m, int items) {
    unsigned size = 8;
    while (size < 2u * (unsigned)items) size *= 2;
    m->slots = calloc(size, sizeof *m->slots);
    m->mask = size - 1;
    return m->slots != NULL;
}
Slot *map_find(const Map *m, int key) {                   /* the key's slot, or a free one */
    unsigned i = (unsigned)key * 2654435769u;             /* spreads neighbouring keys */
    for (i = (i ^ (i >> 16)) & m->mask; m->slots[i].used && m->slots[i].key != key;)
        i = (i + 1) & m->mask;
    return &m->slots[i];
}

bool two_sum(const int *a, int n, int target, int out[2]) {
    Map m;
    bool found = false;
    if (!map_init(&m, n)) return false;
    for (int i = 0; i < n && !found; i++) {
        Slot *s = map_find(&m, target - a[i]);
        if (s->used) {
            out[0] = s->value;
            out[1] = i;
            found = true;
        } else {
            *map_find(&m, a[i]) = (Slot){a[i], i, true};
        }
    }
    free(m.slots);
    return found;
}

// @@ group-anagrams
typedef struct { char key[32]; int index; } Word;         /* words up to 31 letters */

static int by_char(const void *a, const void *b) { return *(const char *)a - *(const char *)b; }
static int by_key(const void *a, const void *b) {
    const Word *x = a, *y = b;
    int order = strcmp(x->key, y->key);
    return order ? order : x->index - y->index;           /* keep the original order */
}

/* group[i] becomes the number of the group of word i. Returns the count, or -1. */
int group_anagrams(const char **words, int n, int *group) {
    Word *w = malloc((n ? n : 1) * sizeof *w);
    int groups = 0;
    if (!w) return -1;
    for (int i = 0; i < n; i++) {
        size_t length = strlen(words[i]);
        if (length > 31) { free(w); return -1; }
        memcpy(w[i].key, words[i], length + 1);
        qsort(w[i].key, length, 1, by_char);
        w[i].index = i;
    }
    qsort(w, n, sizeof *w, by_key);                       /* equal keys become neighbours */
    for (int i = 0; i < n; i++) {
        if (i == 0 || strcmp(w[i].key, w[i - 1].key)) groups++;
        group[w[i].index] = groups - 1;
    }
    free(w);
    return groups;
}

// @@ longest-consecutive
int longest_consecutive(const int *a, int n) {
    Map m;
    int best = 0;
    if (!map_init(&m, n)) return -1;
    for (int i = 0; i < n; i++) *map_find(&m, a[i]) = (Slot){a[i], 0, true};
    for (unsigned i = 0; i <= m.mask; i++) {              /* walk over the set, not the array */
        if (!m.slots[i].used || map_find(&m, m.slots[i].key - 1)->used) continue;
        int start = m.slots[i].key, end = start;
        while (map_find(&m, end + 1)->used) end++;
        if (end - start + 1 > best) best = end - start + 1;
    }
    free(m.slots);
    return best;
}

// @@ first-unique
int first_unique(const char *s) {
    int count[256] = {0};
    for (const char *p = s; *p; p++) count[(unsigned char)*p]++;
    for (int i = 0; s[i]; i++)
        if (count[(unsigned char)s[i]] == 1) return i;
    return -1;
}
// @@ end

int main(void) {
    int out[2], group[6];
    assert(two_sum((int[]){2, 7, 11, 15}, 4, 9, out) && out[0] == 0 && out[1] == 1);
    assert(two_sum((int[]){3, 3}, 2, 6, out) && out[0] == 0 && out[1] == 1);
    assert(!two_sum((int[]){3}, 1, 6, out) && two_sum((int[]){-5, 0, 5}, 3, 0, out) && out[0] == 0 && out[1] == 2);
    const char *words[] = {"eat", "tea", "tan", "ate", "nat", "bat"};
    assert(group_anagrams(words, 6, group) == 3);
    assert(group[0] == group[1] && group[1] == group[3] && group[2] == group[4] && group[5] != group[0] && group[5] != group[2]);
    assert(longest_consecutive((int[]){100, 4, 200, 1, 3, 2, 2}, 7) == 4 && longest_consecutive(NULL, 0) == 0);
    assert(first_unique("leetcode") == 0 && first_unique("aabb") == -1 && first_unique("") == -1);
    return 0;
}
