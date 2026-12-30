from .linkedlist import LinkedList


class Queue:
    def __init__(self):
        self.items = LinkedList()

    def is_empty(self):
        return len(self.items) == 0

    def enqueue(self, item):
        self.items.append(item)

    def dequeue(self):
        if not self.is_empty():
            return self.items.pop_front()
        else:
            raise IndexError("Queue is empty")

    def peek(self):
        if not self.is_empty():
            return self.items.head.value
        else:
            raise IndexError("Queue is empty")

    def __len__(self):
        return len(self.items)
