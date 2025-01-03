import pandas as pd
import networkx as nx
import numpy as np
import matplotlib.pyplot as plt
import os

# Initialize variables
commit_id = None
data = []

# List of file extensions to exclude
extensions_to_exclude = [
    ".ico",
    ".png",
    ".svg",
    ".ttf",
    ".cjs",
    ".json",
    ".md",
    ".toml",
    ".lock",
    ".icns",
    ".gitignore",
]

# List of specific file names to exclude
file_names_to_exclude = [
    "package.json",
    "package.lock.json",
    "vite.config.js",
    "postcss.config.js",
    "build.rs",
    "app.css",
]  # Add any specific files you want to exclude


# Read the git history file
with open("log.txt", "r") as file:
    for line in file:
        stripped_line = line.strip()
        if stripped_line:
            if stripped_line.startswith("commit"):
                commit_id = stripped_line.split()[1]  # Getting the commit hash
            else:
                data.append(
                    [commit_id, stripped_line]
                )  # Assuming non-empty lines are file paths

# Create a DataFrame
df = pd.DataFrame(data, columns=["Commit", "File"])

# Drop rows where 'File' might be empty or not a file name
df = df[df["File"].str.contains(".")]

# Exclude files based on extensions
df = df[~df["File"].str.lower().str.endswith(tuple(extensions_to_exclude))]

# Exclude specific file names
df = df[~df["File"].isin(file_names_to_exclude)]

# Create a co-occurrence matrix
co_occurrence = (
    df.groupby("Commit")["File"]
    .apply(lambda x: pd.Series(1, index=x))
    .unstack(fill_value=0)
)
co_matrix = co_occurrence.T.dot(co_occurrence)

# Filter out self-loops
np.fill_diagonal(co_matrix.values, 0)
edges = co_matrix.stack().reset_index()
edges.columns = ["Source", "Target", "Weight"]
edges = edges[edges["Weight"] > 0]

# Create the graph
G = nx.from_pandas_edgelist(edges, "Source", "Target", edge_attr=True)

# Create a mapping from node to base name
node_labels = {node: os.path.basename(node) for node in G.nodes()}

# Node sizes based on the DataFrame
sizes_dict = df["File"].value_counts().to_dict()
size_scaling_factor = 600  # Increased scaling factor for larger nodes
sizes = [sizes_dict.get(node, 1) * size_scaling_factor for node in G.nodes()]

# Choose a layout
pos = nx.kamada_kawai_layout(G)

# Normalize edge widths
max_weight = max(edata["Weight"] for _, _, edata in G.edges(data=True))
edge_width_scaling_factor = 10  # Increased scaling factor for thicker edges
edge_widths = [
    (edata["Weight"] / max_weight) * edge_width_scaling_factor
    for _, _, edata in G.edges(data=True)
]

# **Increase the figure size**
plt.figure(figsize=(32, 24))  # Width and height in inches (doubled)

# **Adjust font sizes**
node_font_size = 16  # Increased from 8 to 16
title_font_size = 24

# Draw the graph
nx.draw_networkx_nodes(G, pos, node_size=sizes, node_color="skyblue", alpha=0.6)
nx.draw_networkx_edges(G, pos, width=edge_widths, alpha=0.5)

# Draw labels with increased font size
for node, (x, y) in pos.items():
    label = node_labels[node]
    plt.text(x, y, label, fontsize=node_font_size, ha="right", va="bottom")

plt.title("Network Graph of File Updates", fontsize=title_font_size)
plt.axis("off")  # Turn off the axis

# **Adjust the DPI if necessary**
plt.tight_layout()
plt.savefig("network_graph.png", format="png", dpi=300)
plt.close()  # Close the plot to free up memory
