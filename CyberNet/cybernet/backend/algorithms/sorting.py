def _identity(item):
    return item


# Bubble Sort
def bubble_sort(items, key=_identity):
    arr = list(items)
    comparisons = 0

    for end in range(len(arr) - 1, 0, -1):
        swapped = False

        for j in range(end):
            comparisons += 1

            if key(arr[j]) > key(arr[j + 1]):
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True

        if not swapped:
            break

    return arr, comparisons


# Insertion Sort
def insertion_sort(items, key=_identity):
    arr = list(items)
    comparisons = 0

    for i in range(1, len(arr)):
        item = arr[i]
        item_key = key(item)
        j = i - 1

        while j >= 0:
            comparisons += 1

            if key(arr[j]) <= item_key:
                break

            arr[j + 1] = arr[j]
            j -= 1

        arr[j + 1] = item

    return arr, comparisons


# Merge Sort
def merge_sort(items, key=_identity):
    comparisons = 0

    def sort(arr):
        nonlocal comparisons

        if len(arr) <= 1:
            return arr

        mid = len(arr) // 2

        left = sort(arr[:mid])
        right = sort(arr[mid:])

        merged = []
        i = j = 0

        while i < len(left) and j < len(right):
            comparisons += 1

            if key(left[i]) <= key(right[j]):
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1

        merged.extend(left[i:])
        merged.extend(right[j:])

        return merged

    result = sort(list(items))

    return result, comparisons


# Quick Sort
def quick_sort(items, key=_identity):
    arr = list(items)
    comparisons = 0

    stack = [(0, len(arr) - 1)]

    while stack:
        low, high = stack.pop()

        if low >= high:
            continue

        pivot = key(arr[(low + high) // 2])

        lt = i = low
        gt = high

        # Three-way partitioning
        while i <= gt:
            value = key(arr[i])
            comparisons += 1

            if value < pivot:
                arr[lt], arr[i] = arr[i], arr[lt]
                lt += 1
                i += 1

            else:
                comparisons += 1

                if value > pivot:
                    arr[i], arr[gt] = arr[gt], arr[i]
                    gt -= 1
                else:
                    i += 1

        stack.append((low, lt - 1))
        stack.append((gt + 1, high))

    return arr, comparisons


# Heap Sort
def heap_sort(items, key=_identity):
    arr = list(items)
    comparisons = 0
    n = len(arr)

    def sift_down(root, size):
        nonlocal comparisons

        while 2 * root + 1 < size:

            child = 2 * root + 1
            right = child + 1

            if right < size:
                comparisons += 1

                if key(arr[right]) > key(arr[child]):
                    child = right

            comparisons += 1

            if key(arr[root]) >= key(arr[child]):
                break

            arr[root], arr[child] = arr[child], arr[root]
            root = child

    # Build Max Heap
    for root in range(n // 2 - 1, -1, -1):
        sift_down(root, n)

    # Extract maximum elements
    for end in range(n - 1, 0, -1):
        arr[0], arr[end] = arr[end], arr[0]
        sift_down(0, end)

    return arr, comparisons


# Select sorting algorithm
def sort_items(items, algorithm, key=_identity):

    algorithms = {
        "Bubble Sort": bubble_sort,
        "Insertion Sort": insertion_sort,
        "Merge Sort": merge_sort,
        "Quick Sort": quick_sort,
        "Heap Sort": heap_sort,
    }

    if algorithm not in algorithms:
        raise ValueError(
            f"Unknown sorting algorithm: {algorithm}"
        )

    return algorithms[algorithm](items, key)
