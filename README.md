# Data Structures Project: AVL Tree List

Programming project for Data Structures (03682158), Tel Aviv University, 2026-2027 semester A.

A list backed by an AVL tree, in two versions chosen by `is_lazy`:

- **Eager** (`is_lazy=False`): every node keeps its subtree size, as taught in class.
- **Lazy** (`is_lazy=True`): sizes on the left spine are not maintained, and searches start at the first node.

## Files

| Path | What it is |
|---|---|
| `TreeList.py` | Part A: the implementation (this file is submitted) |
| `student_tester.py` | Basic tester supplied by the course |
| `docs/` | Assignment instructions and the help presentation |

## Run the tester

Requires Python 3.15.2.

```
python student_tester.py
```
