import io

import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.lines import Line2D


def create_network_graph(dependencies: list, project_path: str = "") -> io.BytesIO:
    G = nx.DiGraph()
    for dep in dependencies:
        G.add_edge(dep["from"], dep["to"], type=dep["type"])

    sccs = list(nx.strongly_connected_components(G))
    tightly_coupled_components = [scc for scc in sccs if len(scc) > 1]

    in_degrees = dict(G.in_degree())
    out_degrees = dict(G.out_degree())
    # betweenness = nx.betweenness_centrality(G)
    # clustering = nx.clustering(G.to_undirected())

    # sorted_in_degrees = sorted(in_degrees.items(), key=lambda x: x[1], reverse=True)
    # sorted_out_degrees = sorted(out_degrees.items(), key=lambda x: x[1], reverse=True)

    # Assign colors based on tight coupling
    color_map = []
    for node in G:
        if any(node in scc for scc in tightly_coupled_components):
            color_map.append("yellow")
        else:
            color_map.append("blue")

    # Create a mapping of original nodes to new labels
    labels = {}
    for node in G.nodes():
        if "/" in node:
            # Remove the base path from the node label
            new_label = node.replace(project_path, "")
            labels[node] = new_label
        else:
            labels[node] = node

    # Increase the figure size
    plt.figure(figsize=(20, 20))  # Adjust the figsize as needed

    # Adjust the layout
    pos = nx.spring_layout(
        G, k=0.9, iterations=120
    )  # Lower k value for tighter spacing

    # Draw nodes with adjusted size
    nx.draw_networkx_nodes(
        G,
        pos,
        node_color=color_map,
        node_size=200,  # Adjust node size
    )

    # Draw edges with adjusted width
    nx.draw_networkx_edges(
        G,
        pos,
        arrowstyle="-|>",
        arrowsize=10,
        width=1.0,  # Adjust edge width
        edge_color="gray",
    )

    # Draw labels with smaller font size and custom labels
    nx.draw_networkx_labels(
        G,
        pos,
        labels=labels,  # Use the custom labels here
        font_size=8,  # Reduce font size
        font_family="sans-serif",
    )

    # Optionally, create a legend

    legend_elements = [
        Line2D(
            [0],
            [0],
            marker="o",
            color="w",
            label="Tightly Coupled",
            markerfacecolor="red",
            markersize=10,
        ),
        Line2D(
            [0],
            [0],
            marker="o",
            color="w",
            label="Loosely Coupled",
            markerfacecolor="green",
            markersize=10,
        ),
    ]
    plt.legend(handles=legend_elements, loc="best")

    # Remove axes
    plt.axis("off")

    # Save the figure with higher resolution
    plt.tight_layout()
    # Save pdf to a stream, writing to disk is not necessary
    pdf_stream = io.BytesIO()
    plt.savefig(pdf_stream, format="PDF", dpi=600)  # Increase DPI for better quality
    pdf_stream.seek(0)
    plt.close()
    return pdf_stream
