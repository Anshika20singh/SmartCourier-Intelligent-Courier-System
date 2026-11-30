"""Nearest Neighbour TSP heuristic – O(n²) over the stop distance matrix."""
import math
from numbers import Real

from .graph import distance_matrix


def nearest_neighbor_tsp(matrix, start, return_to_start=True):
    """matrix[a][b] -> distance. Returns (route, total_distance)."""
    if start not in matrix:
        raise ValueError(f"Start location {start!r} is missing from the distance matrix")
    nodes = set(matrix)
    if any(not isinstance(matrix[node], dict) for node in nodes):
        raise ValueError("Distance matrix rows must be mappings")
    for source in nodes:
        for target in nodes:
            if target not in matrix[source]:
                raise ValueError(f"Distance matrix is missing {source!r} -> {target!r}")
            distance = matrix[source][target]
            if (isinstance(distance, bool) or not isinstance(distance, Real)
                    or math.isnan(distance) or distance < 0):
                raise ValueError("Distances must be non-negative numbers")

    unvisited = set(matrix) - {start}
    route, total, cur = [start], 0.0, start
    while unvisited:
        nxt = min(unvisited, key=lambda n: (matrix[cur][n], str(n)))
        if not math.isfinite(matrix[cur][nxt]):
            raise ValueError(f"No reachable route from {cur!r} to any unvisited stop")
        total += matrix[cur][nxt]
        route.append(nxt); unvisited.remove(nxt); cur = nxt
    if return_to_start and len(route) > 1:
        if not math.isfinite(matrix[cur][start]):
            raise ValueError(f"No reachable return route from {cur!r} to {start!r}")
        total += matrix[cur][start]; route.append(start)
    return route, total


def plan_route(graph, depot, stops, return_to_start=True):
    unique_stops = list(dict.fromkeys(stops))
    missing = [node for node in [depot] + unique_stops if node not in graph.adj]
    if missing:
        raise ValueError(f"Unknown location(s): {', '.join(map(str, missing))}")
    nodes = [depot] + [s for s in unique_stops if s != depot]
    full = distance_matrix(graph, nodes)
    dmat = {a: {b: full[a][b][0] for b in nodes} for a in nodes}
    route, total = nearest_neighbor_tsp(dmat, depot, return_to_start)
    # Expand each hop into the real road path found by Dijkstra
    road = [depot]
    for a, b in zip(route, route[1:]):
        road.extend(full[a][b][1][1:])
    return {"route": route, "total_distance": total, "road_path": road}
