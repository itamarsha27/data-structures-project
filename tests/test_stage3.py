"""Stage 3 tests: rotations, rebalancing, and insert with its counters.

Run from the project root: python -m unittest discover tests
"""

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_stage2 import build_tree, in_order
from TreeList import TreeList


class RotationTest(unittest.TestCase):
    def check_tree(self, tree, nodes):
        """Check order, links, heights, sizes and the virtual node."""
        self.assertEqual(in_order(tree.root), nodes)
        self.assertIsNone(tree.root.parent)
        for node in nodes:
            for child in (node.left, node.right):
                if child.is_real_node():
                    self.assertIs(child.parent, node)
                else:
                    self.assertIs(child, tree.virtual)
            self.assertEqual(node.size, len(in_order(node)))
            self.assertEqual(
                node.height, 1 + max(node.left.height, node.right.height))
        virtual = tree.virtual
        self.assertEqual(
            (virtual.left, virtual.right, virtual.parent,
             virtual.height, virtual.size),
            (None, None, None, -1, 0))

    def fix_ancestors(self, tree, node):
        """A rotation fixes two nodes; the climb above it fixes the rest."""
        while node is not None:
            tree._update(node)
            node = node.parent

    def rotate_everywhere(self, rotate, undo, side):
        """Rotate around every possible node, then undo the rotation."""
        for n in range(2, 33):
            for k in range(n):
                tree, nodes, _ = build_tree([str(j) for j in range(n)])
                node = nodes[k]
                child = getattr(node, side)
                if not child.is_real_node():
                    continue
                with self.subTest(n=n, k=k):
                    shape = [(x.left, x.right, x.parent) for x in nodes]
                    top = getattr(tree, rotate)(node)
                    self.assertIs(top, child)
                    self.assertIs(node.parent, child)
                    self.fix_ancestors(tree, top.parent)
                    self.check_tree(tree, nodes)
                    self.assertIs(getattr(tree, undo)(top), node)
                    self.fix_ancestors(tree, node.parent)
                    self.check_tree(tree, nodes)
                    self.assertEqual(
                        [(x.left, x.right, x.parent) for x in nodes], shape)

    def test_rotate_right(self):
        self.rotate_everywhere("_rotate_right", "_rotate_left", "left")

    def test_rotate_left(self):
        self.rotate_everywhere("_rotate_left", "_rotate_right", "right")


def avl_shapes(height):
    """Return every AVL shape of this height, as nested (left, right) pairs."""
    if height == -1:
        return [None]
    if height == 0:
        return [(None, None)]
    high, low = avl_shapes(height - 1), avl_shapes(height - 2)
    return ([(a, b) for a in high for b in high]
            + [(a, b) for a in high for b in low]
            + [(a, b) for a in low for b in high])


def build_shape(tree, shape):
    """Build the subtree of a shape and return its root."""
    if shape is None:
        return tree.virtual
    node = tree._new_leaf("x")
    node.left = build_shape(tree, shape[0])
    node.right = build_shape(tree, shape[1])
    for child in (node.left, node.right):
        if child.is_real_node():
            child.parent = node
    node.height = 1 + max(node.left.height, node.right.height)
    node.size = 1 + node.left.size + node.right.size
    return node


