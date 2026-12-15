if __package__:
    from .linkedlist import LinkedList
else:
    from linkedlist import LinkedList


class Entry:
    # Represents a key-value pair stored in the hash table.

    def __init__(self, key, value):
        self.key = key
        self.value = value

    def __eq__(self, other):
        if not isinstance(other, Entry):
            return NotImplemented
        return self.key == other.key


class HashTable:
    def __init__(self, initial_capacity=8):
        if type(initial_capacity) is not int or initial_capacity <= 0:
            raise ValueError("initial_capacity must be a positive integer")
        self._capacity = initial_capacity
        self._length = 0
        self._buckets = self._make_buckets(initial_capacity)

    def put(self, key, value):
        # Store the value under the given key, replacing any existing value.
        index = self._index(key)
        bucket = self._buckets[index]
        existing = bucket.find(lambda entry: entry.key == key)
        if existing is not None:
            existing.value = value
            return

        bucket.append(Entry(key, value))
        self._length += 1
        if self._length > self._capacity * 0.75:
            self._resize(self._capacity * 2)

    def get(self, key, default=None):
        # Return the value for key if present, else default.
        bucket = self._buckets[self._index(key)]
        entry = bucket.find(lambda item: item.key == key)
        return default if entry is None else entry.value

    def remove(self, key):
        # Remove key and return its old value; raise KeyError if absent.
        bucket = self._buckets[self._index(key)]
        removed = bucket.remove_first(lambda entry: entry.key == key)
        if removed is None:
            raise KeyError(key)
        self._length -= 1
        return removed.value

    def contains(self, key):
        # Return True if the key is present in the hash table.
        bucket = self._buckets[self._index(key)]
        return bucket.find(lambda entry: entry.key == key) is not None

    def __contains__(self, key):
        return self.contains(key)

    def __len__(self):
        return self._length

    def items(self):
       # Return an iterator over (key, value) pairs in the hash table.
        for bucket in self._buckets:
            for entry in bucket:
                yield entry.key, entry.value

    def __iter__(self):
        # Iterate through keys.
        for key, _value in self.items():
            yield key

    def _hash_key(self, key):
        # Compute a deterministic hash of a supported, immutable key.
        if type(key) is int:
            encoded = "i:" + str(key)
        elif type(key) is str:
            encoded = "s:" + key
        elif (
            type(key) is tuple
            and len(key) == 2
            and type(key[0]) is int
            and type(key[1]) is int
        ):
            encoded = "p:" + str(key[0]) + "," + str(key[1])
        else:
            raise TypeError("key must be an int, str, or pair of integer IDs")

        result = 0
        for character in encoded:
            result = result * 31 + ord(character)
        return result

    def _index(self, key):
        return self._hash_key(key) % self._capacity

    @staticmethod
    def _make_buckets(count):
        return [LinkedList() for _ in range(count)]

    def _resize(self, new_capacity):
        # Rehash entries into a new bucket array, preserving item count.
        if type(new_capacity) is not int or new_capacity <= 0:
            raise ValueError("new_capacity must be a positive integer")
        if new_capacity < self._length:
            raise ValueError("new_capacity cannot be smaller than entry count")

        old_buckets = self._buckets
        self._capacity = new_capacity
        self._buckets = self._make_buckets(new_capacity)
        for bucket in old_buckets:
            for entry in bucket:
                self._buckets[self._index(entry.key)].append(entry)

    def _grow(self):
        # Grow the hash table by doubling its capacity.
        self._resize(self._capacity * 2)
