"""Stage 6 tests: a lazy tree, used only through the finger methods.

Run from the project root: python -m unittest discover tests
"""

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_stage2 import in_order
from test_stage5 import edges_between
from TreeList import TreeList


class LazyTreeTest(unittest.TestCase):
    def check_tree(self, tree, nodes):
        """Check everything except the sizes on the left spine."""
        seen = in_order(tree.root)
        self.assertEqual([x.value for x in seen], [x.value for x in nodes])
        self.assertTrue(all(a is b for a, b in zip(seen, nodes)))
        self.assertEqual(tree.length(), len(nodes))
        self.assertIs(tree.first(), nodes[0] if nodes else None)
        self.assertIs(tree.last(), nodes[-1] if nodes else None)
        self.assertIsNone(tree.root.parent)
        self.check_subtree(tree, tree.root, True)
        virtual = tree.virtual
        self.assertEqual(
            (virtual.left, virtual.right, virtual.parent,
             virtual.height, virtual.size), (None, None, None, -1, 0))

    def check_subtree(self, tree, node, on_spine):
        """Check links, heights, balance and sizes; return (height, size)."""
        if not node.is_real_node():
            return -1, 0
        for child in (node.left, node.right):
            if child.is_real_node():
                self.assertIs(child.parent, node, "wrong parent")
        left_height, left_size = self.check_subtree(tree, node.left, on_spine)
        right_height, right_size = self.check_subtree(tree, node.right, False)
        height = 1 + max(left_height, right_height)
        size = 1 + left_size + right_size
        self.assertEqual(node.height, height, "wrong height")
        self.assertLessEqual(abs(left_height - right_height), 1, "unbalanced")
        if not on_spine:
            self.assertEqual(node.size, size, "wrong size off the left spine")
        return height, size

    def check_retrieve(self, tree, nodes, i):
        node, search_time = tree.finger_retrieve(i)
        if 0 <= i < len(nodes):
            self.assertIs(node, nodes[i])
            self.assertEqual(search_time, edges_between(nodes[0], node) + 1)
        else:
            self.assertIsNone(node)

    def run_random(self, seed, delete_chance, near_start):
        """Run the same operations on a lazy tree and on an eager twin."""
        rng = random.Random(seed)
        lazy, twin, nodes = TreeList(True), TreeList(False), []
        for step in range(150):
            if nodes and rng.random() < delete_chance:
                i = rng.randrange(len(nodes))
                lazy.delete(nodes.pop(i))
                twin.delete(twin.finger_retrieve(i)[0])
            else:
                top = min(3, len(nodes)) if near_start else len(nodes)
                i = rng.randint(0, top)
                result = lazy.finger_insert(i, str(step))
                expected = twin.finger_insert(i, str(step))
                # size_updates may be smaller in the lazy tree.
                self.assertEqual(result[1:4], expected[1:4],
                                 "search_time or balancing counters")
                self.assertLessEqual(result[4], expected[4])
                nodes.insert(i, result[0])
            self.check_tree(lazy, nodes)
            self.check_retrieve(lazy, nodes, rng.randint(-1, len(nodes)))
        for i in range(-1, len(nodes) + 2):
            self.check_retrieve(lazy, nodes, i)

    def test_a_random_insertions(self):
        for seed in range(30):
            with self.subTest(seed=seed):
                self.run_random(seed, 0, seed % 2 == 0)

    def test_b_random_insertions_and_deletions(self):
        for seed in range(60):
            with self.subTest(seed=seed):
                self.run_random(seed, 0.3 if seed % 2 else 0.5, seed % 4 < 2)

    def test_c_insert_stops_early(self):
        """Inserting at index 0 must cost O(1) amortized, not O(log n)."""
        tree = TreeList(True)
        original, calls = tree._update, [0]

        def counted_update(node):
            calls[0] += 1
            original(node)

        tree._update = counted_update
        n = 20000
        for _ in range(n):
            tree.finger_insert(0, "a")
        self.assertLess(calls[0] / n, 7, "the climb does not stop early")


if __name__ == "__main__":
    unittest.main()
