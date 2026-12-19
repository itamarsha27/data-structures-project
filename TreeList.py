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
        
# -------------------------------------------------------------------------------------------- #
# Start of helper functions #
# -------------------------------------------------------------------------------------------- #

    def _new_leaf(self, s): # used in insert\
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

    def _replace_child(self, old, new): # used in rotations
        """Put new in old's place under old's parent (or as the root)"""
        parent = old.parent
        if parent is None:
            self.root = new
        elif parent.left is old:
            parent.left = new
        else:
            parent.right = new
        if new.is_real_node(): # never write to the virtual node
            new.parent = parent

    def _rotate_right(self, node): # node's left child goes up, node goes down to the right
        """Rotate right around node and return the new subtree root"""
        child = node.left
        middle = child.right # the only subtree that changes its parent
        self._replace_child(node, child)
        node.left = middle
        if middle.is_real_node():
            middle.parent = node
        child.right = node
        node.parent = child
        self._update(node) # lower node first
        self._update(child)
        return child

    def _rotate_left(self, node): # mirror image of _rotate_right
        """Rotate left around node and return the new subtree root"""
        child = node.right
        middle = child.left
        self._replace_child(node, child)
        node.right = middle
        if middle.is_real_node():
            middle.parent = node
        child.left = node
        node.parent = child
        self._update(node)
        self._update(child)
        return child

    def _balance_factor(self, node): # return BF of node.
        return node.left.height - node.right.height

    def _rebalance(self, node): # used in insert and delete, after node was updated
        """Fix node if its BF is 2 or -2; return (new subtree root, number of rotations)"""
        bf = self._balance_factor(node)
        if bf == 2: # left side is too high
            if self._balance_factor(node.left) == -1: # zigzag: straighten it first
                self._rotate_left(node.left)
                return self._rotate_right(node), 2
            return self._rotate_right(node), 1
        if bf == -2: # right side is too high
            if self._balance_factor(node.right) == 1: # zigzag: straighten it first
                self._rotate_right(node.right)
                return self._rotate_left(node), 2
            return self._rotate_left(node), 1
        return node, 0 # already balanced

    def _in_order(self, node, result): # runs a in-order traversal on the node's subtree
        if(node.is_real_node()):
            self._in_order(node.left, result)
            result.append(node.value)
            self._in_order(node.right, result)

# -------------------------------------------------------------------------------------------- #
# End of helper functions #
# -------------------------------------------------------------------------------------------- #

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
        curr_node = self.min_node
        search_time = 1
        if(curr_node==None): # if the tree is empty
            return self.retrieve(i)
        while curr_node.size <= i: # finding minimal subtree that has the lowest i nodes
            if(curr_node.parent==None):
                break
            curr_node = curr_node.parent
            self._update(curr_node) # updating in the case that the tree is lazy, until we reach the root of the subtree
            search_time+=1
        new_tree = TreeList(self.is_lazy) # creating a new tree from that subtree
        new_tree.root = curr_node 
        final_node, search_time_from_regular_retrieve = new_tree.retrieve(i) # regular retrieve on that subtree
        return final_node, search_time + search_time_from_regular_retrieve - 1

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
        start = self.root # saving the original start point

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

        rotations = upwards_traversals = size_updates = 0
        reached_spine = False # checker if we got to the left spine
        balanced = False
        while(parent!=None): # go up to the root, fixing height, size and balance
            if(parent == start): # if we reached the start, we are in the left spine
                reached_spine = True
            old_height = parent.height
            self._update(parent)
            if balanced:
                size_updates+=1
            elif abs(self._balance_factor(parent)) == 2:
                parent, count = self._rebalance(parent)
                rotations += count
                balanced = True
            elif parent.height != old_height:
                upwards_traversals += 1
            else:
                size_updates+=1
                balanced = True
            if(self.is_lazy and balanced and reached_spine): # lazy tree: if we are in the left spine and balanced, stop the loop
                break
            parent = parent.parent

        self.count+=1
            
        return (node_to_insert, search_time, rotations, upwards_traversals, size_updates)
    
    def finger_insert(self, i: int, s: str) -> tuple[AVLNode, int, int, int, int]:
        """Insert value s at index i, starting the search at the first node.

        Return the same five items as insert.
        """
        curr_node = self.min_node
        search_time = 1
        if(curr_node==None): # if the tree is empty
            return self.insert(i,s)
        while curr_node.size < i: # finding minimal subtree that has the lowest i nodes
            if(curr_node.parent==None):
                break
            curr_node = curr_node.parent
            self._update(curr_node) # updating in the case that the tree is lazy, until we reach the root of the subtree
            search_time+=1
        old_root = self.root # saving the old root in a temp variable
        self.root = curr_node # moving that subtree to be the main tree
        final_node, search_time_from_regular_insert, rotations, upwards_traversals, size_updates = self.insert(i,s) # regular insert on that subtree
        self.root = old_root # returning the old root, and checking possible rotation on the root
        if(old_root.parent!=None):
            self.root = old_root.parent
        return final_node, search_time + search_time_from_regular_insert - 1, rotations,upwards_traversals,size_updates

    def delete(self, x: AVLNode):
        """Delete the given node by reference."""
        if x.left.is_real_node() and x.right.is_real_node(): # two sons
            y = x.right
            while y.left.is_real_node():
                y = y.left

            if y is x.right: # successor is x's right son
                parent = y
            else: # successor is deeper
                parent = y.parent
                self._replace_child(y, y.right)
                y.right = x.right
                y.right.parent = y

            y.left = x.left
            y.left.parent = y
            self._replace_child(x, y)

        else: # at most one son
            if(not x.left.is_real_node()):
                child = x.right
            else:
                child = x.left
            parent = x.parent
            self._replace_child(x,child)

        while parent!=None:
            self._update(parent)
            parent, _ = self._rebalance(parent)
            parent = parent.parent

        if(self.min_node == x): # updating min node if applicable
            if not x.right.is_real_node():
                self.min_node = x.parent
            else:
                y = x.right
                while y.left.is_real_node():
                    y = y.left
                self.min_node = y

        if(self.max_node == x): # updating max node if applicable
            if not x.left.is_real_node():
              self.max_node = x.parent
            else:
                y = x.left
                while y.right.is_real_node():
                    y = y.right
                self.max_node = y
            
        self.count-=1
            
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