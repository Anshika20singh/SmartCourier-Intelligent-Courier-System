"""Weighted undirected graph (adjacency list) + Dijkstra – O((V+E) log V) with a binary heap."""
import heapq
import itertools
import math
from numbers import Real


class Graph:
    def __init__(self):
        self.adj = {}

    def add_node(self, node):
        try:
            hash(node)
        except TypeError as exc:
            raise TypeError("Graph nodes must be hashable") from exc
        self.adj.setdefault(node, [])

    def add_edge(self, u, v, w):
        if isinstance(w, bool) or not isinstance(w, Real) or not math.isfinite(w) or w < 0:
            raise ValueError("Edge weight must be a finite non-negative number")
        self.add_node(u); self.add_node(v)
        self.adj[u].append((v, w))
        self.adj[v].append((u, w))

    def nodes(self):
        return list(self.adj)

    def edges(self):
        seen, out = set(), []
        for u, nbrs in self.adj.items():
            for v, w in nbrs:
                if (v, u) not in seen:
                    seen.add((u, v)); out.append((u, v, w))
        return out


def dijkstra(graph, source):
    """Returns (dist, prev) dictionaries."""
    if source not in graph.adj:
        raise KeyError(f"Unknown source node: {source}")
    dist = {n: float("inf") for n in graph.adj}
    prev = {n: None for n in graph.adj}
    dist[source] = 0
    counter = itertools.count()
    heap = [(0, next(counter), source)]
    visited = set()
    while heap:
        d, _, u = heapq.heappop(heap)
        if u in visited:
            continue
        visited.add(u)
        for v, w in graph.adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd; prev[v] = u
                heapq.heappush(heap, (nd, next(counter), v))
    return dist, prev


def reconstruct_path(prev, target, source=None):
    """Rebuild a path; when source is provided, return [] for unreachable targets."""
    if target not in prev:
        raise KeyError(f"Unknown target node: {target}")
    if source is not None and source not in prev:
        raise KeyError(f"Unknown source node: {source}")
    if source is not None and target != source and prev[target] is None:
        return []

    path = []
    seen = set()
    while target is not None and target not in seen:
        seen.add(target)
        path.append(target); target = prev[target]
        if source is not None and path[-1] == source:
            break
    if source is not None and path[-1] != source:
        return []
    return path[::-1]


def shortest_paths(graph, source):
    dist, prev = dijkstra(graph, source)
    return {n: (dist[n], reconstruct_path(prev, n, source) if dist[n] < float("inf") else [])
            for n in graph.adj}


def distance_matrix(graph, nodes):
    """All-pairs shortest distances between selected nodes (repeated Dijkstra)."""
    m = {}
    for a in nodes:
        dist, prev = dijkstra(graph, a)
        m[a] = {b: (dist[b], reconstruct_path(prev, b, a) if dist[b] < float("inf") else [])
                for b in nodes}
    return m