class RebalanceTest(RotationTest):
    # The inherited rotation tests belong to the base class only.
    test_rotate_right = None
    test_rotate_left = None

    def for_every_shape(self, left_height, right_height, check):
        """Run check on each node whose children are AVL trees, also when
        the node is the left or the right child of a parent."""
        for left in avl_shapes(left_height):
            for right in avl_shapes(right_height):
                for place in ("root", "left", "right"):
                    tree = TreeList(False)
                    shape = (left, right)
                    if place == "root":
                        tree.root = node = build_shape(tree, shape)
                    else:
                        other = (None, None)
                        tree.root = build_shape(
                            tree,
                            (shape, other) if place == "left"
                            else (other, shape))
                        node = getattr(tree.root, place)
                    with self.subTest(shape=shape, place=place):
                        check(tree, node, place)

    def test_balance_factor(self):
        def check(tree, node, place):
            self.assertEqual(tree._balance_factor(node),
                             node.left.height - node.right.height)
        for left, right in ((-1, -1), (1, -1), (2, 0), (2, 1), (1, 2), (0, 2)):
            self.for_every_shape(left, right, check)

    def test_unbalanced(self):
        def check(tree, node, place):
            nodes = in_order(tree.root)
            if node.left.height > node.right.height:
                inner, outer = node.left.right, node.left.left
            else:
                inner, outer = node.right.left, node.right.right
            expected = 2 if inner.height > outer.height else 1
            top, rotations = tree._rebalance(node)
            self.assertEqual(rotations, expected)
            self.assertIs(
                top, tree.root if place == "root" else getattr(tree.root, place))
            self.fix_ancestors(tree, top.parent)
            self.check_tree(tree, nodes)
            for below in in_order(top):
                self.assertLessEqual(
                    abs(below.left.height - below.right.height), 1)
        for left, right in ((1, -1), (2, 0), (0, 2), (-1, 1)):
            self.for_every_shape(left, right, check)

    def test_balanced_node_is_left_alone(self):
        def check(tree, node, place):
            self.assertEqual(tree._rebalance(node), (node, 0))
        for left, right in ((-1, -1), (1, 1), (2, 1), (1, 2)):
            self.for_every_shape(left, right, check)


def expected_counters(tree, i):
    """Predict (rotations, upwards_traversals, size_updates) for inserting
    at index i, from the tree as it is before the insertion."""
    path, node = [], tree.root  # (node, went left) from the root down
    while node.is_real_node():
        left = i <= node.left.size
        path.append((node, left))
        if left:
            node = node.left
        else:
            i -= node.left.size + 1
            node = node.right
    path.reverse()
    height = 0  # new height of the subtree we climb from
    for k, (node, left) in enumerate(path):
        sibling = node.right if left else node.left
        if height - sibling.height == 2:
            rotations = 1 if path[k - 1][1] == left else 2
            return rotations, k, len(path) - k - 1
        if 1 + max(height, sibling.height) == node.height:
            return 0, k, len(path) - k
        height += 1
    return 0, len(path), 0


class BalancedInsertTest(RotationTest):
    test_rotate_right = None
    test_rotate_left = None

    def insert_all(self, indices):
        """Insert at each index, checking everything after every step."""
        tree, values = TreeList(False), []
        for step, i in enumerate(indices):
            expected = expected_counters(tree, i)
            values.insert(i, str(step))
            node, _, *counters = tree.insert(i, str(step))
            message = f"insertion number {step + 1}, at index {i}"
            self.assertEqual(tree.list_to_array(), values, message)
            nodes = in_order(tree.root)
            self.assertIs(node, nodes[i], message)
            self.assertIs(tree.first(), nodes[0], message)
            self.assertIs(tree.last(), nodes[-1], message)
            self.assertEqual(tree.length(), len(values), message)
            self.check_tree(tree, nodes)
            for x in nodes:
                self.assertLessEqual(
                    abs(x.left.height - x.right.height), 1,
                    "unbalanced after " + message)
            self.assertEqual(
                tuple(counters), expected,
                "(rotations, upwards_traversals, size_updates) after "
                + message)
        return tree

    def test_assignment_example(self):
        # Insert 3, then 1, then 2 between them.
        tree = TreeList(False)
        self.assertEqual(tree.insert(0, "3")[2:], (0, 0, 0))
        self.assertEqual(tree.insert(0, "1")[2:], (0, 1, 0))
        self.assertEqual(tree.insert(1, "2")[2:], (2, 1, 0))
        self.assertEqual(tree.get_root().value, "2")

    def test_at_the_start(self):
        self.insert_all([0] * 100)

    def test_at_the_end(self):
        self.insert_all(range(100))

    def test_random(self):
        for seed in range(50):
            rng = random.Random(seed)
            with self.subTest(seed=seed):
                self.insert_all([rng.randint(0, n) for n in range(60)])

    def test_height_stays_logarithmic(self):
        tree = TreeList(False)
        for k in range(2 ** 12 - 1):
            tree.insert(k, "x")
        self.assertEqual(tree.get_height(), 11)


if __name__ == "__main__":
    unittest.main()
