from ..algorithms import tree_operations


class Node:
    def __init__(self, data):
        self.data = data
        self.left = None
        self.right = None
        self.color = None


class BST:
    def __init__(self):
        self.root = None

    def insert(self, key):
        if self.root is None:
            self.root = Node(key)
            return True

        current = self.root
        while current is not None:
            if key == current.data:
                return False
            if key < current.data:
                if current.left is None:
                    current.left = Node(key)
                    return True
                current = current.left
            else:
                if current.right is None:
                    current.right = Node(key)
                    return True
                current = current.right

    def Insert(self, key):
        return self.insert(key)

    def search(self, key):
        node, count = tree_operations.find_node(self.root, key)
        return node is not None, count

    def deletion(self, key):
        parent = None
        current = self.root
        while current is not None and current.data != key:
            parent = current
            if key < current.data:
                current = current.left
            else:
                current = current.right

        if current is None:
            return False

        if current.left is not None and current.right is not None:
            parent = current
            successor = current.right
            while successor.left is not None:
                parent = successor
                successor = successor.left
            current.data = successor.data
            current = successor

        child = current.left
        if child is None:
            child = current.right

        if parent is None:
            self.root = child
        elif parent.left is current:
            parent.left = child
        else:
            parent.right = child
        return True

    def traverse(self, order):
        return tree_operations.traverse(self.root, order)

    def to_dict(self):
        return tree_operations.to_dict(self.root)
