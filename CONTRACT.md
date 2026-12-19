# Project Contract: AVL Tree List

Status: **draft**. Section 2 needs a yes or a change from both partners before we write code.

## 1. Who does what

| Area | Writes | Reviews |
|---|---|---|
| Part A: `TreeList.py` | Itamar + partner | Claude |
| Tests (`tests/`) | Claude, unless you want to | Itamar + partner |
| Part B: experiment and plotting code | Claude | Itamar + partner |
| Part B: theory and conclusions (Q1, Q7) | Itamar + partner | Claude |

- Anything can be delegated to Claude by saying so. Both partners should still be able to explain every line submitted.
- Claude reviews with hints first, and gives full solutions only when asked.

## 2. Decisions to approve

| # | Question | Proposal | Why |
|---|---|---|---|
| D1 | How do we recognise the virtual node? | `height == -1`. Real nodes get `height = 0`, `size = 1` when created. | The skeleton already defaults to `height = -1`, `size = 0`. |
| D2 | What is the root's `parent`? | `None` | Loops match the course pseudocode: "while y != Null". |
| D3 | What is `root` in an empty tree? | The shared virtual node | Fewer special cases. The assignment allows it. |
| D4 | Which fields do we add to `TreeList`? | `virtual`, `min_node`, `max_node`, `count` | `first`, `last` and `length` become O(1). See trap T1 for `count`. |
| D5 | Where does rebalancing live? | One shared helper for `insert` and `finger_insert`. Only the search differs. | The assignment asks for one shared implementation. |
| D6 | Does the node where balancing stops (case 3.2) count in `size_updates`? | Yes | Only its size changed. The tester accepts both (case 02), so we pick one and stay consistent. |
| D7 | Array implementation for Part B? | Python `list` with `insert` / `pop`, and operations counted by formula | Shifting cells in a Python loop would take hours. The timings then show fast C shifting, which Q7 must mention. Worth confirming with the course staff. |
| D8 | Linked list for Part B? | **Open.** Use the version from class: singly or doubly linked, with or without a tail pointer | It changes the answers to Q1 and Q4. |
| D9 | `n/2` when `n = 5` (Q6)? | Round down | Not defined in the assignment. |

## 3. Rules

**From the assignment**
- R1. Python 3.15.2. Everything submitted is in one file, `TreeList.py`.
- R2. Do not change existing signatures or delete existing fields. Helpers, new fields and extra parameters with default values are allowed.
- R3. No library data structures such as a search tree.
- R4. No `main`, no prints and no code that runs on import in `TreeList.py`.
- R5. Every operation has the best possible complexity.

**Ours**
- R6. One virtual node per tree. Never write to its fields, including `parent`.
- R7. `delete(x)` relinks nodes. It never copies values between nodes, because callers may hold pointers to them.
- R8. Rotations compute `height` and `size` from the children, lower node first. They never copy a size from the old subtree root.
- R9. In a lazy tree, every size off the left spine is correct. Sizes on the left spine are never trusted.
- R10. A stage is finished only when its tests pass. Then we commit.
- R11. ID numbers never go into git. They are added only to the copy we submit.

*Left spine: the path from the root down through left children to the first node.*

## 4. Functions

### AVLNode

| Function | Output |
|---|---|
| `AVLNode(value)` | a node |
| `is_real_node()` | `True` for a real node, `False` for the virtual one |

### TreeList

| Function | Output | Target complexity |
|---|---|---|
| `TreeList(is_lazy)` | empty tree | $O(1)$ |
| `length()` | number of items | $O(1)$ |
| `retrieve(i)` | `(node or None, search_time)` | $O(\log n)$ |
| `finger_retrieve(i)` | `(node or None, search_time)` | $O(\log i)$ for a valid $i \ge 2$ |
| `insert(i, s)` | `(node, search_time, rotations, upwards_traversals, size_updates)` | $O(\log n)$ |
| `finger_insert(i, s)` | same five values | eager: $O(\log n)$; lazy, insertions only: $O(\log i)$ amortized |
| `delete(x)` | nothing | $O(\log n)$ |
| `list_to_array()` | values in order | $O(n)$ |
| `first()`, `last()` | node or `None` | $O(1)$ |
| `get_root()`, `get_height()` | root / height (`-1` if empty) | $O(1)$ |
| `search(val)` | first index, or `-1` | $O(n)$ |

