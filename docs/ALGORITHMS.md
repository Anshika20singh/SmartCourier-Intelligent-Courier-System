# Algorithms and Complexity

SmartCourier keeps its core algorithm implementations in ordinary Python.
All route distances are road distances in the sample graph, not geographic
coordinates. The route optimizer is a heuristic and does not guarantee an
optimal TSP tour.

| Module | Algorithm | Time complexity | Auxiliary space |
|---|---|---:|---:|
| `sorting.py` | Stable Merge Sort | O(n log n) | O(n) per merge level (O(n) peak) |
| `knapsack.py` | Bottom-up 0/1 Knapsack | O(nW) | O(nW) for the displayed table |
| `graph.py` | Dijkstra with binary heap | O((V + E) log V) | O(V + E) |
| `tsp.py` | Nearest Neighbour on a distance matrix | O(k²) after distances | O(k²) matrix |
| `tsp.py` + `graph.py` | Build road distance matrix for k stops | O(k(V + E) log V) | O(V + E + k²V) including stored paths |

Here, `n` is the number of parcels, `W` is integer vehicle capacity, `V` and
`E` are graph vertices and edges, and `k` is the number of distinct delivery
locations including the depot.

## Parcel prioritization: stable Merge Sort

The key is `(deadline, -priority)`: smaller deadlines sort first; for equal
deadlines, priority 3 sorts before 2 and 1. The merge chooses from the left
half when keys compare equal, preserving the original order of parcels with
identical keys.

```text
MERGE-SORT(items):
    if length(items) <= 1: return a copy of items
    split items into left and right halves
    return MERGE(MERGE-SORT(left), MERGE-SORT(right))

MERGE(left, right):
    while both halves contain items:
        append the lesser-key item
        on equal keys, append from left
    append remaining items
```

## Vehicle packing: bottom-up 0/1 Knapsack

Parcel value uses `priority * 10 + max(0, 48 - deadline) // 4`, rewarding
higher priority and nearer deadlines. Each parcel may be selected at most
once. `dp[i][c]` is the best value achievable using the first `i` parcels at
capacity `c`. The dashboard shows this full table and the backtracked parcel
selection.

```text
KNAPSACK(weights, values, W):
    initialize dp[0..n][0..W] to zero
    for i from 1 to n:
        for capacity c from 0 to W:
            dp[i][c] = dp[i-1][c]
            if weights[i-1] <= c:
                dp[i][c] = max(dp[i][c],
                               dp[i-1][c-weights[i-1]] + values[i-1])
    walk rows n down to 1 to recover selected parcel indices
    return dp[n][W], selected indices, dp
```

Time and space are both O(nW). Capacity must be a non-negative integer,
weights positive integers, and values non-negative integers. Empty inputs and
items heavier than capacity are supported.

## Shortest roads: Dijkstra

The undirected graph uses an adjacency list. Dijkstra repeatedly removes the
closest unsettled node from a `heapq` min-heap and relaxes its outgoing roads.
A predecessor map reconstructs shortest paths. Negative and non-finite road
weights are rejected; an unreachable node has infinite distance and an empty
path. For a binary heap the bound is O((V + E) log V) time and O(V + E) space.

```text
DIJKSTRA(graph, source):
    dist[source] = 0; all other distances = infinity
    push (0, source) into min-heap
    while heap is not empty:
        remove node u with smallest tentative distance
        for each road (u, v, weight):
            if dist[u] + weight < dist[v]:
                update dist[v] and predecessor[v]
                push updated distance for v
    return distances and predecessors
```

## Approximate delivery tour: Nearest Neighbour

The planner runs Dijkstra from each selected location to build shortest-road
distances. Starting at the depot, it repeatedly visits the closest unvisited
stop, then optionally returns to the depot. Duplicate stops are collapsed.
The chosen stop-to-stop segments are expanded into their actual shortest road
paths for display.

The tour selection is O(k²) for `k` locations, in addition to the `k`
Dijkstra runs. Its route can be suboptimal: the TSP is NP-hard, and Nearest
Neighbour is an approximation heuristic, not an optimal solver. Unknown or
unreachable destinations are reported as errors instead of being silently
omitted.

```text
NEAREST-NEIGHBOUR(distance, depot, return_to_depot):
    route = [depot]; unvisited = all other locations
    while unvisited is not empty:
        choose the nearest unvisited location
        append it to route and remove it from unvisited
    if return_to_depot and route has a stop:
        append depot
    return route and its total distance
```

## Performance analysis

`performance.py` benchmarks Merge Sort, Knapsack, Dijkstra, and Nearest
Neighbour TSP using `time.perf_counter()` and the median of repeated runs.
Datasets are generated before timing, with deterministic seeds for the
randomized inputs. The knapsack benchmark holds capacity fixed at `W=200`.
The TSP benchmark uses a complete matrix of Euclidean distances between
synthetic random points in a 100-by-100 coordinate plane; it does not represent
the sample road network. Plotting displays actual measurements and does not
embed precomputed benchmark values.

Observed timings depend on Python version, hardware, and system load. The
expected growth follows the complexity table: sorting grows near n log n,
knapsack is linear in n for its fixed W, Dijkstra depends on graph size and
density, and the distance-matrix tour selection grows quadratically with k.
