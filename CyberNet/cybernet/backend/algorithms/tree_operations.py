from ..Structures.stack import Stack


def find_node(root, key):
    current = root
    comparisons = 0
    while current is not None:
        comparisons += 1
        if key == current.data:
            return current, comparisons
        if key < current.data:
            current = current.left
        else:
            current = current.right
    return None, comparisons


def traverse(root, order):
    if order not in ("inorder", "preorder", "postorder"):
        raise ValueError("Unknown traversal order.")

    values = []
    stack = Stack()
    stack.push((root, False))

    while not stack.is_empty():
        node, visit = stack.pop()
        if node is None:
            continue
        if visit:
            values.append(node.data)
            continue

        if order == "postorder":
            stack.push((node, True))
        stack.push((node.right, False))
        if order == "inorder":
            stack.push((node, True))
        stack.push((node.left, False))
        if order == "preorder":
            stack.push((node, True))

    return values


def to_dict(root):
    if root is None:
        return None

    result = {}
    stack = Stack()
    stack.push((root, result))

    while not stack.is_empty():
        node, data = stack.pop()
        data["value"] = node.data
        data["color"] = node.color
        data["left"] = None
        data["right"] = None
        if node.left is not None:
            data["left"] = {}
            stack.push((node.left, data["left"]))
        if node.right is not None:
            data["right"] = {}
            stack.push((node.right, data["right"]))

    return result
