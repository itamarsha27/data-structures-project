"""Stage 7 tests: exhaustive and large random tests of the whole class.

Run from the project root: python -m unittest discover tests
Set the environment variable STRESS to a number above 1 for longer runs.
"""

import ast
import inspect
import itertools
import math
import os
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_stage2 import in_order
from test_stage3 import avl_shapes
from test_stage4 import tree_of
from test_stage5 import edges_between
import TreeList as module
from TreeList import AVLNode, TreeList

STRESS = int(os.environ.get("STRESS", "1"))
SMALL_SHAPES = [s for h in range(4) for s in avl_shapes(h)]  # all 334 of them
HEIGHT_4 = avl_shapes(4)  # 108,675 shapes, so a normal run takes a sample
ALL_SHAPES = SMALL_SHAPES + random.Random(0).sample(
    HEIGHT_4, min(len(HEIGHT_4), 1000 * STRESS))
GARBAGE = (-10**9, -1, 0, 1, 2, 7, 10**9)


# An independent AVL list on nested (left, right) tuples: the expected shapes.

def height(s):
    return -1 if s is None else 1 + max(height(s[0]), height(s[1]))


def size(s):
    return 0 if s is None else 1 + size(s[0]) + size(s[1])


def balance(left, right):
    if height(left) - height(right) == 2:
        a, b = left
        if height(b) > height(a):
            return (a, b[0]), (b[1], right)
        return a, (b, right)
    if height(right) - height(left) == 2:
        a, b = right
        if height(a) > height(b):
            return (left, a[0]), (a[1], b)
        return (left, a), b
    return left, right


def shape_insert(s, i):
    if s is None:
        return None, None
    left, right = s
    if i <= size(left):
        return balance(shape_insert(left, i), right)
    return balance(left, shape_insert(right, i - size(left) - 1))


def shape_delete(s, i):
    left, right = s
    if i < size(left):
        return balance(shape_delete(left, i), right)
    if i > size(left):
        return balance(left, shape_delete(right, i - size(left) - 1))
    if left is None:
        return right
    if right is None:
        return left
    return balance(left, shape_delete(right, 0))


def expected_insert(s, i, lazy):
    """Return (search_time from the root, rotations, upwards_traversals,
    size_updates) for inserting at index i into shape s."""
    path = []  # (height, sibling's height, went left) from the root down
    while s is not None:
        left, right = s
        if i <= size(left):
            path.append((height(s), height(right), True))
            s = left
        else:
            i -= size(left) + 1
            path.append((height(s), height(left), False))
            s = right
    length = len(path)
    # The lowest path node on the left spine: the first turn right, or the end.
    depth = next((d for d, p in enumerate(path) if not p[2]), length - 1)
    path.reverse()
    spine = length - 1 - depth
    new_height = 0  # of the subtree that we climb from
    for k, (old, sibling, left) in enumerate(path):
        last = max(k, spine) if lazy else length - 1
        if new_height - sibling == 2:
            rotations = 1 if path[k - 1][2] == left else 2
            return length + 1, rotations, k, last - k
        if max(new_height, sibling) + 1 == old:
            return length + 1, 0, k, last - k + 1
        new_height += 1
    return length + 1, 0, length, 0


def shape_of(node):
    if not node.is_real_node():
        return None
    return shape_of(node.left), shape_of(node.right)


def insert_spot_parent(nodes, i):
    """Return the node that the new leaf for index i hangs from."""
    if i > 0 and not nodes[i - 1].right.is_real_node():
        return nodes[i - 1]
    return nodes[i]


def poison(tree, rng):
    """Put garbage in the sizes that a lazy tree must not trust."""
    node = tree.root
    while node.is_real_node():
        if node is not tree.min_node:
            node.size = rng.choice(GARBAGE)
        node = node.left


def make(shape, lazy, rng):
    tree, nodes = tree_of(shape)
    tree.is_lazy = lazy
    if lazy:
        poison(tree, rng)
    return tree, nodes


