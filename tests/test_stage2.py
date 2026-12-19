"""Stage 2 tests: retrieve, insert, list_to_array, search. Balance is not checked here.

Run from the project root: python -m unittest discover tests
"""

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from TreeList import TreeList


def build_tree(values):
    """Return (tree, nodes in index order, depth of each node in nodes)."""
    tree = TreeList(False)
    nodes, depths = [], []

    def build(low, high, depth):
        if low == high:
            return tree.virtual
        middle = (low + high - 1) // 2
        node = tree._new_leaf(values[middle])
        node.left = build(low, middle, depth + 1)
        nodes.append(node)
        depths.append(depth)
        node.right = build(middle + 1, high, depth + 1)
        for child in (node.left, node.right):
            if child.is_real_node():
                child.parent = node
        node.height = 1 + max(node.left.height, node.right.height)
        node.size = high - low
        return node

    tree.root = build(0, len(values), 0)
    tree.count = len(values)
    if nodes:
        tree.min_node, tree.max_node = nodes[0], nodes[-1]
    return tree, nodes, depths


class RetrieveTest(unittest.TestCase):
    def test_empty_tree(self):
        tree = TreeList(False)
        for i in (-1, 0, 1):
            with self.subTest(i=i):
                self.assertEqual(tree.retrieve(i), (None, 1))

    def test_every_valid_index(self):
        for n in range(1, 33):
            tree, nodes, depths = build_tree([str(k) for k in range(n)])
            for i in range(n):
                with self.subTest(n=n, i=i):
                    node, search_time = tree.retrieve(i)
                    self.assertIs(node, nodes[i])
                    self.assertEqual(search_time, depths[i] + 1)

    def test_invalid_indices(self):
        # The search falls off next to the first or the last node.
        for n in range(1, 33):
            tree, _, depths = build_tree([str(k) for k in range(n)])
            for i, depth in ((-2, depths[0]), (-1, depths[0]),
                             (n, depths[-1]), (n + 1, depths[-1])):
                with self.subTest(n=n, i=i):
                    self.assertEqual(tree.retrieve(i), (None, depth + 2))


def in_order(node):
    """Return the real nodes below node, in index order."""
    if not node.is_real_node():
        return []
    return in_order(node.left) + [node] + in_order(node.right)


def gap_search_time(tree, i):
    """Return the number of nodes from the root to the gap before index i."""
    node, visited = tree.root, 1
    while node.is_real_node():
        if i <= node.left.size:
            node = node.left
        else:
            i -= node.left.size + 1
            node = node.right
        visited += 1
    return visited


class InsertTest(unittest.TestCase):
    def check_links(self, tree, values):
        """Check order and parent links."""
        nodes = in_order(tree.root)
        self.assertEqual([node.value for node in nodes], values)
        self.assertIsNone(tree.root.parent)
        for node in nodes:
            for child in (node.left, node.right):
                if child.is_real_node():
                    self.assertIs(child.parent, node, "wrong parent")
                else:
                    self.assertIs(child, tree.virtual)

    def check_fields(self, tree):
        """Check count, min_node, max_node and the virtual node."""
        nodes = in_order(tree.root)
        self.assertEqual(tree.length(), len(nodes))
        self.assertIs(tree.first(), nodes[0], "wrong min_node")
        self.assertIs(tree.last(), nodes[-1], "wrong max_node")
        virtual = tree.virtual
        self.assertEqual((virtual.height, virtual.size), (-1, 0))
        self.assertEqual((virtual.left, virtual.right, virtual.parent),
                         (None, None, None))

    def check_heights_and_sizes(self, tree):
        for node in in_order(tree.root):
            self.assertEqual(node.size, len(in_order(node)), "wrong size")
            self.assertEqual(
                node.height, 1 + max(node.left.height, node.right.height),
                "wrong height")

    def insert_everywhere(self, check):
        """Insert once at every index of trees with 0 to 12 nodes.

        Call check(tree, values, i, expected_time, result) after each one.
        """
        for n in range(13):
            for i in range(n + 1):
                with self.subTest(n=n, i=i):
                    values = [str(k) for k in range(n)]
                    tree, _, _ = build_tree(values)
                    expected_time = gap_search_time(tree, i)
                    values.insert(i, "X")
                    result = tree.insert(i, "X")
                    check(tree, values, i, expected_time, result)

    def test_links(self):
        def check(tree, values, i, _, result):
            self.check_links(tree, values)
            self.assertIs(result[0], in_order(tree.root)[i])
        self.insert_everywhere(check)

    def test_search_time(self):
        def check(tree, values, i, expected_time, result):
            self.assertEqual(len(result), 5)
            self.assertEqual(result[1], expected_time)
        self.insert_everywhere(check)

    def test_tree_fields(self):
        self.insert_everywhere(lambda tree, *_: self.check_fields(tree))

    def test_heights_and_sizes(self):
        self.insert_everywhere(
            lambda tree, *_: self.check_heights_and_sizes(tree))

    def test_random_sequences(self):
        for seed in range(50):
            rng = random.Random(seed)
            tree, values = TreeList(False), []
            with self.subTest(seed=seed):
                for step in range(40):
                    i = rng.randint(0, len(values))
                    expected_time = gap_search_time(tree, i)
                    values.insert(i, str(step))
                    node, search_time, *_ = tree.insert(i, str(step))
                    self.assertEqual(search_time, expected_time)
                    self.check_links(tree, values)
                    self.check_fields(tree)
                    self.check_heights_and_sizes(tree)
                    self.assertIs(tree.retrieve(i)[0], node)


class ListToArrayTest(unittest.TestCase):
    def test_hand_built_trees(self):
        for n in range(33):
            values = [str(k) for k in range(n)]
            tree, _, _ = build_tree(values)
            with self.subTest(n=n):
                self.assertEqual(tree.list_to_array(), values)

    def test_each_call_returns_a_new_list(self):
        tree, _, _ = build_tree(["A", "B", "C"])
        tree.list_to_array().append("X")
        self.assertEqual(tree.list_to_array(), ["A", "B", "C"])

    def test_after_random_insertions(self):
        rng = random.Random(0)
        tree, values = TreeList(False), []
        for step in range(200):
            i = rng.randint(0, len(values))
            values.insert(i, str(step))
            tree.insert(i, str(step))
            self.assertEqual(tree.list_to_array(), values)


class SearchTest(unittest.TestCase):
    def test_empty_tree(self):
        self.assertEqual(TreeList(False).search("A"), -1)

    def test_every_position(self):
        for n in range(1, 33):
            values = [str(k) for k in range(n)]
            tree, _, _ = build_tree(values)
            for i in range(n):
                with self.subTest(n=n, i=i):
                    self.assertEqual(tree.search(values[i]), i)
            self.assertEqual(tree.search("absent"), -1)

    def test_duplicates_return_the_first_index(self):
        rng = random.Random(0)
        for n in range(1, 33):
            values = [rng.choice("ABCD") for _ in range(n)]
            tree, _, _ = build_tree(values)
            for value in "ABCDE":
                expected = values.index(value) if value in values else -1
                with self.subTest(values=values, value=value):
                    self.assertEqual(tree.search(value), expected)


if __name__ == "__main__":
    unittest.main()
