import itertools
import math
import random
import unittest

from smartcourier.models import Parcel, ParcelManager
from smartcourier.sorting import merge_sort, sort_parcels
from smartcourier.knapsack import knapsack, pack_vehicle
from smartcourier.graph import Graph, dijkstra, reconstruct_path, shortest_paths
from smartcourier.tsp import nearest_neighbor_tsp, plan_route
from smartcourier.sample_data import build_city_graph, load_sample_parcels
from smartcourier.performance import _time, bench_dijkstra, bench_sort, bench_tsp, plot_results


class TestSort(unittest.TestCase):
    def test_matches_builtin(self):
        data = [random.randint(-100, 100) for _ in range(500)]
        self.assertEqual(merge_sort(data), sorted(data))

    def test_deadline_then_priority(self):
        ps = [Parcel("a", 1, 1, 5, "X"), Parcel("b", 1, 3, 5, "X"), Parcel("c", 1, 2, 1, "X")]
        self.assertEqual([p.parcel_id for p in sort_parcels(ps)], ["c", "b", "a"])

    def test_is_stable_for_equal_keys_and_does_not_mutate_input(self):
        first = Parcel("first", 1, 2, 5, "X")
        second = Parcel("second", 1, 2, 5, "X")
        data = [second, first]
        self.assertEqual(sort_parcels(data), [second, first])
        self.assertEqual(data, [second, first])

    def test_empty_and_singleton(self):
        self.assertEqual(merge_sort([]), [])
        item = Parcel("only", 1, 1, 0, "X")
        self.assertEqual(sort_parcels([item]), [item])


class TestKnapsack(unittest.TestCase):
    def test_classic(self):
        best, idx, _ = knapsack([1, 3, 4, 5], [1, 4, 5, 7], 7)
        self.assertEqual(best, 9); self.assertEqual(idx, [1, 2])

    def test_brute_force(self):
        rnd = random.Random(1)
        for _ in range(30):
            w = [rnd.randint(1, 10) for _ in range(8)]; v = [rnd.randint(1, 20) for _ in range(8)]
            cap = rnd.randint(0, 30)
            brute = max(sum(v[i] for i in s) for r in range(9) for s in itertools.combinations(range(8), r)
                        if sum(w[i] for i in s) <= cap)
            self.assertEqual(knapsack(w, v, cap)[0], brute)

    def test_capacity_respected(self):
        r = pack_vehicle(load_sample_parcels().all(), 40)
        self.assertLessEqual(r["total_weight"], 40)
        self.assertEqual(r["unused_capacity"], 40 - r["total_weight"])

    def test_empty_oversized_and_zero_capacity(self):
        self.assertEqual(knapsack([], [], 0), (0, [], [[0]]))
        self.assertEqual(knapsack([3], [9], 0)[:2], (0, []))
        self.assertEqual(knapsack([3], [9], 2)[:2], (0, []))
        self.assertEqual(pack_vehicle([], 0)["unused_capacity"], 0)

    def test_rejects_invalid_inputs(self):
        cases = [([1], [], 1), ([0], [1], 1), ([1], [-1], 1),
                 ([1], [1], -1), ([1.5], [1], 2)]
        for weights, values, capacity in cases:
            with self.subTest(weights=weights, values=values, capacity=capacity):
                with self.assertRaises(ValueError):
                    knapsack(weights, values, capacity)


