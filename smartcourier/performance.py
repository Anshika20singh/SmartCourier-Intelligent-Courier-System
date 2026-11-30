"""Benchmarks each algorithm on growing inputs using time.perf_counter and plots with Matplotlib."""
import time
import random
import statistics
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .sorting import sort_parcels
from .knapsack import pack_vehicle
from .graph import dijkstra
from .tsp import nearest_neighbor_tsp
from .sample_data import random_parcels, random_graph


def _validate_sizes(sizes, minimum=0):
    sizes = tuple(sizes)
    if any(type(size) is not int or size < minimum for size in sizes):
        raise ValueError(f"Benchmark sizes must be integers greater than or equal to {minimum}")
    return sizes


def _time(fn, repeats=3):
    if type(repeats) is not int or repeats <= 0:
        raise ValueError("Repeats must be a positive integer")
    measurements = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn()
        measurements.append(time.perf_counter() - t0)
    return statistics.median(measurements) * 1000  # ms


def bench_sort(sizes=(100, 500, 1000, 5000, 10000, 20000)):
    out = []
    for n in _validate_sizes(sizes):
        data = random_parcels(n, seed=n)  # generated outside the timed region
        out.append((n, _time(lambda: sort_parcels(data))))
    return out


def bench_knapsack(sizes=(10, 25, 50, 100, 200), capacity=200):
    out = []
    for n in _validate_sizes(sizes):
        data = random_parcels(n, seed=n)
        out.append((n, _time(lambda: pack_vehicle(data, capacity))))
    return out


def bench_dijkstra(sizes=(100, 500, 1000, 5000, 10000)):
    out = []
    for n in _validate_sizes(sizes, minimum=1):
        g = random_graph(n, seed=n)
        out.append((n, _time(lambda: dijkstra(g, 0))))
    return out


def bench_tsp(sizes=(10, 50, 100, 200, 400)):
    out = []
    for n in _validate_sizes(sizes, minimum=1):
        rnd = random.Random(n)
        pts = [(rnd.random() * 100, rnd.random() * 100) for _ in range(n)]
        m = {i: {j: ((pts[i][0]-pts[j][0])**2 + (pts[i][1]-pts[j][1])**2) ** .5
                 for j in range(n)} for i in range(n)}
        out.append((n, _time(lambda: nearest_neighbor_tsp(m, 0))))
    return out


def run_all():
    return {
        "Merge Sort  O(n log n)": bench_sort(),
        "0/1 Knapsack  O(n*W), W=200": bench_knapsack(),
        "Dijkstra  O((V+E) log V)": bench_dijkstra(),
        "Nearest Neighbour TSP  O(n^2)": bench_tsp(),
    }


def plot_results(results, path=None):
    fig, axes = plt.subplots(2, 2, figsize=(11, 8))
    for ax, (name, data) in zip(axes.flat, results.items()):
        if data:
            xs, ys = zip(*data)
            ax.plot(xs, ys, marker="o", color="#e8590c", linewidth=2)
        else:
            ax.text(.5, .5, "No benchmark data", ha="center", va="center", transform=ax.transAxes)
        ax.set_title(name); ax.set_xlabel("Input size (n)"); ax.set_ylabel("Time (ms)")
        ax.grid(alpha=.3)
    for ax in axes.flat[len(results):]:
        ax.axis("off")
    fig.suptitle("SmartCourier – Algorithm Performance", fontsize=14, fontweight="bold")
    fig.tight_layout()
    if path:
        fig.savefig(path, dpi=120)
    return fig
