from ..algorithms import tree_operations


class Node:
    def __init__(self, data, payload):
        self.data = data
        self.payload = payload
        self.left = None
        self.right = None
        self.parent = None
        self.color = "red"


class RedBlackTree:
    def __init__(self):
        self.root = None

    def insert(self, key, payload=None):
        parent = None
        current = self.root
        while current is not None:
            parent = current
            if key == current.data:
                return False
            if key < current.data:
                current = current.left
            else:
                current = current.right

        node = Node(key, payload)
        node.parent = parent
        if parent is None:
            self.root = node
        elif key < parent.data:
            parent.left = node
        else:
            parent.right = node

        self.fix_insert(node)
        return True

    def rotate_left(self, node):
        right = node.right
        node.right = right.left
        if right.left is not None:
            right.left.parent = node

        right.parent = node.parent
        if node.parent is None:
            self.root = right
        elif node.parent.left is node:
            node.parent.left = right
        else:
            node.parent.right = right

        right.left = node
        node.parent = right

    def rotate_right(self, node):
        left = node.left
        node.left = left.right
        if left.right is not None:
            left.right.parent = node

        left.parent = node.parent
        if node.parent is None:
            self.root = left
        elif node.parent.left is node:
            node.parent.left = left
        else:
            node.parent.right = left

        left.right = node
        node.parent = left

    def fix_insert(self, node):
        while node.parent is not None and node.parent.color == "red":
            parent = node.parent
            grandparent = parent.parent

            if parent is grandparent.left:
                uncle = grandparent.right
            else:
                uncle = grandparent.left

            if uncle is not None and uncle.color == "red":
                parent.color = "black"
                uncle.color = "black"
                grandparent.color = "red"
                node = grandparent
                continue

            if parent is grandparent.left:
                if node is parent.right:
                    self.rotate_left(parent)
                    parent = node
                parent.color = "black"
                grandparent.color = "red"
                self.rotate_right(grandparent)
            else:
                if node is parent.left:
                    self.rotate_right(parent)
                    parent = node
                parent.color = "black"
                grandparent.color = "red"
                self.rotate_left(grandparent)
            break

        self.root.color = "black"

    def search(self, key):
        node, count = tree_operations.find_node(self.root, key)
        return node is not None, count

    def get(self, key):
        node, count = tree_operations.find_node(self.root, key)
        if node is None:
            return None
        return node.payload

    def traverse(self, order):
        return tree_operations.traverse(self.root, order)

    def to_dict(self):
        return tree_operations.to_dict(self.root)