`retrieve` and `insert` are never called on a lazy tree.

### Proposed helpers

| Helper | Input | Output |
|---|---|---|
| `_update(node)` | real node | nothing; recomputes height and size from the children |
| `_balance_factor(node)` | real node | left height minus right height |
| `_rotate_left(node)`, `_rotate_right(node)` | root of the rotated subtree | the new subtree root |
| `_attach_and_fix(parent, side, s, ...)` | where the new leaf goes | `(node, rotations, upwards_traversals, size_updates)` |
| `_successor(node)`, `_predecessor(node)` | real node | next / previous node, or `None` |

### What the counters mean

| Counter | Definition |
|---|---|
| `search_time` | Found: number of nodes on the simple path from the start node to the target. Not found, or inserting: edges to the last real node + 2. Empty tree: 1. |
| `rotations` | A double rotation counts as 2. |
| `upwards_traversals` | Case 3.3 only: \|BF\| < 2 and the height changed. Not the new node, and not height changes inside rotations. |
| `size_updates` | Nodes where only `size` was updated, after balancing finished. |

## 5. Traps: answer before coding the relevant stage

- T1. In a lazy tree, why can't `length()` return `root.size`?
- T2. Climbing from the first node, when do we stop for `finger_retrieve(i)`, and when for `finger_insert(i, s)`? Is it the same condition? `search_time` counts a *simple* path.
- T3. In a lazy insert, how do we know that we reached the left spine and may stop?
- T4. Can a rotation move a node off the left spine? Is its size correct afterwards?
- T5. What do `retrieve` and `finger_retrieve` return for `i = -1` and for `i = n`?
- T6. After deleting the first or last node, how do `min_node` and `max_node` stay correct?

## 6. Stages

1. `AVLNode`, constructor, and the O(1) functions
2. `retrieve`, `insert` without balancing, `list_to_array`
3. Rotations, balancing and counters
4. `delete`
5. `finger_retrieve` and `finger_insert` on an eager tree
6. Lazy mode
7. `search`, the full test suite and a random stress test against a Python list
8. Part B code: the two extra lists, experiments 1 and 2, tables and graphs
9. Part B writing: Q1 (can start any time) and Q7
10. Submission

## 7. Part B plan

- Structures: A (eager, from root), B (eager, from first node), C (lazy, from first node), linked list, array.
- Q2: $n = 400{,}000$ and 16 values of $i$: 3, 6, ..., 98,304.
- Q3 to Q6: 17 values of $n$: 5, 10, ..., 327,680. Q5 and Q6 average 20 runs.
- Every structure gets the same random indices, from fixed seeds.
- Random insert position: 0 to `length` inclusive. Random delete position: 0 to `length - 1`.
- In experiment 2, the search that finds the node to delete counts in the operations total.
- Results are saved to a file after every run, so a crash loses nothing.

**Running time risk.** With a linked list searched from the head, Q5 takes about $7 \cdot 10^{11}$ steps and Q6 about $9 \cdot 10^{11}$. Assuming roughly 25 ns per step, that is 5 to 6 hours each. Measure small sizes first, then run these overnight.

## 8. Submission checklist

- [ ] `TreeList.py` with usernames, IDs and names in the header comment
- [ ] `TreeList_username1_username2.pdf` with the Part B answers, and usernames, IDs and names in the title
- [ ] `info.txt` with full names in Hebrew and English, IDs and university emails
- [ ] All three inside `TreeList_username1_username2.zip`
- [ ] Uploaded to Moodle by one partner only
- [ ] The course tester passes on the exact file inside the zip

## 9. Still open

- Deadline (it is not in the assignment PDF)
- D8: which linked list was taught in class
- Partner's name and GitHub username
