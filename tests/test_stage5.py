"""Stage 5 tests: finger_retrieve and finger_insert on an eager tree.

Run from the project root: python -m unittest discover tests
"""

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_stage4  # not DeleteTest itself, or its tests would run twice
from test_stage4 import SHAPES, tree_of
from TreeList import TreeList


def path_to_root(node):
    path = []
    while node is not None:
        path.append(node)
        node = node.parent
    return path


def edges_between(a, b):
    """Return the number of edges on the simple path between two nodes."""
    up_a, up_b = path_to_root(a), path_to_root(b)
    while up_a and up_b and up_a[-1] is up_b[-1]:
        up_a.pop()
        up_b.pop()
    return len(up_a) + len(up_b)


class FingerRetrieveTest(unittest.TestCase):
    def check_all(self, tree, nodes):
        first, last = nodes[0], nodes[-1]
        for i, node in enumerate(nodes):
            found, search_time = tree.finger_retrieve(i)
            self.assertIs(found, node, f"wrong node for i={i}")
            self.assertEqual(search_time, edges_between(first, node) + 1,
                             f"wrong search_time for i={i}")
        self.assertEqual(tree.finger_retrieve(-1), (None, 2), "i=-1")
        for i in (len(nodes), len(nodes) + 3):
            self.assertEqual(tree.finger_retrieve(i),
                             (None, edges_between(first, last) + 2), f"i={i}")

    def test_a_empty_tree(self):
        for i in (-1, 0, 1):
            self.assertEqual(TreeList(False).finger_retrieve(i), (None, 1))

    def test_b_all_small_shapes(self):
        for shape in SHAPES:
            with self.subTest(shape=shape):
                self.check_all(*tree_of(shape))

    def test_c_random_tree(self):
        rng = random.Random(0)
        tree, nodes = TreeList(False), []
        for step in range(300):
            i = rng.randint(0, len(nodes))
            nodes.insert(i, tree.insert(i, str(step))[0])
            if step % 3 == 2:
                tree.delete(nodes.pop(rng.randrange(len(nodes))))
        self.check_all(tree, nodes)


class FingerInsertTest(unittest.TestCase):
    check_tree = test_stage4.DeleteTest.check_tree
    check_ends = test_stage4.DeleteTest.check_ends

    def check_insert(self, tree, nodes, twin, i, value):
        """Finger-insert into tree, and compare with insert on its twin."""
        expected_time = 1
        if nodes:
            # The empty spot for i is right of node i - 1 or left of node i.
            if i > 0 and not nodes[i - 1].right.is_real_node():
                spot_parent = nodes[i - 1]
            else:
                spot_parent = nodes[i]
            expected_time = edges_between(nodes[0], spot_parent) + 2
        node, search_time, *counters = tree.finger_insert(i, value)
        self.assertEqual(node.value, value)
        self.assertEqual(search_time, expected_time, "wrong search_time")
        self.assertEqual(counters, list(twin.insert(i, value)[2:]),
                         "counters differ from insert")
        nodes.insert(i, node)
        self.check_tree(tree, nodes)
        self.check_ends(tree, nodes)

    def test_d_insert_into_empty_tree(self):
        self.check_insert(TreeList(False), [], TreeList(False), 0, "A")

    def test_e_insert_into_all_small_shapes(self):
        for shape in SHAPES:
            for i in range(len(tree_of(shape)[1]) + 1):
                with self.subTest(shape=shape, i=i):
                    tree, nodes = tree_of(shape)
                    self.check_insert(tree, nodes, tree_of(shape)[0], i, "new")

    def test_f_random_finger_insertions(self):
        rng = random.Random(0)
        tree, nodes, twin = TreeList(False), [], TreeList(False)
        for step in range(300):
            i = rng.randint(0, len(nodes))
            self.check_insert(tree, nodes, twin, i, str(step))


if __name__ == "__main__":
    unittest.main()
