import random
from .models import Parcel, ParcelManager
from .graph import Graph

CITY_EDGES = [
    ("Depot", "Andheri", 12), ("Depot", "Bandra", 8), ("Depot", "Dadar", 15),
    ("Andheri", "Borivali", 14), ("Andheri", "Powai", 9), ("Bandra", "Dadar", 6),
    ("Bandra", "Powai", 13), ("Dadar", "Colaba", 11), ("Dadar", "Chembur", 10),
    ("Powai", "Chembur", 8), ("Powai", "Thane", 12), ("Borivali", "Thane", 18),
    ("Chembur", "Vashi", 9), ("Thane", "Vashi", 16), ("Colaba", "Chembur", 17),
]

# x, y positions for drawing the map
POSITIONS = {
    "Depot": (2, 4), "Andheri": (1, 6), "Bandra": (1.5, 3), "Dadar": (3, 2),
    "Borivali": (0.5, 9), "Powai": (4, 6), "Colaba": (2.5, 0), "Chembur": (5, 3),
    "Thane": (5, 8.5), "Vashi": (7, 4),
}

SAMPLE_PARCELS = [
    ("P001", 5, 3, 4, "Andheri"), ("P002", 12, 2, 10, "Thane"),
    ("P003", 3, 1, 24, "Colaba"), ("P004", 8, 3, 6, "Powai"),
    ("P005", 15, 1, 36, "Vashi"), ("P006", 7, 2, 8, "Chembur"),
    ("P007", 4, 3, 2, "Bandra"), ("P008", 10, 2, 12, "Borivali"),
    ("P009", 6, 1, 18, "Dadar"), ("P010", 9, 3, 5, "Thane"),
]


def build_city_graph():
    g = Graph()
    for u, v, w in CITY_EDGES:
        g.add_edge(u, v, w)
    return g


def load_sample_parcels():
    pm = ParcelManager()
    for row in SAMPLE_PARCELS:
        pm.add(Parcel(*row))
    return pm


def random_parcels(n, seed=0, destinations=None):
    rnd = random.Random(seed)
    dests = destinations or list(POSITIONS)[1:]
    return [Parcel(f"R{i:05d}", rnd.randint(1, 30), rnd.randint(1, 3),
                   rnd.randint(1, 72), rnd.choice(dests)) for i in range(n)]


def random_graph(n, extra_edges=2, seed=0):
    """Connected random graph: a spanning chain plus extra random edges."""
    rnd = random.Random(seed)
    g = Graph()
    for i in range(1, n):
        g.add_edge(i - 1, i, rnd.randint(1, 50))
    for _ in range(n * extra_edges):
        a, b = rnd.randrange(n), rnd.randrange(n)
        if a != b:
            g.add_edge(a, b, rnd.randint(1, 50))
    return g
