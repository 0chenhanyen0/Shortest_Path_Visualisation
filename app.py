import matplotlib.pyplot as plt
import osmnx as ox
import streamlit as st
from shortest_path_project import load_road_graph, run_dijkstra, resolve_address_to_node

st.set_page_config(page_title="Dijkstra Shortest Path", layout="wide")
st.title(" Dijkstra Shortest Path Implementation & Interactive Test")


PLACE_CHOICES = {
    "Custom Place...": "",
    "Xinyi District, Taipei, Taiwan": "Xinyi District, Taipei, Taiwan",
    "Sentrum, Oslo, Norway": "Sentrum, Oslo, Norway",
    "Greenwich Village, New York, USA": "Greenwich Village, New York, USA",
    "Central, Hong Kong": "Central, Hong Kong",
}

with st.sidebar:
    st.header("1. Region & Graph Settings")
    preset_choice = st.selectbox(
        "Quick Location Presets", list(PLACE_CHOICES.keys()), index=1
    )
    custom_place = st.text_input(
        "Place Name (Any City/District)",
        value=(
            PLACE_CHOICES[preset_choice]
            if PLACE_CHOICES != "Custom Place..."
            else "Central, Hong Kong"
        ),
    )
    place_name = (
        PLACE_CHOICES[preset_choice]
        if preset_choice != "Custom Place..."
        else custom_place
    )

    network_type = st.selectbox("Network Type", ["drive", "walk", "bike"], index=0)
    weight_attr = st.selectbox("Edge Weight Metric", ["length", "travel_time"], index=0)


@st.cache_resource(show_spinner="Loading from OpenStreetMap...")
def cached_graph(place_name: str, network_type: str):
    return load_road_graph(place_name, network_type=network_type)


if not place_name.strip():
    st.info("Enter a valid place name in the sidebar to load a road network.")
    st.stop()

try:
    G = cached_graph(place_name.strip(), network_type)
except Exception as exc:
    st.error(f"Failed to load road graph for '{place_name}': {exc}")
    st.caption(
        "Tip: Try a more specific district or neighborhood name instead of an entire country."
    )
    st.stop()

nodes = list(G.nodes)
if len(nodes) < 2:
    st.warning(
        "This area has too few road nodes. Try another location or network type."
    )
    st.stop()

st.caption(
    f"Loaded **{place_name}** ({network_type}): {G.number_of_nodes()} nodes, {G.number_of_edges()} directed edges."
)

st.subheader("2. Select & Verify Source and Target")
selection_mode = st.radio(
    "Node Selection Method",
    ["Address / Landmark Search", "Node Index"],
    horizontal=True,
)

source_node = None
target_node = None

if selection_mode == "Address / Landmark Search":
    col_q1, col_q2 = st.columns(2)
    src_query = col_q1.text_input(
        "Source Address or Landmark",
        value=f"Daan Forest Park, {place_name}",
    )
    dst_query = col_q2.text_input(
        "Target Address or Landmark",
        value=(
            f"Taipei Main Station, {place_name}"
            if "Taipei" in place_name
            else f"Central Station, {place_name}"
        ),
    )

    try:
        source_node, src_lat, src_lon = resolve_address_to_node(G, src_query)
        target_node, dst_lat, dst_lon = resolve_address_to_node(G, dst_query)
        st.success(
            f"Resolved Source -> Node `{source_node}` ({src_lat:.5f}, {src_lon:.5f}) | "
            f"Resolved Target -> Node `{target_node}` ({dst_lat:.5f}, {dst_lon:.5f})"
        )
    except Exception as exc:
        st.warning(
            f"Could not resolve one of the addresses: {exc}. Switch to Node Index or refine the query."
        )
        st.stop()
else:
    col_s, col_t = st.columns(2)
    src_idx = col_s.selectbox("Start State Index", range(len(nodes)), index=0)
    dst_idx = col_t.selectbox(
        "End State Index", range(len(nodes)), index=len(nodes) - 1
    )
    source_node = nodes[src_idx]
    target_node = nodes[dst_idx]
    st.info(
        f"Selected Source Node: `{source_node}` | Selected Target Node: `{target_node}`"
    )

# Preview map of start and end nodes before running Dijkstra
fig_prev, ax_prev = ox.plot_graph(
    G,
    node_size=0,
    bgcolor="#111111",
    edge_color="#3a3a3a",
    show=False,
    close=False,
)
ax_prev.scatter(
    [G.nodes[source_node]["x"]],
    [G.nodes[source_node]["y"]],
    c="#2ec4b6",
    s=90,
    zorder=5,
    label="Start",
)
ax_prev.scatter(
    [G.nodes[target_node]["x"]],
    [G.nodes[target_node]["y"]],
    c="#ffbe0b",
    s=90,
    zorder=5,
    label="End",
)
ax_prev.legend(loc="upper right")
st.pyplot(fig_prev, clear_figure=True)

if st.button("Run Dijkstra", type="primary"):
    result = run_dijkstra(G, source_node, target_node, weight_attr=weight_attr)

    if not result["reachable"]:
        st.warning(
            "No directed path found between the selected source and target nodes."
        )
    else:
        m1, m2, m3, m4 = st.columns(4)
        unit_label = "m" if weight_attr == "length" else "s"
        m1.metric("Shortest Cost", f"{result['total_cost']:.2f} {unit_label}")
        m2.metric(
            "Visited Nodes",
            f"{result['visited_nodes']} / {result['total_graph_nodes']}",
        )
        m3.metric("Execution Time", f"{result['elapsed_ms']:.2f} ms")
        m4.metric("Path Hops (Nodes)", len(result["path"]))

        fig_route, ax_route = ox.plot_graph_route(
            G,
            result["path"],
            route_color="#e63946",
            route_linewidth=3,
            node_size=0,
            bgcolor="#111111",
            edge_color="#444444",
            show=False,
            close=False,
        )
        st.pyplot(fig_route, clear_figure=True)
