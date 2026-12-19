"""Stage 1 tests: AVLNode, the constructor, _new_leaf and the O(1) functions.

Run from the project root: python -m unittest discover tests
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from TreeList import AVLNode, TreeList


def build_three(is_lazy):
    """Build B with children A and C by hand, without using insert."""
    tree = TreeList(is_lazy)
    a, b, c = (tree._new_leaf(value) for value in "ABC")
    b.left, b.right = a, c
    a.parent = c.parent = b
    b.height, b.size = 1, 3
    tree.root, tree.min_node, tree.max_node, tree.count = b, a, c, 3
    return tree, a, b, c


class Stage1Test(unittest.TestCase):
    def for_both_modes(self):
        for is_lazy in (False, True):
            with self.subTest(is_lazy=is_lazy):
                yield is_lazy

    def test_empty_tree(self):
        for is_lazy in self.for_both_modes():
            tree = TreeList(is_lazy)
            self.assertIs(tree.is_lazy, is_lazy)
            self.assertEqual(tree.length(), 0)
            self.assertIsNone(tree.first())
            self.assertIsNone(tree.last())
            self.assertIs(tree.get_root(), tree.virtual)
            self.assertEqual(tree.get_height(), -1)

    def test_virtual_node(self):
        virtual = TreeList(False).virtual
        self.assertIsInstance(virtual, AVLNode)
        self.assertIs(virtual.is_real_node(), False)
        self.assertEqual((virtual.height, virtual.size), (-1, 0))

    def test_each_tree_has_its_own_virtual_node(self):
        self.assertIsNot(TreeList(False).virtual, TreeList(False).virtual)

    def test_new_leaf(self):
        for is_lazy in self.for_both_modes():
            tree = TreeList(is_lazy)
            leaf, other = tree._new_leaf("A"), tree._new_leaf("B")
            self.assertIsNot(leaf, other)
            self.assertEqual((leaf.value, other.value), ("A", "B"))
            for node in (leaf, other):
                self.assertIs(node.is_real_node(), True)
                self.assertEqual((node.height, node.size), (0, 1))
                self.assertIs(node.left, tree.virtual)
                self.assertIs(node.right, tree.virtual)
                self.assertIsNone(node.parent)

    def test_new_leaf_changes_neither_tree_nor_virtual_node(self):
        tree = TreeList(False)
        tree_before, virtual_before = dict(vars(tree)), dict(vars(tree.virtual))
        tree._new_leaf("A")
        self.assertEqual(vars(tree), tree_before)
        self.assertEqual(vars(tree.virtual), virtual_before)

    def test_three_nodes(self):
        for is_lazy in self.for_both_modes():
            tree, a, b, c = build_three(is_lazy)
            self.assertEqual(tree.length(), 3)
            self.assertIs(tree.first(), a)
            self.assertIs(tree.last(), c)
            self.assertIs(tree.get_root(), b)
            self.assertEqual(tree.get_height(), 1)

    def test_length_ignores_stale_root_size(self):
        tree, _, root, _ = build_three(True)
        root.size = 2
        self.assertEqual(tree.length(), 3)


if __name__ == "__main__":
    unittest.main()
