import pandas as pd
from pandas import DataFrame
import networkx as nx
from pandasql import sqldf


def create_recap(dependencies: list) -> dict:
    df = pd.DataFrame(dependencies, columns=["from", "to"])
    stats = calculate_dependency_statistics(df)
    outgoing = ordered_outgoing_dependencies(df)
    incoming = ordered_incoming_dependencies(df)
    circles = indirect_circular_dependencies(df)
    result = {
        "statistics": stats,
        "outgoingDependencies": outgoing,
        "incomingDependencies": incoming,
        "circles": circles,
    }
    return result


def ordered_outgoing_dependencies(df: DataFrame) -> list:
    query = """
        SELECT "from", COUNT(*) AS out_degree
        FROM df
        GROUP BY "from"
        ORDER BY out_degree DESC
    """
    result = sqldf(query, locals())
    return [{row["from"]: row["out_degree"]} for _, row in result.iterrows()]


def ordered_incoming_dependencies(df: DataFrame) -> list:
    query = """
        SELECT "to", COUNT(*) AS in_degree
        FROM df
        GROUP BY "to"
        ORDER BY in_degree DESC
    """
    result = sqldf(query, locals())
    return [{row["to"]: row["in_degree"]} for _, row in result.iterrows()]


def indirect_circular_dependencies(df: DataFrame) -> list:
    # Create a directed graph from the DataFrame
    graph = nx.DiGraph()

    # Add edges from the DataFrame
    graph.add_edges_from(df.values)

    # Find all cycles in the graph
    return list(nx.simple_cycles(graph))


def calculate_dependency_statistics(df: DataFrame) -> dict:
    """
    Calculate summary statistics and percentiles for outgoing and incoming dependencies.

    Parameters:
        outgoing_stats (pd.DataFrame): DataFrame containing outgoing dependency data with 'out_degree' column.
        incoming_stats (pd.DataFrame): DataFrame containing incoming dependency data with 'in_degree' column.

    Returns:
        dict: A dictionary containing summary statistics and percentiles for outgoing and incoming dependencies.
    """

    # Count outgoing dependencies for each "from"
    outgoing_stats = df.groupby("from").size().reset_index(name="out_degree")

    # Count incoming dependencies for each "to"
    incoming_stats = df.groupby("to").size().reset_index(name="in_degree")

    # Calculate summary statistics for outgoing dependencies
    outgoing_summary = (
        outgoing_stats["out_degree"].agg(["min", "max", "mean", "median"]).to_dict()
    )
    outgoing_percentiles = {
        str(k): v
        for k, v in outgoing_stats["out_degree"]
        .quantile([0.25, 0.5, 0.75])
        .to_dict()
        .items()
    }

    # Calculate summary statistics for incoming dependencies
    incoming_summary = (
        incoming_stats["in_degree"].agg(["min", "max", "mean", "median"]).to_dict()
    )
    incoming_percentiles = {
        str(k): v
        for k, v in incoming_stats["in_degree"]
        .quantile([0.25, 0.5, 0.75])
        .to_dict()
        .items()
    }
    # Combine results into a JSON-like dictionary
    result = {
        "outgoing": {"summary": outgoing_summary, "percentiles": outgoing_percentiles},
        "incoming": {"summary": incoming_summary, "percentiles": incoming_percentiles},
    }

    return result


# Example usage (replace outgoing_stats and incoming_stats with actual DataFrames)
# outgoing_stats = pd.DataFrame({'out_degree': [...]})
# incoming_stats = pd.DataFrame({'in_degree': [...]})
# stats = calculate_dependency_statistics(outgoing_stats, incoming_stats)
# print(stats)

# def not_used():
#     # Dependencies "from" each module
#     dependencies_from = df.groupby("from").size().reset_index(name="out_degree")
#     print("\nDependencies from :")
#     print(dependencies_from)
#
#     # Dependencies "to" each module
#     dependencies_to = df.groupby("to").size().reset_index(name="in_degree")
#     print("\nDependencies to :")
#     print(dependencies_to)
#
#     # Combine in_degree and out_degree with the original DataFrame
#     df_stats = df.merge(dependencies_from, on="from", how="left").merge(
#         dependencies_to, on="to", how="left"
#     )
#     print("\nMerged dependencies :")
#     print(df_stats)
