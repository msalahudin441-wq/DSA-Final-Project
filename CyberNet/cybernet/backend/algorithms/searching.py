# Linear Search
def linear_search(values, target):

    comparisons = 0

    for value in values:

        comparisons += 1

        if value == target:
            return True, comparisons

    return False, comparisons


# Binary Search
def binary_search(values, target):

    left = 0
    right = len(values) - 1
    comparisons = 0

    while left <= right:

        mid = (left + right) // 2

        comparisons += 1

        if values[mid] == target:
            return True, comparisons

        elif values[mid] < target:
            left = mid + 1

        else:
            right = mid - 1

    return False, comparisons
