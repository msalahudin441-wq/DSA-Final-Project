class MinHeap:
    def __init__(self):
        self._items = []          # the array that holds the heap

    def push(self, item):
    #Add an item to the heap
        self._items.append(item)
        self._move_up(len(self._items) - 1)

    def pop(self):
        #Remove and return the smallest item.
        if self.is_empty():
            raise IndexError("pop from an empty MinHeap")

        smallest = self._items[0]
        last_item = self._items.pop()          # take the last item off the end
        if self._items:                        # heap is not empty any more
            self._items[0] = last_item         # put it at the top...
            self._move_down(0)                 #  sink to its place
        return smallest

    def peek(self):
       #Return the smallest item.
        if self.is_empty():
            raise IndexError("peek at an empty MinHeap")
        return self._items[0]

    def is_empty(self):
      
        return len(self._items) == 0

    def __len__(self):
        return len(self._items)

#internal methods 
    def _move_up(self, position):
        #swap with parent while smaller than parent
        while position > 0:
            parent = (position - 1) // 2
            if self._items[position] < self._items[parent]:
                self._swap(position, parent)
                position = parent
            else:
                break

    def _move_down(self, position):
       #swap with smaller child while bigger than either child
        size = len(self._items)
        while True:
            left = 2 * position + 1
            right = 2 * position + 2
            smallest = position

            if left < size and self._items[left] < self._items[smallest]:
                smallest = left
            if right < size and self._items[right] < self._items[smallest]:
                smallest = right

            if smallest == position:           # both children are bigger: done
                break
            self._swap(position, smallest)
            position = smallest

    def _swap(self, first, second):
        self._items[first], self._items[second] = self._items[second], self._items[first]
