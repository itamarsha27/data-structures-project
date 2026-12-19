"""Part A starter for the AVL tree list assignment.

Use Python 3.15.2. Complete the constructors and implement each method
marked with pass. Keep the supplied method
signatures and fields. You may add helper methods and fields.
"""

# username1 - university username of the first student
# id1       - ID number of the first student
# name1     - full name of the first student
# username2 - university username of the second student, if applicable
# id2       - ID number of the second student, if applicable
# name2     - full name of the second student, if applicable


class AVLNode:
    """A real AVL node or the shared virtual node."""

    def __init__(self, value: str | None):
        """Store value and initialize the node's links, height, and size."""
        self.value = value
        self.left = None
        self.right = None
        self.parent = None
        self.height = -1
        self.size = 0
        # TODO Set the links, height, and size for your real and virtual nodes.

    def is_real_node(self) -> bool:
        """Return True for a real node and False for the virtual node."""
        return self.height!=-1


class TreeList:
    """A zero-indexed list backed by an AVL tree.

    Eager trees maintain every subtree size. Lazy trees may leave the stored
    sizes on the left spine stale and use the finger methods for indexed
    retrieval and insertion.
    """

    def __init__(self, is_lazy: bool):
        """Initialize an empty tree with one shared virtual node."""
        # is_lazy is True for a lazy tree and False for an eager (not lazy) tree.
        self.is_lazy = is_lazy
        self.virtual = AVLNode(None)
        self.root = self.virtual
        self.min_node = None
        self.max_node = None
        self.count = 0
        

    def _new_leaf(self, s): # used in __
        """Create and return a new leaf with value s"""
        leaf = AVLNode(s)
        leaf.height=0
        leaf.size=1
        leaf.right = self.virtual
        leaf.left = self.virtual
        return leaf

    def _update(self, node): # used in insert for updating height and size
        """Updates size and height for a single node according to its sons"""
        node.height = max(node.left.height,node.right.height) + 1
        node.size = 1 + node.left.size + node.right.size

    def _in_order(self, node, result): # runs a in-order traversal on the node's subtree
        if(node.is_real_node()):
            self._in_order(node.left, result)
            result.append(node.value)
            self._in_order(node.right, result)


    def length(self) -> int:
        """Return the number of items."""
        return self.count

    def retrieve(self, i: int) -> tuple[AVLNode | None, int]:
        """Return (node, search_time), searching from the root.

        For an invalid index, return None as the node and count the path
        through the virtual gap. An empty tree has search_time 1.
        """
        curr_node = self.root
        search_time = 1
        while(curr_node.is_real_node()):
            if(i<curr_node.left.size):
                curr_node = curr_node.left
            elif(i>curr_node.left.size):
                i-=(curr_node.left.size + 1)
                curr_node = curr_node.right
            else:
                return (curr_node,search_time)
            search_time+=1
        return (None, search_time)

    def finger_retrieve(self, i: int) -> tuple[AVLNode | None, int]:
        """Return (node, search_time) for index i, starting at the first node.

        Use the same conventions as retrieve for missing indices and empty trees.
        """
        pass

    def insert(self, i: int, s: str) -> tuple[AVLNode, int, int, int, int]:
        """Insert value s at index i, starting the search at the root.

        Return (node, search_time, rotations, upwards_traversals, size_updates).
        The node in the result is the newly inserted node.
        """
        node_to_insert = self._new_leaf(s)
        search_time = 1
        curr_node = self.root
        parent = None
        side = None
        orig_index = i

        while (curr_node.is_real_node()): # go down to the empty spot where the leaf belongs
            parent = curr_node
            if(i<=curr_node.left.size):
                side = "left"
                curr_node = curr_node.left
            else:
                side = "right"
                i-= (curr_node.left.size+1)
                curr_node = curr_node.right
            search_time+=1

        if parent is None: # checking where we need to insert the node, and inserting it
            self.root = node_to_insert
            node_to_insert.parent = parent
        elif side=="left":
            parent.left = node_to_insert
            node_to_insert.parent = parent
        else:
            parent.right = node_to_insert
            node_to_insert.parent = parent  

        if(orig_index == 0): # update min_node and max_node accordingly to what was inserted
            self.min_node = node_to_insert
        if(orig_index == self.count):
            self.max_node = node_to_insert

        while(parent!=None): # go up to the root, fixing height and size
            self._update(parent)
            parent = parent.parent

        self.count+=1
            
        return (node_to_insert, search_time, 0, 0, 0)
    
    def finger_insert(self, i: int, s: str) -> tuple[AVLNode, int, int, int, int]:
        """Insert value s at index i, starting the search at the first node.

        Return the same five items as insert.
        """
        pass

    def delete(self, x: AVLNode):
        """Delete the given node by reference."""
        pass

    def list_to_array(self) -> list[str]:
        """Return values in index order."""
        result = []
        self._in_order(self.root, result)
        return result

    def first(self) -> AVLNode | None:
        """Return the first node, or None if empty."""
        return self.min_node

    def last(self) -> AVLNode | None:
        """Return the last node, or None if empty."""
        return self.max_node

    def get_root(self) -> AVLNode | None:
        """return the root of the tree"""
        return self.root

    def get_height(self) -> int:
        """Return the tree height, or -1 if empty."""
        return self.root.height

    def search(self, val: str) -> int:
        """Return the first index containing val, or -1 if absent."""
        values_list = self.list_to_array()
        for i in range(len(values_list)):
            if values_list[i] == val:
                return i
        return -1