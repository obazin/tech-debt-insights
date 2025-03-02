import logging
from dataclasses import asdict, dataclass

import networkx as nx
import pandas as pd
from pandas import DataFrame
from pandasql import sqldf

from domain.coupling.lang import InternalDependency


@dataclass
class DependencyScore:
    item: str
    count: int
    direction: str


@dataclass
class DependenciesStatistics:
    min: int
    max: int
    average: float
    median: float
    percentile1: float
    percentile2: float
    percentile3: float

    @classmethod
    def from_dict(cls, data: dict, percentiles: dict) -> "DependenciesStatistics":
        try:
            stats = DependenciesStatistics(
                int(data["min"]),
                int(data["max"]),
                float(data["mean"]),
                float(data["median"]),
                float(percentiles[0.25]),
                float(percentiles[0.5]),
                float(percentiles[0.75]),
            )
            return stats
        except KeyError as e:
            logging.log(logging.ERROR, f"{e}")


@dataclass
class StatisticsGroup:
    incoming: DependenciesStatistics
    outgoing: DependenciesStatistics


@dataclass
class DependenciesReport:
    statistics: StatisticsGroup
    outgoing_dependencies: list[DependencyScore]
    incoming_dependencies: list[DependencyScore]
    circular_dependencies: list[list[str]]

    def to_dict(self) -> dict:
        return asdict(self)


def create_recap(dependencies: list[InternalDependency]) -> DependenciesReport:
    dependencies_as_dicts = [d.to_dict() for d in dependencies]
    df = pd.DataFrame(dependencies_as_dicts, columns=["from_file", "to_file"])
    stats = calculate_dependency_statistics(df)
    outgoing = ordered_outgoing_dependencies(df)
    incoming = ordered_incoming_dependencies(df)
    circles = indirect_circular_dependencies(df)

    return DependenciesReport(stats, outgoing, incoming, circles)


def ordered_outgoing_dependencies(df: DataFrame) -> list[DependencyScore]:
    query = """
        SELECT "from_file", COUNT(*) AS out_degree
        FROM df
        GROUP BY "from_file"
        ORDER BY out_degree DESC
    """
    result = sqldf(query, {"df": df})
    return [
        DependencyScore(row["from_file"], row["out_degree"], "outgoing")
        for _, row in result.iterrows()
    ]


def ordered_incoming_dependencies(df: DataFrame) -> list[DependencyScore]:
    query = """
        SELECT "to_file", COUNT(*) AS in_degree
        FROM df
        GROUP BY "to_file"
        ORDER BY in_degree DESC
    """
    result = sqldf(query, {"df": df})
    return [
        DependencyScore(row["to_file"], row["in_degree"], "incoming")  # Fixed direction
        for _, row in result.iterrows()
    ]


def indirect_circular_dependencies(df: DataFrame) -> list[list[str]]:
    graph = nx.DiGraph()
    graph.add_edges_from(df.values)
    all_cycles = list(nx.simple_cycles(graph))
    return [cycle for cycle in all_cycles if len(cycle) > 1]


def calculate_dependency_statistics(df: DataFrame) -> StatisticsGroup:
    outgoing_deps = df.groupby("from_file").size().reset_index(name="out_degree")
    incoming_deps = df.groupby("to_file").size().reset_index(name="in_degree")

    outgoing_summary = (
        outgoing_deps["out_degree"].agg(["min", "max", "mean", "median"]).to_dict()
    )
    outgoing_percentiles = (
        outgoing_deps["out_degree"].quantile([0.25, 0.5, 0.75]).to_dict()
    )

    incoming_summary = (
        incoming_deps["in_degree"].agg(["min", "max", "mean", "median"]).to_dict()
    )
    incoming_percentiles = (
        incoming_deps["in_degree"].quantile([0.25, 0.5, 0.75]).to_dict()
    )

    outgoing_statistics = DependenciesStatistics.from_dict(
        outgoing_summary, outgoing_percentiles
    )
    incoming_statistics = DependenciesStatistics.from_dict(
        incoming_summary, incoming_percentiles
    )

    return StatisticsGroup(incoming_statistics, outgoing_statistics)
