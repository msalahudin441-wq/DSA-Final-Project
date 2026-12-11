from linkedlist import LinkedList


class Entry:  
    # remove_first can search a bucket by key.
    def __init__(self, key, value):
        self.key = key
        self.value = value

    def __eq__(self, other):
        if not isinstance(other, Entry):
            return NotImplemented
        return self.key == other.key


class HashTable:
    def __init__(self, capacity=8):
        self._capacity = capacity
        self._length = 0
        self._buckets = self._make_buckets(capacity)

    def put(self, key, value):
        #Add key or update its value if it already exists.
        bucket = self._buckets[self._index(key)]
        existing_entry = bucket.find(Entry(key, None))
        if existing_entry is not None:
            existing_entry.value = value          # key exists update
            return
        bucket.append(Entry(key, value))
        self._length += 1
        if self._length > self._capacity * 0.75:  # bucket full make new buckets
            self._grow()

    def get(self, key):
        #return value for key
        bucket = self._buckets[self._index(key)]
        entry = bucket.find(Entry(key, None))
        if entry is None:
            return None
        return entry.value

    def remove(self, key):
        #Remove key. Returns True if removed, False if it was not found. 
        bucket = self._buckets[self._index(key)]
        was_removed = bucket.remove_first(Entry(key, None))
        if was_removed:
            self._length -= 1
        return was_removed

    def __contains__(self, key):
        #Return True if key is in the table, False otherwise
        bucket = self._buckets[self._index(key)]
        return bucket.find(Entry(key, None)) is not None

    def __len__(self):
   
        return self._length

    def items(self):
#Go through every key-value pair
        for bucket in self._buckets:
            for entry in bucket:
                yield entry.key, entry.value

    def __iter__(self):
    #Go through every key
        for key, _value in self.items():
            yield key


    def _index(self, key):
      #Return the bucket number for a key
        hash_number = 0
        for character in str(key):
            hash_number = (hash_number * 31 + ord(character)) % self._capacity
        return hash_number

    @staticmethod
    def _make_buckets(how_many):
       #Make a list of empty linked lists to hold the entries. O(n).
        buckets = [None] * how_many
        for position in range(how_many):
            buckets[position] = LinkedList()
        return buckets

    def _grow(self):
      # Double the number of buckets and rehash all the entries. O(n).
        old_buckets = self._buckets
        self._capacity = self._capacity * 2
        self._buckets = self._make_buckets(self._capacity)
        for bucket in old_buckets:
            for entry in bucket:
                self._buckets[self._index(entry.key)].append(entry)


























