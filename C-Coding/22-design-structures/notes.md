### In C
- Put the links into the struct itself, as the Linux kernel does. No extra allocation per list node.
- When keys have a small range, an array of pointers replaces the hash map. Otherwise use the open addressing map from the hash map topic.
- `pthread_cond_wait` releases the mutex while waiting and takes it again before returning. Always inside `while`.
