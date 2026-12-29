#include <cassert>
#include <initializer_list>
#include <iterator>
#include <vector>
using namespace std;

struct Node {
    int value;
    Node* next = nullptr;
};

// @@ reverse
Node* reverseList(Node* head) {
    Node* done = nullptr;
    while (head) {
        Node* next = head->next;                            // save it first
        head->next = done;
        done = head;
        head = next;
    }
    return done;
}

// @@ cycle-start
Node* detectCycle(Node* head) {
    Node *slow = head, *fast = head;
    while (fast && fast->next) {
        slow = slow->next;
        fast = fast->next->next;
        if (slow == fast) {                                 // there is a cycle
            for (slow = head; slow != fast; slow = slow->next) fast = fast->next;
            return slow;
        }
    }
    return nullptr;
}

// @@ merge-lists
Node* mergeTwoLists(Node* a, Node* b) {
    Node dummy{0}, *tail = &dummy;
    while (a && b) {
        Node*& smaller = a->value <= b->value ? a : b;      // a reference to the pointer
        tail = tail->next = smaller;
        smaller = smaller->next;
    }
    tail->next = a ? a : b;                                 // the rest is sorted
    return dummy.next;
}

// @@ remove-nth
Node* removeNthFromEnd(Node* head, int n) {
    Node dummy{0, head}, *lead = head, *before = &dummy;
    while (n-- > 0) lead = lead->next;
    for (; lead; lead = lead->next) before = before->next;
    Node* gone = before->next;
    before->next = gone->next;
    delete gone;
    return dummy.next;
}

// @@ palindrome
bool isPalindrome(Node* head) {
    Node *slow = head, *fast = head;
    while (fast && fast->next) { slow = slow->next; fast = fast->next->next; }
    Node* back = reverseList(slow);                         // second half, turned round
    bool same = true;
    for (Node *a = head, *b = back; b && same; a = a->next, b = b->next) same = a->value == b->value;
    reverseList(back);                                      // leave the list as it was
    return same;
}
// @@ end

Node* make(initializer_list<int> values) {
    Node* head = nullptr;
    for (auto it = rbegin(values); it != rend(values); ++it) head = new Node{*it, head};
    return head;
}
vector<int> take(Node* head) {                              // reads and deletes the list
    vector<int> out;
    while (head) {
        out.push_back(head->value);
        Node* next = head->next;
        delete head;
        head = next;
    }
    return out;
}

int main() {
    assert((take(reverseList(make({1, 2, 3}))) == vector<int>{3, 2, 1}) && !reverseList(nullptr));
    assert((take(mergeTwoLists(make({1, 2, 4}), make({1, 3, 9}))) == vector<int>{1, 1, 2, 3, 4, 9}));
    assert((take(removeNthFromEnd(make({1, 2, 3}), 1)) == vector<int>{1, 2}));
    assert((take(removeNthFromEnd(make({1, 2, 3}), 3)) == vector<int>{2, 3}) && !removeNthFromEnd(make({1}), 1));
    Node* p = make({1, 2, 2, 1});
    Node* q = make({1, 2, 3});
    assert(isPalindrome(p) && !isPalindrome(q) && isPalindrome(nullptr));
    assert((take(p) == vector<int>{1, 2, 2, 1}) && (take(q) == vector<int>{1, 2, 3}));
    Node c{3}, b{2, &c}, a{1, &b};
    assert(!detectCycle(&a));
    c.next = &b;
    assert(detectCycle(&a) == &b);
    c.next = &c;
    assert(detectCycle(&a) == &c);
}
