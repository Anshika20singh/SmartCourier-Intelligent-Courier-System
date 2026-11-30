"""0/1 Knapsack via a bottom-up DP table – O(n·W) time and space."""


def parcel_value(p):
    # Value = priority weight plus urgency bonus (shorter deadline -> more valuable).
    return p.priority * 10 + max(0, 48 - p.deadline) // 4


def knapsack(weights, values, capacity):
    """Returns (best_value, chosen_indices, dp_table)."""
    if type(capacity) is not int or capacity < 0:
        raise ValueError("Capacity must be a non-negative integer")
    try:
        weights = list(weights)
        values = list(values)
    except TypeError as exc:
        raise ValueError("Weights and values must be iterable") from exc
    if len(weights) != len(values):
        raise ValueError("Weights and values must have the same length")
    if any(type(weight) is not int or weight <= 0 for weight in weights):
        raise ValueError("Weights must be positive integers")
    if any(type(value) is not int or value < 0 for value in values):
        raise ValueError("Values must be non-negative integers")

    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        w, v = weights[i - 1], values[i - 1]
        for c in range(capacity + 1):
            dp[i][c] = dp[i - 1][c]
            if w <= c and dp[i - 1][c - w] + v > dp[i][c]:
                dp[i][c] = dp[i - 1][c - w] + v
    # Backtrack to recover the chosen items
    chosen, c = [], capacity
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            chosen.append(i - 1)
            c -= weights[i - 1]
    chosen.reverse()
    return dp[n][capacity], chosen, dp


def pack_vehicle(parcels, capacity):
    if type(capacity) is not int or capacity < 0:
        raise ValueError("Capacity must be a non-negative integer")
    try:
        parcels = list(parcels)
    except TypeError as exc:
        raise ValueError("Parcels must be iterable") from exc
    weights = [p.weight for p in parcels]
    values = [parcel_value(p) for p in parcels]
    best, idx, dp = knapsack(weights, values, capacity)
    selected = [parcels[i] for i in idx]
    total = sum(p.weight for p in selected)
    return {
        "selected": selected,
        "total_value": best,
        "total_weight": total,
        "unused_capacity": capacity - total,
        "dp_table": dp,
    }
