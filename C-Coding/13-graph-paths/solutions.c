#include <assert.h>
#include <stdbool.h>
#include <string.h>

enum { MAXN = 101, INF = 1000000000 };                    /* INF + a weight still fits */

// @@ dijkstra
/* times[i] = {from, to, weight}, nodes 1 to n. O(n^2), no heap needed. */
int network_delay(int times[][3], int edges, int n, int source) {
    static int weight[MAXN][MAXN];
    int dist[MAXN], far = 0;
    bool done[MAXN] = {false};
    for (int a = 1; a <= n; a++) {
        dist[a] = INF;
        for (int b = 1; b <= n; b++) weight[a][b] = INF;
    }
    for (int i = 0; i < edges; i++) {
        int *w = &weight[times[i][0]][times[i][1]];
        if (times[i][2] < *w) *w = times[i][2];           /* keep the cheapest parallel edge */
    }
    dist[source] = 0;
    for (int round = 0; round < n; round++) {
        int node = 0;
        for (int i = 1; i <= n; i++)                      /* the cheapest open node */
            if (!done[i] && (!node || dist[i] < dist[node])) node = i;
        if (dist[node] == INF) return -1;                 /* the rest cannot be reached */
        done[node] = true;
        far = dist[node];                                 /* distances come out in rising order */
        for (int i = 1; i <= n; i++)
            if (dist[node] + weight[node][i] < dist[i]) dist[i] = dist[node] + weight[node][i];
    }
    return far;
}

// @@ topological
/* pairs[i] = {course, needed before}. Fills order and returns true, or false for a cycle. */
bool find_order(int n, int pairs[][2], int count, int *order) {
    int open[MAXN] = {0}, head = 0, tail = 0;
    for (int i = 0; i < count; i++) open[pairs[i][0]]++;
    for (int c = 0; c < n; c++)
        if (!open[c]) order[tail++] = c;
    while (head < tail) {                                 /* order is also the queue */
        int done = order[head++];
        for (int i = 0; i < count; i++)
            if (pairs[i][1] == done && --open[pairs[i][0]] == 0) order[tail++] = pairs[i][0];
    }
    return tail == n;
}

// @@ union-find
int find(int *parent, int x) {
    while (parent[x] != x) x = parent[x] = parent[parent[x]];   /* shortens the path */
    return x;
}
int count_components(int n, int edges[][2], int count) {
    int parent[MAXN], groups = n;
    for (int i = 0; i < n; i++) parent[i] = i;
    for (int i = 0; i < count; i++) {
        int a = find(parent, edges[i][0]), b = find(parent, edges[i][1]);
        if (a != b) {
            parent[b] = a;
            groups--;
        }
    }
    return groups;
}

// @@ k-stops
int cheapest_price(int n, int flights[][3], int count, int source, int target, int k) {
    int price[MAXN], next[MAXN];
    for (int i = 0; i < n; i++) price[i] = i == source ? 0 : INF;
    for (int flight = 0; flight <= k; flight++) {         /* k stops are k + 1 flights */
        memcpy(next, price, sizeof price);                /* read the old round, write the new */
        for (int i = 0; i < count; i++) {
            int cost = price[flights[i][0]] + flights[i][2];
            if (cost < next[flights[i][1]]) next[flights[i][1]] = cost;
        }
        memcpy(price, next, sizeof price);
    }
    return price[target] >= INF ? -1 : price[target];
}
// @@ end

int main(void) {
    assert(network_delay((int[][3]){{2, 1, 1}, {2, 3, 1}, {3, 4, 1}}, 3, 4, 2) == 2);
    assert(network_delay((int[][3]){{1, 2, 1}}, 1, 2, 2) == -1);
    assert(network_delay((int[][3]){{1, 2, 9}, {1, 3, 1}, {3, 2, 1}}, 3, 3, 1) == 2);
    int order[4];
    assert(!find_order(2, (int[][2]){{1, 0}, {0, 1}}, 2, order));
    assert(find_order(4, (int[][2]){{1, 0}, {2, 0}, {3, 1}, {3, 2}}, 4, order) && order[0] == 0 && order[3] == 3);
    assert(count_components(5, (int[][2]){{0, 1}, {1, 2}, {3, 4}, {0, 2}}, 4) == 2);
    int f[][3] = {{0, 1, 100}, {1, 2, 100}, {0, 2, 500}};
    assert(cheapest_price(3, f, 3, 0, 2, 1) == 200 && cheapest_price(3, f, 3, 0, 2, 0) == 500 && cheapest_price(3, f, 3, 2, 0, 5) == -1);
    return 0;
}
