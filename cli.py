"""
Tech Debt Insights CLI

A command-line interface for analyzing internal dependencies and commit patterns
in your codebase directly using the domain layer.
"""

import json
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from domain.coupling.lang import parse_project
from domain.coupling.stats import create_recap
from domain.coupling.graph import create_network_graph

app = typer.Typer(
    name="tdi",
    help="Tech Debt Insights - Analyze internal dependencies and commit patterns",
    add_completion=False,
)

console = Console()


@app.command()
def dependencies(
    project_path: Path = typer.Argument(
        ...,
        help="Path to the project directory to analyze",
        exists=True,
        dir_okay=True,
        file_okay=False,
        resolve_path=True,
    ),
    output: Optional[Path] = typer.Option(
        None,
        "--output",
        "-o",
        help="Output file path for JSON export (optional)",
    ),
) -> None:
    """
    Parse a project and list all internal dependencies.

    Supports: Python, JavaScript, TypeScript, Java, Rust
    """
    console.print(f"\n[bold blue]Analyzing dependencies in:[/] {project_path}\n")

    deps = parse_project(str(project_path))

    if not deps:
        console.print("[yellow]No dependencies found.[/]")
        return

    table = Table(title=f"Internal Dependencies ({len(deps)} found)")
    table.add_column("From", style="cyan", no_wrap=False)
    table.add_column("To", style="green", no_wrap=False)
    table.add_column("Type", style="magenta")

    for dep in deps:
        table.add_row(dep.from_file, dep.to_file, dep.dependency_type)

    console.print(table)

    if output:
        data = [dep.to_dict() for dep in deps]
        output.write_text(json.dumps(data, indent=2))
        console.print(f"\n[green]✓ Exported to {output}[/]")


@app.command()
def stats(
    project_path: Path = typer.Argument(
        ...,
        help="Path to the project directory to analyze",
        exists=True,
        dir_okay=True,
        file_okay=False,
        resolve_path=True,
    ),
    top: int = typer.Option(
        10,
        "--top",
        "-n",
        help="Number of top dependencies to show",
    ),
    output: Optional[Path] = typer.Option(
        None,
        "--output",
        "-o",
        help="Output file path for JSON export (optional)",
    ),
) -> None:
    """
    Generate dependency statistics and identify coupling issues.

    Shows statistics about incoming/outgoing dependencies,
    identifies circular dependencies, and ranks files by coupling.
    """
    console.print(f"\n[bold blue]Analyzing dependencies in:[/] {project_path}\n")

    deps = parse_project(str(project_path))

    if not deps:
        console.print("[yellow]No dependencies found.[/]")
        return

    report = create_recap(deps)

    # Statistics Panel
    stats_table = Table(title="Dependency Statistics", show_header=True)
    stats_table.add_column("Metric", style="cyan")
    stats_table.add_column("Incoming", style="green", justify="right")
    stats_table.add_column("Outgoing", style="yellow", justify="right")

    incoming = report.statistics.incoming
    outgoing = report.statistics.outgoing

    stats_table.add_row("Min", str(incoming.min), str(outgoing.min))
    stats_table.add_row("Max", str(incoming.max), str(outgoing.max))
    stats_table.add_row("Average", f"{incoming.average:.2f}", f"{outgoing.average:.2f}")
    stats_table.add_row("Median", f"{incoming.median:.2f}", f"{outgoing.median:.2f}")
    stats_table.add_row("25th Percentile", f"{incoming.percentile1:.2f}", f"{outgoing.percentile1:.2f}")
    stats_table.add_row("50th Percentile", f"{incoming.percentile2:.2f}", f"{outgoing.percentile2:.2f}")
    stats_table.add_row("75th Percentile", f"{incoming.percentile3:.2f}", f"{outgoing.percentile3:.2f}")

    console.print(stats_table)
    console.print()

    # Top Outgoing Dependencies
    out_table = Table(title=f"Top {top} Outgoing Dependencies (files with most imports)")
    out_table.add_column("File", style="cyan", no_wrap=False)
    out_table.add_column("Count", style="yellow", justify="right")

    for score in report.outgoing_dependencies[:top]:
        out_table.add_row(score.item, str(score.count))

    console.print(out_table)
    console.print()

    # Top Incoming Dependencies
    in_table = Table(title=f"Top {top} Incoming Dependencies (most imported files)")
    in_table.add_column("File", style="green", no_wrap=False)
    in_table.add_column("Count", style="yellow", justify="right")

    for score in report.incoming_dependencies[:top]:
        in_table.add_row(score.item, str(score.count))

    console.print(in_table)
    console.print()

    # Circular Dependencies
    if report.circular_dependencies:
        console.print(
            Panel(
                f"[bold red]⚠ Found {len(report.circular_dependencies)} circular dependency cycle(s)[/]",
                title="Circular Dependencies",
                border_style="red",
            )
        )
        for i, cycle in enumerate(report.circular_dependencies[:10], 1):
            cycle_str = " → ".join(cycle) + f" → {cycle[0]}"
            console.print(f"  [red]{i}.[/] {cycle_str}")
        if len(report.circular_dependencies) > 10:
            console.print(f"  [dim]... and {len(report.circular_dependencies) - 10} more[/]")
    else:
        console.print("[green]✓ No circular dependencies found[/]")

    if output:
        output.write_text(json.dumps(report.to_dict(), indent=2))
        console.print(f"\n[green]✓ Exported to {output}[/]")


@app.command()
def graph(
    project_path: Path = typer.Argument(
        ...,
        help="Path to the project directory to analyze",
        exists=True,
        dir_okay=True,
        file_okay=False,
        resolve_path=True,
    ),
    output: Path = typer.Option(
        Path("dependency_graph.pdf"),
        "--output",
        "-o",
        help="Output file path for the PDF graph",
    ),
) -> None:
    """
    Generate a visual network graph of dependencies.

    Creates a PDF showing the dependency structure with
    tightly coupled components highlighted in yellow.
    """
    console.print(f"\n[bold blue]Analyzing dependencies in:[/] {project_path}\n")

    deps = parse_project(str(project_path))

    if not deps:
        console.print("[yellow]No dependencies found.[/]")
        return

    console.print(f"[dim]Found {len(deps)} dependencies, generating graph...[/]")

    # Convert to the format expected by create_network_graph
    deps_dicts = [
        {"from": dep.from_file, "to": dep.to_file, "type": dep.dependency_type}
        for dep in deps
    ]

    pdf_stream = create_network_graph(deps_dicts, str(project_path))

    output.write_bytes(pdf_stream.read())
    console.print(f"\n[green]✓ Graph exported to {output}[/]")
    console.print("[dim]Yellow nodes indicate tightly coupled components[/]")


if __name__ == "__main__":
    app()

