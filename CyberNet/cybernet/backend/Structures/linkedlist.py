class Node:
    def __init__(self, value):
        self.value = value
        self.next = None


class LinkedList:
    def __init__(self):
        self.head = None
        self.tail = None
        self._length = 0

    def append(self, value):# add at tail
        new_node = Node(value)
        if self.head is None:            # empty list
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self._length += 1

    def prepend(self, value): # add front
        new_node = Node(value)
        new_node.next = self.head
        self.head = new_node
        if self.tail is None:            # list  empty
            self.tail = new_node
        self._length += 1

    def pop_front(self):# remove from front
        if self.head is None:
            raise IndexError("pop_front from an empty LinkedList")
        first_node = self.head
        self.head = first_node.next
        if self.head is None:            # list is now empty
            self.tail = None
        self._length -= 1
        return first_node.value

    def find(self, predicate):# search
        current = self.head
        while current is not None:
            if predicate(current.value):
                return current.value
            current = current.next
        return None

    def remove_first(self, predicate): # remove an item of given value
        previous = None
        current = self.head
        while current is not None:
            if predicate(current.value):
                if previous is None:             # removing the head
                    self.head = current.next
                else:                            # middle or tail
                    previous.next = current.next
                if current is self.tail:         # removing the tail
                    self.tail = previous
                self._length -= 1
                return current.value
            previous = current
            current = current.next
        return None

    def __iter__(self): #for iterating the linked list
        current = self.head
        while current is not None:
            yield current.value
            current = current.next

    def __len__(self):
        
        return self._length
    
