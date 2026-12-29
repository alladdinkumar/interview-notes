### In C
- The most typical C question of all. Practise writing the `struct`, push at the front, delete by value and free the whole list without looking.
- **Pointer to pointer:** `Node **at` points to the link that will change, whether it is `head` or some `next`. So no special case is needed for the first node.
- When freeing a list, read `next` **before** `free(node)`.
- The Linux kernel puts the link inside the data and finds the data again with `container_of`.
