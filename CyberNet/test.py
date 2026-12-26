from cybernet.backend.Structures.queue import Queue

# Test 1: Empty Queue
q = Queue()

assert q.is_empty() == True
assert len(q) == 0

print("Test 1 Passed - Empty Queue")


# Test 2: Enqueue
q.enqueue(10)
q.enqueue(20)
q.enqueue(30)

assert len(q) == 3
assert q.peek() == 10
assert q.is_empty() == False
print("Test 2 Passed - Enqueue")


# Test 3: FIFO Behaviour
assert q.dequeue() == 10
assert q.dequeue() == 20
assert q.dequeue() == 30

assert len(q) == 0
assert q.is_empty() == True

print("Test 3 Passed - FIFO Behaviour")


# Test 4: Peek
q.enqueue(50)
q.enqueue(100)

assert q.peek() == 50
assert q.peek() == 50
assert q.peek() == 50
assert len(q) == 2

print("Test 4 Passed - Peek")


# Test 5: Empty Queue Exceptions
q = Queue()

try:
    q.dequeue()
    assert False, "Dequeue should raise IndexError"
except IndexError:
    pass

try:
    q.peek()
    assert False, "Peek should raise IndexError"
except IndexError:
    pass

print("Test 5 Passed - Empty Queue Exceptions")


# Test 6: Mixed Operations
q.enqueue(10)
q.enqueue(20)

assert q.dequeue() == 10

q.enqueue(30)
q.enqueue(40)

assert q.peek() == 20
assert len(q) == 3

assert q.dequeue() == 20
assert q.dequeue() == 30
assert q.dequeue() == 40

assert q.is_empty() == True

q.enqueue(50)

assert q.peek() == 50
assert q.dequeue() == 50
assert len(q) == 0

print("Test 6 Passed - Mixed Operations")


# Test 7: Different Data Types
q.enqueue(10)
q.enqueue("Router")
q.enqueue((1, 5))
q.enqueue(None)

assert q.dequeue() == 10
assert q.dequeue() == "Router"
assert q.dequeue() == (1, 5)
assert q.dequeue() is None

assert q.is_empty() == True

print("Test 7 Passed - Different Data Types")


# Test 8: Large Number of Elements
for i in range(10000):
    q.enqueue(i)

assert len(q) == 10000

for i in range(10000):
    assert q.dequeue() == i

assert q.is_empty() == True
assert len(q) == 0

print("Test 8 Passed - Large Number of Elements")


print("\nALL QUEUE TESTS PASSED SUCCESSFULLY!")