class Base(unittest.TestCase):
    def check(self, tree, nodes):
        """Check every field of every node against the expected node list."""
        lazy, virtual, seen = tree.is_lazy, tree.virtual, []

        def walk(node, parent, on_spine):
            if node is virtual:
                return -1, 0
            assert node.is_real_node(), "a foreign virtual node"
            assert node.parent is parent, "wrong parent"
            lh, ls = walk(node.left, node, on_spine)
            seen.append(node)
            rh, rs = walk(node.right, node, False)
            assert abs(lh - rh) < 2, "unbalanced"
            assert node.height == 1 + max(lh, rh), "wrong height"
            if not (lazy and on_spine and node is not tree.min_node):
                assert node.size == 1 + ls + rs, "wrong size"
            return node.height, 1 + ls + rs

        top, _ = walk(tree.root, None, True)
        self.assertEqual(len(seen), len(nodes))
        self.assertTrue(all(a is b for a, b in zip(seen, nodes)), "order")
        self.assertEqual(tree.length(), len(nodes))
        self.assertEqual(tree.get_height(), top)
        self.assertIs(tree.get_root(), tree.root)
        self.assertIs(tree.first(), nodes[0] if nodes else None)
        self.assertIs(tree.last(), nodes[-1] if nodes else None)
        self.assertEqual(
            (virtual.value, virtual.left, virtual.right, virtual.parent,
             virtual.height, virtual.size), (None, None, None, None, -1, 0))

    def check_finger_retrieve(self, tree, nodes, i):
        if not nodes:
            expected = None, 1
        elif 0 <= i < len(nodes):
            expected = nodes[i], edges_between(nodes[0], nodes[i]) + 1
        elif i < 0:
            expected = None, 2
        else:
            expected = None, edges_between(nodes[0], nodes[-1]) + 2
        self.assertEqual(tree.finger_retrieve(i), expected, f"i={i}")


class ExhaustiveTest(Base):
    """One operation, at every index, on every AVL shape up to height 3 and
    on a sample of the shapes of height 4 (all of them when STRESS >= 109)."""

    def test_insert(self):
        rng = random.Random(1)
        for shape in [None] + ALL_SHAPES:
            for i in range(size(shape) + 1):
                after = shape_insert(shape, i)
                for mode in ("insert", "finger", "lazy"):
                    lazy = mode == "lazy"
                    if shape is None:
                        tree, nodes = TreeList(lazy), []
                    else:
                        tree, nodes = make(shape, lazy, rng)
                    expected = list(expected_insert(shape, i, lazy))
                    if mode != "insert" and nodes:
                        expected[0] = 2 + edges_between(
                            nodes[0], insert_spot_parent(nodes, i))
                    method = tree.insert if mode == "insert" \
                        else tree.finger_insert
                    node, *numbers = method(i, "new")
                    self.assertEqual(numbers, expected, (shape, i, mode))
                    self.assertEqual(node.value, "new")
                    nodes.insert(i, node)
                    self.check(tree, nodes)
                    self.assertEqual(shape_of(tree.root), after)
                    self.assertEqual(tree.list_to_array(),
                                     [x.value for x in nodes])

    def test_delete(self):
        rng = random.Random(2)
        for shape in ALL_SHAPES:
            for i in range(size(shape)):
                after = shape_delete(shape, i)
                for lazy in (False, True):
                    tree, nodes = make(shape, lazy, rng)
                    values = [x.value for x in nodes]
                    self.assertIsNone(tree.delete(nodes[i]))
                    del nodes[i], values[i]
                    self.check(tree, nodes)
                    self.assertEqual(shape_of(tree.root), after)
                    self.assertEqual([x.value for x in nodes], values)
                    self.assertEqual(tree.list_to_array(), values)

    def test_retrieve_and_search(self):
        rng = random.Random(3)
        for shape in ALL_SHAPES:
            tree, nodes = make(shape, False, rng)
            lazy_tree, lazy_nodes = make(shape, True, rng)
            n = len(nodes)
            for i in range(-2, n + 3):
                self.check_finger_retrieve(tree, nodes, i)
                self.check_finger_retrieve(lazy_tree, lazy_nodes, i)
                poison(lazy_tree, rng)
                node = nodes[min(max(i, 0), n - 1)]
                steps = edges_between(tree.root, node)
                expected = (node, steps + 1) if 0 <= i < n \
                    else (None, steps + 2)
                self.assertEqual(tree.retrieve(i), expected)
            self.check(tree, nodes)
            self.check(lazy_tree, lazy_nodes)
            for t in (tree, lazy_tree):
                for i in range(n):
                    self.assertEqual(t.search(str(i)), i)
                self.assertEqual(t.search("missing"), -1)

    def test_every_order_of_small_operations(self):
        """Every way to insert 6 items, and every order to delete them."""
        rng = random.Random(4)
        for lazy in (False, True):
            for indices in itertools.product(*(range(k) for k in range(1, 7))):
                tree, nodes = TreeList(lazy), []
                for i in indices:
                    nodes.insert(i, tree.finger_insert(i, "x")[0])
                    self.check(tree, nodes)
                    if lazy:
                        poison(tree, rng)
            for order in itertools.permutations(range(6)):
                tree, nodes = TreeList(lazy), []
                for i in range(6):
                    nodes.append(tree.finger_insert(i, str(i))[0])
                for x in [nodes[k] for k in order]:
                    if lazy:
                        poison(tree, rng)
                    tree.delete(x)
                    nodes.remove(x)
                    self.check(tree, nodes)


