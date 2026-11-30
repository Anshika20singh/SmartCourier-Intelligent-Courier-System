"""Command-line demo: runs every algorithm on the sample data and writes performance charts."""
import os
from smartcourier.sample_data import load_sample_parcels, build_city_graph
from smartcourier.sorting import sort_parcels
from smartcourier.knapsack import pack_vehicle
from smartcourier.graph import shortest_paths
from smartcourier.tsp import plan_route
from smartcourier.performance import run_all, plot_results

PR = {3: "High", 2: "Medium", 1: "Low"}


def main(capacity=40):
    pm = load_sample_parcels()
    g = build_city_graph()
    print("=" * 60, "\n1. PARCELS SORTED (Merge Sort: deadline, then priority)")
    for p in sort_parcels(pm.all()):
        print(f"  {p.parcel_id}  {p.weight:>3}kg  {PR[p.priority]:<6}  due {p.deadline:>2}h  -> {p.destination}")

    print("=" * 60, f"\n2. 0/1 KNAPSACK (vehicle capacity {capacity} kg)")
    r = pack_vehicle(pm.all(), capacity)
    print("  Selected:", ", ".join(p.parcel_id for p in r["selected"]))
    print(f"  Total value {r['total_value']} | weight {r['total_weight']} kg | unused {r['unused_capacity']} kg")

    print("=" * 60, "\n3. DIJKSTRA from Depot")
    for n, (d, path) in shortest_paths(g, "Depot").items():
        print(f"  {n:<9} {d:>4} km   {' -> '.join(path)}")

    print("=" * 60, "\n4. NEAREST NEIGHBOUR TSP over loaded parcels")
    route = plan_route(g, "Depot", [p.destination for p in r["selected"]])
    print("  Stop order:", " -> ".join(route["route"]))
    print("  Road path :", " -> ".join(route["road_path"]))
    print(f"  Total distance: {route['total_distance']} km")

    print("=" * 60, "\n5. PERFORMANCE (median of 3 runs, ms)")
    res = run_all()
    for name, data in res.items():
        print(" ", name)
        for n, t in data:
            print(f"     n={n:<6} {t:9.3f} ms")
    os.makedirs("charts", exist_ok=True)
    plot_results(res, "charts/performance.png")
    print("  Chart saved to charts/performance.png")


if __name__ == "__main__":
    main()
