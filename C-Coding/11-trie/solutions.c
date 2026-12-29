#include <assert.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

// @@ trie
typedef struct Trie { struct Trie *next[26]; bool end; } Trie;

Trie *trie_new(void) { return calloc(1, sizeof(Trie)); }

bool trie_insert(Trie *t, const char *word) {             /* only a to z */
    for (; *word; word++) {
        Trie **child = &t->next[*word - 'a'];
        if (!*child && !(*child = trie_new())) return false;
        t = *child;
    }
    return t->end = true;                                 /* a word stops here */
}
const Trie *trie_walk(const Trie *t, const char *text) {
    while (t && *text) t = t->next[*text++ - 'a'];
    return t;                                             /* NULL: no such prefix */
}
bool trie_search(const Trie *t, const char *word) {
    t = trie_walk(t, word);
    return t && t->end;
}
void trie_free(Trie *t) {
    if (!t) return;
    for (int i = 0; i < 26; i++) trie_free(t->next[i]);
    free(t);
}

// @@ wildcard
bool matches(const Trie *t, const char *word) {
    if (!t) return false;
    if (!*word) return t->end;
    if (*word != '.') return matches(t->next[*word - 'a'], word + 1);
    for (int i = 0; i < 26; i++)                          /* a dot: try every child */
        if (matches(t->next[i], word + 1)) return true;
    return false;
}

// @@ suggest
enum { MAX_WORD = 32 };                                   /* words up to 31 letters */

/* Collects words below t in alphabetical order. word holds the path so far. */
int suggest(const Trie *t, char word[MAX_WORD], int length, char out[][MAX_WORD], int count, int max) {
    if (!t || length >= MAX_WORD) return count;
    word[length] = '\0';
    if (t->end && count < max) strcpy(out[count++], word);
    for (int i = 0; i < 26 && count < max; i++) {
        word[length] = (char)('a' + i);
        count = suggest(t->next[i], word, length + 1, out, count, max);
    }
    return count;
}
// @@ end

int main(void) {
    const char *words[] = {"mouse", "mobile", "moneypot", "monitor", "mousepad", "bad"};
    Trie *t = trie_new();
    assert(t);
    for (int i = 0; i < 6; i++) assert(trie_insert(t, words[i]));
    assert(trie_search(t, "mouse") && !trie_search(t, "mous") && trie_walk(t, "mous") && !trie_walk(t, "x"));
    assert(matches(t, ".ad") && matches(t, "m...e") && !matches(t, "....") && !matches(t, ""));
    char word[MAX_WORD] = "mo", out[3][MAX_WORD];
    assert(suggest(trie_walk(t, "mo"), word, 2, out, 0, 3) == 3);
    assert(!strcmp(out[0], "mobile") && !strcmp(out[1], "moneypot") && !strcmp(out[2], "monitor"));
    strcpy(word, "mouse");
    assert(suggest(trie_walk(t, "mouse"), word, 5, out, 0, 3) == 2 && !strcmp(out[1], "mousepad"));
    assert(suggest(trie_walk(t, "x"), word, 1, out, 0, 3) == 0);
    trie_free(t);
    return 0;
}
