"""SmartCourier dashboard (Streamlit). Run:  streamlit run app.py
All computation is delegated to the Python modules in smartcourier/."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from smartcourier.models import Parcel, PRIORITY_LEVELS
from smartcourier.sample_data import load_sample_parcels, build_city_graph, POSITIONS
from smartcourier.sorting import sort_parcels
from smartcourier.knapsack import pack_vehicle, parcel_value
from smartcourier.graph import shortest_paths
from smartcourier.tsp import plan_route
from smartcourier import performance

st.set_page_config(page_title="SmartCourier", page_icon="📦", layout="wide")
st.markdown("""
<style>
.stApp {background: radial-gradient(circle at top left,#1b2434,#0d1118 60%); color:#e9edf3}
h1,h2,h3 {font-family: 'Georgia', serif; letter-spacing:-.5px}
div[data-testid="stMetric"] {background:#161d29;border:1px solid #2a3446;border-radius:14px;padding:14px 18px}
div[data-testid="stMetricValue"] {color:#ff8a3d}
.badge {display:inline-block;padding:2px 10px;border-radius:99px;background:#ff8a3d22;color:#ff8a3d;font-size:12px}
</style>""", unsafe_allow_html=True)

PR_NAME = {v: k for k, v in PRIORITY_LEVELS.items()}
if "pm" not in st.session_state:
    st.session_state.pm = load_sample_parcels()
pm = st.session_state.pm
graph = build_city_graph()


def df(parcels):
    return pd.DataFrame([{"ID": p.parcel_id, "Weight (kg)": p.weight, "Priority": PR_NAME[p.priority],
                          "Deadline (h)": p.deadline, "Destination": p.destination,
                          "Value": parcel_value(p)} for p in parcels])


def draw_map(highlight=None, title=""):
    fig, ax = plt.subplots(figsize=(7, 6), facecolor="#0d1118")
    ax.set_facecolor("#0d1118")
    for u, v, w in graph.edges():
        (x1, y1), (x2, y2) = POSITIONS[u], POSITIONS[v]
        ax.plot([x1, x2], [y1, y2], color="#3a4558", lw=1.5, zorder=1)
        ax.text((x1+x2)/2, (y1+y2)/2, str(w), color="#8793a8", fontsize=8)
    if highlight and len(highlight) > 1:
        xs, ys = zip(*[POSITIONS[n] for n in highlight])
        ax.plot(xs, ys, color="#ff8a3d", lw=3.5, zorder=2, alpha=.9)
    for n, (x, y) in POSITIONS.items():
        ax.scatter(x, y, s=260 if n == "Depot" else 140, color="#ff8a3d" if n == "Depot" else "#4dabf7", zorder=3)
        ax.text(x, y + .35, n, color="#e9edf3", ha="center", fontsize=9)
    ax.set_title(title, color="#e9edf3"); ax.axis("off")
    return fig


st.markdown("<span class='badge'>DSA CAPSTONE</span>", unsafe_allow_html=True)
st.title("📦 SmartCourier — Intelligent Courier Planning")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Parcels", len(pm)); c2.metric("Total weight", f"{sum(p.weight for p in pm.all())} kg")
c3.metric("High priority", sum(p.priority == 3 for p in pm.all())); c4.metric("Locations", len(graph.nodes()))

tabs = st.tabs(["Overview", "Parcels", "Sorting", "Packing", "Routes", "Performance", "Algorithms"])

with tabs[0]:
    st.subheader("Intelligent planning, from parcel intake to delivery")
    st.write(
        "SmartCourier combines deadline-aware Merge Sort, capacity-constrained 0/1 "
        "Knapsack, Dijkstra shortest paths, and a Nearest Neighbour delivery-tour "
        "approximation. Inspect each algorithm's output and compare measured "
        "performance on reproducible synthetic inputs."
    )
    st.info("Route tours are heuristic approximations; they are not guaranteed to be globally optimal.")

with tabs[1]:
    left, right = st.columns([1, 2])
    with left:
        st.subheader("Add parcel")
        with st.form("add", clear_on_submit=True):
            pid = st.text_input("Parcel ID")
            w = st.number_input("Weight (kg)", 1, 500, 5)
            pr = st.selectbox("Priority", list(PRIORITY_LEVELS))
            dl = st.number_input("Deadline (hours)", 0, 720, 12)
            dest = st.selectbox("Destination", [n for n in POSITIONS if n != "Depot"])
            if st.form_submit_button("Add parcel", type="primary"):
                try:
                    pm.add(Parcel(pid.strip(), int(w), PRIORITY_LEVELS[pr], int(dl), dest))
                    st.success(f"Added {pid.strip()}")
                    st.rerun()
                except ValueError as e:
                    st.error(str(e))
        rm = st.selectbox("Remove parcel", [""] + [p.parcel_id for p in pm.all()])
        if st.button("Remove") and rm:
            pm.remove(rm); st.rerun()
        if st.button("Reset sample data"):
            st.session_state.pm = load_sample_parcels(); st.rerun()
    with right:
        st.subheader("Current parcels")
        st.dataframe(df(pm.all()), width="stretch", hide_index=True)

with tabs[2]:
    st.subheader("Deadline and priority ordering")
    st.caption("Stable Merge Sort: earliest deadline first; ties go to higher priority.")
    sorted_parcels = sort_parcels(pm.all())
    if sorted_parcels:
        st.dataframe(df(sorted_parcels), width="stretch", hide_index=True)
    else:
        st.info("Add parcels to see the sorted delivery queue.")
    st.caption("Complexity: O(n log n) time and O(n) auxiliary space.")

with tabs[3]:
    cap = st.slider("Vehicle capacity (kg)", 0, 300, 40)
    r = pack_vehicle(pm.all(), cap)
    a, b, c = st.columns(3)
    a.metric("Total weight", f"{r['total_weight']} kg"); b.metric("Unused capacity", f"{r['unused_capacity']} kg")
    c.metric("Total value", r["total_value"])
    st.subheader("Selected parcels"); st.dataframe(df(r["selected"]), width="stretch", hide_index=True)
    st.progress(min(1.0, r["total_weight"] / cap) if cap else 0.0, text="Load utilisation")
    with st.expander("DP table (rows = items considered, columns = capacity)"):
        st.dataframe(pd.DataFrame(r["dp_table"]), width="stretch")
    st.session_state.loaded = r["selected"]

with tabs[4]:
    l, rgt = st.columns(2)
    with l:
        st.subheader("Dijkstra shortest paths")
        src = st.selectbox("Source", graph.nodes())
        target = st.selectbox("Highlight destination", graph.nodes(), index=len(graph.nodes()) - 1)
        try:
            sp = shortest_paths(graph, src)
            st.dataframe(pd.DataFrame([
                {"To": n, "Distance (km)": d, "Path": " → ".join(p) if p else "Unreachable"}
                for n, (d, p) in sp.items()
            ]), width="stretch", hide_index=True)
            distance, path = sp[target]
            if path:
                st.pyplot(draw_map(path, f"{src} → {target}: {distance} km"))
            else:
                st.warning(f"{target} is unreachable from {src}.")
        except (KeyError, ValueError) as e:
            st.error(f"Could not calculate shortest paths: {e}")
    with rgt:
        st.subheader("Nearest Neighbour delivery tour")
        loaded = st.session_state.get("loaded", pm.all())
        default = sorted({p.destination for p in loaded})
        stops = st.multiselect("Stops (defaults to destinations of packed parcels)", [n for n in graph.nodes() if n != "Depot"], default)
        ret = st.checkbox("Return to depot", True)
        if stops:
            try:
                route = plan_route(graph, "Depot", stops, ret)
                st.metric("Total distance", f"{route['total_distance']} km")
                st.write("**Stop order:** " + " → ".join(route["route"]))
                st.caption("Road path: " + " → ".join(route["road_path"]))
                st.pyplot(draw_map(route["road_path"], "Approximate delivery tour"))
                st.caption("Nearest Neighbour is a fast approximation, not an optimality guarantee.")
            except (KeyError, ValueError) as e:
                st.error(f"Could not plan this route: {e}")
        else:
            st.info("Pack parcels or select delivery stops to build a route.")

with tabs[5]:
    st.write("Each result is the median of three `time.perf_counter()` measurements; datasets are generated before timing.")
    st.caption("Knapsack uses fixed capacity W=200. TSP uses a complete Euclidean matrix over random 2D points.")
    if st.button("Run benchmarks", type="primary"):
        with st.spinner("Benchmarking…"):
            try:
                st.session_state.bench = performance.run_all()
                st.success("Benchmarks completed.")
            except (ValueError, RuntimeError) as e:
                st.error(f"Benchmark run failed: {e}")
    if "bench" in st.session_state:
        res = st.session_state.bench
        st.pyplot(performance.plot_results(res))
        for name, data in res.items():
            st.write(f"**{name}**")
            st.dataframe(pd.DataFrame(data, columns=["Input size (n)", "Median time (ms)"]),
                         width="stretch", hide_index=True)
        if not any(res.values()):
            st.info("No measurements are available in this benchmark result.")

with tabs[6]:
    algorithms_doc = Path(__file__).resolve().parent / "docs" / "ALGORITHMS.md"
    st.markdown(algorithms_doc.read_text(encoding="utf-8"))