class TestDijkstra(unittest.TestCase):
    def test_small(self):
        g = Graph(); g.add_edge("A", "B", 4); g.add_edge("A", "C", 1); g.add_edge("C", "B", 2)
        sp = shortest_paths(g, "A")
        self.assertEqual(sp["B"], (3, ["A", "C", "B"]))

    def test_city(self):
        d, _ = dijkstra(build_city_graph(), "Depot")
        self.assertEqual(d["Chembur"], 24)  # Depot-Bandra-Dadar-Chembur = 8+6+10

    def test_unreachable_and_reconstruct_path(self):
        g = Graph()
        g.add_edge("A", "B", 2)
        g.add_node("isolated")
        dist, prev = dijkstra(g, "A")
        self.assertEqual(reconstruct_path(prev, "B", "A"), ["A", "B"])
        self.assertEqual(reconstruct_path(prev, "isolated", "A"), [])
        self.assertTrue(math.isinf(dist["isolated"]))
        self.assertEqual(shortest_paths(g, "A")["isolated"], (float("inf"), []))

    def test_invalid_source_and_edge_weights(self):
        g = Graph()
        with self.assertRaises(KeyError):
            dijkstra(g, "missing")
        for weight in (-1, float("nan"), float("inf")):
            with self.subTest(weight=weight), self.assertRaises(ValueError):
                g.add_edge("A", "B", weight)

    def test_mixed_node_types_with_equal_distances(self):
        g = Graph()
        g.add_edge("start", 1, 1)
        g.add_edge("start", "end", 1)
        self.assertEqual(dijkstra(g, "start")[0][1], 1)


class TestTSP(unittest.TestCase):
    def test_visits_all_once(self):
        m = {a: {b: abs(a - b) for b in range(6)} for a in range(6)}
        route, total = nearest_neighbor_tsp(m, 0)
        self.assertEqual(route, [0, 1, 2, 3, 4, 5, 0]); self.assertEqual(total, 10)

    def test_plan_route(self):
        r = plan_route(build_city_graph(), "Depot", ["Vashi", "Andheri", "Colaba"])
        self.assertEqual(set(r["route"]), {"Depot", "Vashi", "Andheri", "Colaba"})
        self.assertEqual(r["route"][0], "Depot"); self.assertEqual(r["route"][-1], "Depot")

    def test_duplicate_stops_and_no_return(self):
        r = plan_route(build_city_graph(), "Depot", ["Bandra", "Bandra"], False)
        self.assertEqual(r["route"], ["Depot", "Bandra"])
        self.assertEqual(r["road_path"], ["Depot", "Bandra"])
        self.assertEqual(r["total_distance"], 8)

    def test_missing_and_unreachable_stops(self):
        graph = Graph()
        graph.add_edge("Depot", "A", 2)
        graph.add_node("isolated")
        with self.assertRaisesRegex(ValueError, "Unknown location"):
            plan_route(graph, "Depot", ["missing"])
        with self.assertRaisesRegex(ValueError, "reachable"):
            plan_route(graph, "Depot", ["isolated"])
        with self.assertRaises(ValueError):
            nearest_neighbor_tsp({}, "Depot")


class TestParcelManager(unittest.TestCase):
    def test_rejects_duplicate_and_invalid_parcels(self):
        manager = ParcelManager()
        parcel = Parcel("P1", 1, 1, 0, "Depot")
        manager.add(parcel)
        with self.assertRaisesRegex(ValueError, "already exists"):
            manager.add(parcel)
        invalid = [
            Parcel("", 1, 1, 1, "Depot"),
            Parcel("P2", 0, 1, 1, "Depot"),
            Parcel("P3", 1, 4, 1, "Depot"),
            Parcel("P4", 1, 1, -1, "Depot"),
            Parcel("P5", 1, 1, 1, " "),
            Parcel(" P6", 1, 1, 1, "Depot"),
        ]
        for item in invalid:
            with self.subTest(parcel=item), self.assertRaises(ValueError):
                manager.add(item)
        self.assertEqual(len(manager), 1)

    def test_delete_is_idempotent(self):
        manager = ParcelManager()
        manager.remove("not-there")
        self.assertEqual(manager.all(), [])


class TestPerformanceHelpers(unittest.TestCase):
    def test_rejects_nonpositive_repeat_count(self):
        with self.assertRaises(ValueError):
            _time(lambda: None, repeats=0)

    def test_empty_benchmark_chart(self):
        figure = plot_results({"empty": []})
        self.assertEqual(len(figure.axes), 4)
        import matplotlib.pyplot as plt
        plt.close(figure)
        self.assertEqual(bench_sort(()), [])
        self.assertEqual(bench_dijkstra(()), [])
        self.assertEqual(bench_tsp(()), [])
        with self.assertRaises(ValueError):
            bench_tsp((0,))


if __name__ == "__main__":
    unittest.main()
