#include <algorithm>
#include <cassert>
#include <climits>
#include <queue>
#include <stack>
#include <vector>
using namespace std;

struct Node {
    int value;
    Node *left = nullptr, *right = nullptr;
};

// @@ diameter
int depth(const Node* node, int& best) {
    if (!node) return 0;
    int left = depth(node->left, best), right = depth(node->right, best);
    best = max(best, left + right);                         // path through this node, in edges
    return 1 + max(left, right);                            // what the parent needs
}
int diameterOfBinaryTree(const Node* root) {
    int best = 0;
    depth(root, best);
    return best;
}

// @@ level-order
vector<vector<int>> levelOrder(const Node* root) {
    vector<vector<int>> levels;
    queue<const Node*> q;
    if (root) q.push(root);
    while (!q.empty()) {
        vector<int> level;
        for (size_t left = q.size(); left > 0; --left) {    // exactly one level is waiting now
            const Node* node = q.front();
            q.pop();
            level.push_back(node->value);
            if (node->left) q.push(node->left);
            if (node->right) q.push(node->right);
        }
        levels.push_back(move(level));
    }
    return levels;
}

// @@ valid-bst
bool isValidBST(const Node* node, long long low = LLONG_MIN, long long high = LLONG_MAX) {
    if (!node) return true;
    return low < node->value && node->value < high
        && isValidBST(node->left, low, node->value)
        && isValidBST(node->right, node->value, high);
}

// @@ common-ancestor
Node* lowestCommonAncestor(Node* root, const Node* p, const Node* q) {
    if (!root || root == p || root == q) return root;
    Node* left = lowestCommonAncestor(root->left, p, q);
    Node* right = lowestCommonAncestor(root->right, p, q);
    if (left && right) return root;                         // one on each side
    return left ? left : right;
}

// @@ kth-smallest
int kthSmallest(const Node* node, int k) {                  // 1 <= k <= number of nodes
    stack<const Node*> path;
    while (true) {
        for (; node; node = node->left) path.push(node);    // left as far as possible
        node = path.top();
        path.pop();
        if (--k == 0) return node->value;
        node = node->right;
    }
}
// @@ end

int main() {
    Node n4{4}, n5{5}, n2{2, &n4, &n5}, n3{3}, n1{1, &n2, &n3};
    assert(diameterOfBinaryTree(&n1) == 3 && diameterOfBinaryTree(nullptr) == 0);
    assert((levelOrder(&n1) == vector<vector<int>>{{1}, {2, 3}, {4, 5}}) && levelOrder(nullptr).empty());
    assert(lowestCommonAncestor(&n1, &n4, &n5) == &n2 && lowestCommonAncestor(&n1, &n2, &n5) == &n2 && lowestCommonAncestor(&n1, &n4, &n3) == &n1);
    Node t4{4}, t8{8}, t7{7, &t4, &t8}, t1{1}, trap{5, &t1, &t7};       // 4 is right of 5, but smaller
    assert(!isValidBST(&trap) && isValidBST(nullptr));
    t4.value = 6;
    assert(isValidBST(&trap));
    int k = 1;
    for (int want : {1, 5, 6, 7, 8}) assert(kthSmallest(&trap, k++) == want);
    Node edge{INT_MIN}, top{INT_MAX, &edge};
    assert(isValidBST(&top));
}
