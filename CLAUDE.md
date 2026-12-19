# Data Structures project: AVL tree list

University course project (Tel Aviv University, 03682158), done by Itamar and a partner. The course explicitly allows using LLMs.

Read `CONTRACT.md` before doing anything. It holds the decisions, rules, function table, traps, stages and Part B plan.
The assignment is `docs/proj_2026_2027_A.pdf`, and the lazy tree is explained in the help presentation PDF next to it.

## Basis for the eager tree (`is_lazy=False`)
The students base the first, non-lazy implementation on the course lecture deck "AVL_Extensions" (Lectures 4+5, Fall 2026). Follow its algorithms and terms:
- Insertion rebalancing: slides 16-33. Deletion rebalancing: slides 34-44.
- `size` and Select: slides 58-75. Maintaining `size`: slides 86-92.
- Finger search from the minimum: slides 97-100.
- List as a tree, insert and delete: slides 101-105.
- The lazy tree is not in this deck, only in the help presentation.

## Language
- Reply in Hebrew. Start every line, heading and list item with a Hebrew word, not a Latin term or symbol, so it displays right to left.
- Code, code comments, file names and commit messages stay in English.
- Write formulas in LaTeX.

## Roles
- The students write Part A (`TreeList.py`) and the theory answers. Claude reviews.
- Do not write or edit code in `TreeList.py` unless explicitly asked to in that message.
- When something is wrong: say what breaks, give a small failing example and a hint. Give the full solution only when asked.
- Give generous hints, be warm and direct, and do not flatter. Explain non-trivial terms when they first come up.
- Claude writes the tests in `tests/` and the Part B experiment and plotting code.
- Work one stage at a time. A stage is done when its tests pass.

## Environment
- Windows, Python 3.15.2, virtual environment in `.venv`.
- Course tester: `python student_tester.py`. It imports `TreeList`, so the file must be named exactly `TreeList.py`.

## Never
- Never change the skeleton's signatures or delete its fields.
- Never put ID numbers in any file tracked by git.
- Never add prints, a `main` or code that runs on import to `TreeList.py`.

## Status (2026-12-19)
- Done: repo, Python, virtual environment, contract draft.
- Waiting on the students: approval of contract decisions D1-D9, the deadline, and which linked list was taught in class (D8).
- Next: stage 1 (`AVLNode`, the constructor, `length`, `first`, `last`, `get_root`, `get_height`) and trap T1.
