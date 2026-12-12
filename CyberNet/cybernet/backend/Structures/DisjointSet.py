from HashTable import HashTable


class DisjointSet:
    def __init__(self):
        self._parent = HashTable()     # item -> its parent item
        self._rank = HashTable()       # root item -> rough height of its tree
        self._set_count = 0

    def make_set(self, item):
     # make a new set containing just this item
        if item in self._parent:
            return
        self._parent.put(item, item)   #  it is a root
        self._rank.put(item, 0)
        self._set_count += 1

    def find(self, item):
       # find the root of the set containing this item, with path compression.
        if item not in self._parent:
            raise KeyError(item)

        #  walk up until we reach the root.
        root = item
        while self._parent.get(root) != root:
            root = self._parent.get(root)

        # point every item on the way straight at the root.
        current = item
        while current != root:
            next_item = self._parent.get(current)
            self._parent.put(current, root)
            current = next_item

        return root

    def union(self, first_item, second_item):
     # merge the sets containing the two items. 
        first_root = self.find(first_item)
        second_root = self.find(second_item)
        if first_root == second_root:
            return False                              # same set

        first_rank = self._rank.get(first_root)
        second_rank = self._rank.get(second_root)

        # Attach the shorter tree under the taller one.
        if first_rank < second_rank:
            self._parent.put(first_root, second_root)
        elif first_rank > second_rank:
            self._parent.put(second_root, first_root)
        else:                                         # same height
            self._parent.put(second_root, first_root)
            self._rank.put(first_root, first_rank + 1)

        self._set_count -= 1
        return True

    def connected(self, first_item, second_item):
        # return True if the two items are in the same set
        return self.find(first_item) == self.find(second_item)

    def count_sets(self):
      # return how many disjoint sets there are. 
        return self._set_count

    def __len__(self):
        # return how many items are in all the sets.
        return len(self._parent)
