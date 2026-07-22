"""Fraud network visualization using pyvis. Dark theme, interactive, hackathon-ready."""

import pandas as pd
from pyvis.network import Network
import tempfile
import os

# Node type styling
NODE_STYLES = {
    "Scammer": {"color": "#ff2d55", "shape": "dot", "size": 30},
    "Mule_Bank": {"color": "#ff9500", "shape": "diamond", "size": 25},
    "Kingpin": {"color": "#ff0000", "shape": "star", "size": 45},
    "Victim": {"color": "#30d158", "shape": "dot", "size": 20},
    "IP": {"color": "#5e5ce6", "shape": "square", "size": 22},
    "UPI": {"color": "#ff9f0a", "shape": "triangle", "size": 22},
    "Phone": {"color": "#64d2ff", "shape": "dot", "size": 20},
    "default": {"color": "#aaaaaa", "shape": "dot", "size": 20},
}


def _get_node_style(node_name: str, node_type: str = "", highlight: str = None) -> dict:
    """Determine visual style based on node type or name patterns."""
    if node_name == highlight:
        return {"color": "#ff0000", "shape": "star", "size": 50}

    # Match by explicit type first, then by name pattern
    for key in NODE_STYLES:
        if key.lower() in node_type.lower() or key.lower() in node_name.lower():
            return NODE_STYLES[key]
    return NODE_STYLES["default"]


def build_network(
    nodes_df: pd.DataFrame,
    edges_df: pd.DataFrame,
    highlight_node: str = None,
    highlight_path: list = None,
    height: str = "600px",
) -> str:
    """Build an interactive pyvis network graph. Returns HTML string.

    Args:
        nodes_df: DataFrame with columns [Node] and optional [Type]
        edges_df: DataFrame with columns [Source, Target]
        highlight_node: Node name to highlight in red (e.g. kingpin)
        highlight_path: List of node names to highlight as a path
        height: Height of the graph widget
    """
    net = Network(
        height=height,
        width="100%",
        bgcolor="#0a0a0f",
        font_color="#e0e0e0",
        directed=True,
        select_menu=False,
        filter_menu=False,
    )

    # Physics settings for a clean layout
    net.set_options("""
    {
        "physics": {
            "forceAtlas2Based": {
                "gravitationalConstant": -80,
                "centralGravity": 0.01,
                "springLength": 150,
                "springConstant": 0.08
            },
            "solver": "forceAtlas2Based",
            "stabilization": {"iterations": 100}
        },
        "edges": {
            "color": {"color": "#00d4ff", "highlight": "#ff2d55"},
            "smooth": {"type": "continuous"},
            "width": 1.5,
            "arrows": {"to": {"enabled": true, "scaleFactor": 0.5}}
        },
        "interaction": {
            "hover": true,
            "tooltipDelay": 100
        }
    }
    """)

    highlight_set = set(highlight_path or [])

    # Add nodes
    node_type_col = "Type" if "Type" in nodes_df.columns else None
    for _, row in nodes_df.iterrows():
        name = row["Node"]
        ntype = row[node_type_col] if node_type_col else ""
        style = _get_node_style(name, ntype, highlight_node)

        # Override color if on highlight path
        color = style["color"]
        border_width = 1
        if name in highlight_set:
            color = "#ff2d55"
            border_width = 3

        net.add_node(
            name,
            label=name,
            color=color,
            shape=style["shape"],
            size=style["size"],
            borderWidth=border_width,
            title=f"{name} ({ntype})" if ntype else name,
        )

    # Add edges
    for _, row in edges_df.iterrows():
        src, tgt = row["Source"], row["Target"]
        edge_color = "#00d4ff"
        edge_width = 1.5

        # Highlight path edges
        if src in highlight_set and tgt in highlight_set:
            edge_color = "#ff2d55"
            edge_width = 3.5

        net.add_edge(src, tgt, color=edge_color, width=edge_width)

    # Generate HTML -- close temp file before pyvis writes (Windows compat)
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".html", mode="w", encoding="utf-8")
    tmp_path = tmp.name
    tmp.close()
    net.save_graph(tmp_path)
    with open(tmp_path, "r", encoding="utf-8") as f:
        html = f.read()
    try:
        os.unlink(tmp_path)
    except PermissionError:
        pass  # Windows may still hold a lock; file is in temp dir, harmless
    return html