class StressTest(Base):
    def run_mixed(self, seed, lazy, target, steps, check_every):
        """Grow to about target items, empty the list, and grow again."""
        rng = random.Random(seed)
        tree, nodes, values = TreeList(lazy), [], []
        growing, refills = True, 0
        for step in range(steps):
            if len(nodes) >= target:
                growing = False
            elif not nodes and not growing:
                growing, refills = True, refills + 1
            n = len(nodes)
            if rng.random() < (0.8 if growing else 0.1) or not nodes:
                i = rng.choice((0, n, rng.randint(0, n),
                                min(n, int(2 ** rng.uniform(0, 15)))))
                value = str(rng.randrange(max(1, target)))  # has duplicates
                finger = lazy or rng.random() < 0.5
                parent = insert_spot_parent(nodes, i) if nodes else None
                begin = nodes[0] if finger and nodes else tree.root
                search_time = 2 + edges_between(begin, parent) if nodes else 1
                method = tree.finger_insert if finger else tree.insert
                node, time, *counters = method(i, value)
                self.assertEqual(time, search_time)
                self.assertIn(counters[0], (0, 1, 2))
                self.assertEqual(node.value, value)
                nodes.insert(i, node)
                values.insert(i, value)
            else:
                i = rng.choice((0, n - 1, rng.randrange(n)))
                x = nodes[i]
                way = rng.randrange(4)
                if way == 0 and i == 0:
                    x = tree.first()
                elif way == 1 and i == n - 1:
                    x = tree.last()
                elif way == 2:
                    x = tree.finger_retrieve(i)[0]
                self.assertIs(x, nodes[i])
                tree.delete(x)
                del nodes[i], values[i]
            if lazy:
                poison(tree, rng)
            n = len(nodes)
            self.assertEqual(tree.length(), n)
            self.assertIs(tree.first(), nodes[0] if n else None)
            self.assertIs(tree.last(), nodes[-1] if n else None)
            i = rng.randint(-1, n)
            self.check_finger_retrieve(tree, nodes, i)
            if not lazy and 0 <= i < n:
                self.assertEqual(
                    tree.retrieve(i),
                    (nodes[i], edges_between(tree.root, nodes[i]) + 1))
            if step % check_every == 0 or n < 3:
                self.check(tree, nodes)
                self.assertEqual(tree.list_to_array(), values)
                value = str(rng.randrange(max(1, target)))
                self.assertEqual(tree.search(value), values.index(value)
                                 if value in values else -1)
        self.check(tree, nodes)
        self.assertEqual(tree.list_to_array(), values)
        return refills

    def test_many_small_lists(self):
        refills = 0
        for seed in range(150 * STRESS):
            for lazy in (False, True):
                with self.subTest(seed=seed, lazy=lazy):
                    refills += self.run_mixed(
                        seed, lazy, 1 + seed % 40, 300, 1)
        self.assertGreater(refills, 100, "lists were rarely emptied")

    def test_long_lists(self):
        for seed in range(STRESS):
            for lazy in (False, True):
                with self.subTest(seed=seed, lazy=lazy):
                    refills = self.run_mixed(seed, lazy, 20000, 70000, 2500)
                    self.assertGreaterEqual(refills, 1)

    def test_counters_on_random_trees(self):
        """Compare all the counters with the prediction, up to 200 items."""
        for seed in range(20 * STRESS):
            rng = random.Random(seed)
            trees = TreeList(False), TreeList(False), TreeList(True)
            all_nodes = [], [], []
            for step in range(200):
                i = rng.randint(0, rng.choice((min(step, 5), step)))
                shape = shape_of(trees[0].root)
                for k, (tree, nodes) in enumerate(zip(trees, all_nodes)):
                    method = tree.insert if k == 0 else tree.finger_insert
                    result = method(i, "x")
                    self.assertEqual(result[2:],
                                     expected_insert(shape, i, k == 2)[1:],
                                     (seed, step, k))
                    nodes.insert(i, result[0])
                poison(trees[2], rng)
            for tree, nodes in zip(trees, all_nodes):
                self.check(tree, nodes)

    def test_trees_are_independent(self):
        rng = random.Random(5)
        trees = [(TreeList(k % 2 == 1), []) for k in range(6)]
        for _ in range(1500):
            tree, nodes = rng.choice(trees)
            if nodes and rng.random() < 0.4:
                tree.delete(nodes.pop(rng.randrange(len(nodes))))
            else:
                i = rng.randint(0, len(nodes))
                nodes.insert(i, tree.finger_insert(i, "x")[0])
            for other, other_nodes in trees:
                self.check(other, other_nodes)

    def test_search_finds_the_first_duplicate(self):
        for lazy in (False, True):
            tree = TreeList(lazy)
            self.assertEqual(tree.search("a"), -1)
            values = ["", "b", "a", "", "a", "שלום", "b", "A"]
            for i, value in enumerate(values):
                tree.finger_insert(i, value)
            for value in values:
                self.assertEqual(tree.search(value), values.index(value))
            self.assertEqual(tree.search("z"), -1)


