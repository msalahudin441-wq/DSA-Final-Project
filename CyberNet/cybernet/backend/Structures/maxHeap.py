class MaxHeap:
    def __init__(self):
        self._items = []

    def __len__(self):
        return len(self._items)

    def is_empty(self):
        return len(self._items) == 0

    def peek(self):
        if self.is_empty():
            raise IndexError("MaxHeap is empty.")
        return self._items[0]

    def push(self, value):
        self._items.append(value)
        index = len(self._items) - 1

        while index > 0:
            parent = (index - 1) // 2
            if self._items[parent] >= self._items[index]:
                break
            self._swap(parent, index)
            index = parent

    def pop(self):
        largest = self.peek()
        last = self._items.pop()
        if self.is_empty():
            return largest

        self._items[0] = last
        index = 0
        size = len(self._items)
        while True:
            left = 2 * index + 1
            right = left + 1
            bigger = index

            if left < size and self._items[left] > self._items[bigger]:
                bigger = left
            if right < size and self._items[right] > self._items[bigger]:
                bigger = right
            if bigger == index:
                break

            self._swap(index, bigger)
            index = bigger

        return largest

    def _swap(self, first, second):
        temp = self._items[first]
        self._items[first] = self._items[second]
        self._items[second] = temp
