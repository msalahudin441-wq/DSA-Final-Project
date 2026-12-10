if __package__:
    from .linkedlist import LinkedList
else:
    from linkedlist import LinkedList
class Stack:
    def __init__(self):
        self._items = LinkedList()

    def push(self, value):# push a value onto the stack
       
        self._items.prepend(value)

    def pop(self):# remove and return the top value
        if self.is_empty():
            raise IndexError("pop from an empty Stack")
        return self._items.pop_front()

    def peek(self):# return the top value without removing it
        if self.is_empty():
            raise IndexError("peek at an empty Stack")
        return self._items.head.value

    def is_empty(self):
        # O(1).
        return len(self._items) == 0

    def __len__(self):
        # O(1).
        return len(self._items)

    def __iter__(self):
        # Top to bottom. O(n) for a full loop.
        return iter(self._items)