class ComplexityTest(Base):
    """Count visited nodes instead of measuring time."""

    def count_work(self, action):
        """Return how many is_real_node calls the action makes."""
        original, calls = AVLNode.is_real_node, [0]

        def counted(node):
            calls[0] += 1
            return original(node)

        AVLNode.is_real_node = counted
        try:
            action()
        finally:
            AVLNode.is_real_node = original
        return calls[0]

    def counted_tree(self, lazy):
        tree, updates = TreeList(lazy), [0]
        original = tree._update

        def counted_update(node):
            updates[0] += 1
            original(node)

        tree._update = counted_update
        return tree, updates

    def test_logarithmic_operations(self):
        n = 2 ** 14
        for lazy in (False, True):
            rng = random.Random(6)
            tree, nodes = TreeList(lazy), []
            for _ in range(n):
                i = rng.randint(0, len(nodes))
                nodes.insert(i, tree.finger_insert(i, "x")[0])
            self.assertLessEqual(tree.get_height(), 1.4405 * math.log2(n + 2))
            for action in (tree.length, tree.first, tree.last, tree.get_root,
                           tree.get_height):
                self.assertLessEqual(self.count_work(action), 1)
            for i in range(2, n, 7):
                self.assertLessEqual(tree.finger_retrieve(i)[1],
                                     2 * 1.4405 * math.log2(i + 3) + 2)
            self.assertLess(self.count_work(tree.list_to_array), 5 * n)
            for _ in range(2000):
                x = nodes.pop(rng.randrange(len(nodes)))
                self.assertLess(self.count_work(lambda: tree.delete(x)),
                                20 * math.log2(n))

    def test_lazy_insert_cost_depends_on_i_only(self):
        """Experiment 1 of Part B: the cost must not grow with n."""
        for i in (0, 1, 2, 3, 12, 96, 384):
            tree, updates = self.counted_tree(True)
            costs = []
            for n in range(2 ** 15 + 1):
                tree.finger_insert(min(n, i), "x")
                if n in (2 ** 11, 2 ** 12, 2 ** 14, 2 ** 15):
                    costs.append(updates[0])
            small = (costs[1] - costs[0]) / 2 ** 11
            large = (costs[3] - costs[2]) / 2 ** 14
            with self.subTest(i=i, small=small, large=large):
                self.assertLess(abs(large - small), 0.5)
                self.assertLess(large, 3 * math.log2(i + 2) + 5)

    def test_lazy_insert_cost_at_random_indices(self):
        rng = random.Random(7)
        tree, updates = self.counted_tree(True)
        total, count = [0] * 16, [0] * 16
        for n in range(2 ** 15):
            k = rng.randrange(16)
            i = min(n, rng.randrange(2 ** k))
            before = updates[0]
            tree.finger_insert(i, "x")
            if n > 2 ** 14:
                total[k] += updates[0] - before
                count[k] += 1
        for k in range(16):
            self.assertLess(total[k] / count[k], 3 * k + 6, f"i < 2**{k}")


class FileTest(unittest.TestCase):
    """The rules of the assignment about the submitted file."""

    def test_signatures(self):
        expected = {
            "__init__": ["self", "is_lazy"], "length": ["self"],
            "retrieve": ["self", "i"], "finger_retrieve": ["self", "i"],
            "insert": ["self", "i", "s"], "finger_insert": ["self", "i", "s"],
            "delete": ["self", "x"], "list_to_array": ["self"],
            "first": ["self"], "last": ["self"], "get_root": ["self"],
            "get_height": ["self"], "search": ["self", "val"]}
        for name, names in expected.items():
            parameters = inspect.signature(getattr(TreeList, name)).parameters
            self.assertEqual(list(parameters)[:len(names)], names)
            for extra in list(parameters.values())[len(names):]:
                self.assertIsNot(extra.default, extra.empty)
        node = AVLNode("a")
        for field in ("value", "left", "right", "parent", "height", "size"):
            self.assertTrue(hasattr(node, field))

    def test_no_code_outside_the_classes(self):
        code = ast.parse(Path(module.__file__).read_text(encoding="utf-8"))
        self.assertIsInstance(code.body[0], ast.Expr)  # the docstring
        self.assertEqual([type(x) for x in code.body[1:]],
                         [ast.ClassDef] * 2)
        for x in ast.walk(code):
            self.assertNotIsInstance(x, (ast.Import, ast.ImportFrom))
            if isinstance(x, ast.Call) and isinstance(x.func, ast.Name):
                self.assertNotIn(x.func.id, ("print", "input"))


if __name__ == "__main__":
    unittest.main()
