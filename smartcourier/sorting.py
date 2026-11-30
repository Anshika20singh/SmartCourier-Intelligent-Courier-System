"""Merge Sort – O(n log n) time, O(n) extra space, stable."""


def parcel_key(p):
    # Earliest deadline first; ties broken by higher priority first.
    return (p.deadline, -p.priority)


def merge_sort(items, key=lambda x: x):
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    return _merge(left, right, key)


def _merge(left, right, key):
    result, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):   # <= keeps the sort stable
            result.append(left[i]); i += 1
        else:
            result.append(right[j]); j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def sort_parcels(parcels):
    return merge_sort(parcels, key=parcel_key)
