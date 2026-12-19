"""Stage 4 tests: delete on an eager tree.

Run from the project root: python -m unittest discover tests
"""

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_stage2 import in_order
from test_stage3 import avl_shapes, build_shape
from TreeList import TreeList

SHAPES = [shape for height in range(4) for shape in avl_shapes(height)]


def tree_of(shape):
    """Return (tree, nodes in index order) for an AVL shape."""
    tree = TreeList(False)
    tree.root = build_shape(tree, shape)
    nodes = in_order(tree.root)
    for k, node in enumerate(nodes):
        node.value = str(k)
    tree.count = len(nodes)
    tree.min_node, tree.max_node = nodes[0], nodes[-1]
    return tree, nodes


def child_count(node):
    return node.left.is_real_node() + node.right.is_real_node()


class DeleteTest(unittest.TestCase):
    def check_tree(self, tree, nodes):
        """Check order, identity, links, fields and balance."""
        seen = in_order(tree.root)
        self.assertEqual([x.value for x in seen], [x.value for x in nodes])
        self.assertTrue(all(a is b for a, b in zip(seen, nodes)),
                        "values were copied between nodes")
        self.assertEqual(tree.length(), len(nodes))
        self.assertIsNone(tree.root.parent)
        for node in nodes:
            for child in (node.left, node.right):
                if child.is_real_node():
                    self.assertIs(child.parent, node, "wrong parent")
                else:
                    self.assertIs(child, tree.virtual)
            self.assertEqual(node.size, len(in_order(node)), "wrong size")
            self.assertEqual(
                node.height, 1 + max(node.left.height, node.right.height),
                "wrong height")
            self.assertLessEqual(
                abs(node.left.height - node.right.height), 1, "unbalanced")
        virtual = tree.virtual
        self.assertEqual(
            (virtual.left, virtual.right, virtual.parent,
             virtual.height, virtual.size),
            (None, None, None, -1, 0), "virtual node changed")

    def check_ends(self, tree, nodes):
        self.assertIs(tree.first(), nodes[0] if nodes else None,
                      "wrong min_node")
        self.assertIs(tree.last(), nodes[-1] if nodes else None,
                      "wrong max_node")

    def delete_everywhere(self, wanted, check):
        """Delete each wanted node from every AVL shape of height 0 to 3."""
        for shape in SHAPES:
            for k in range(len(tree_of(shape)[1])):
                tree, nodes = tree_of(shape)
                x = nodes[k]
                if not wanted(x):
                    continue
                with self.subTest(shape=shape, k=k):
                    tree.delete(x)
                    del nodes[k]
                    check(tree, nodes)

    def test_a_at_most_one_child(self):
        self.delete_everywhere(lambda x: child_count(x) < 2, self.check_tree)

    def test_b_two_children(self):
        self.delete_everywhere(lambda x: child_count(x) == 2, self.check_tree)

    def test_c_first_and_last(self):
        self.delete_everywhere(lambda x: True, self.check_ends)

    def test_d_random_insertions_and_deletions(self):
        for seed in range(30):
            rng = random.Random(seed)
            tree, nodes = TreeList(False), []
            with self.subTest(seed=seed):
                for step in range(150):
                    if nodes and rng.random() < 0.5:
                        tree.delete(nodes.pop(rng.randrange(len(nodes))))
                    else:
                        i = rng.randint(0, len(nodes))
                        nodes.insert(i, tree.insert(i, str(step))[0])
                    self.check_tree(tree, nodes)
                    self.check_ends(tree, nodes)


if __name__ == "__main__":
    unittest.main()
