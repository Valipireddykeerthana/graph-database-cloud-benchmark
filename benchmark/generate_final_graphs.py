import csv
from pathlib import Path

import matplotlib.pyplot as plt


# ============================================================
# PATHS
# ============================================================

RESULTS_FILE = Path("results/comparison_table.csv")
GRAPHS_DIR = Path("results/graphs")

GRAPHS_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# DATABASES
# ============================================================

DATABASES = [
    "FalkorDB",
    "CognoDB",
    "Memgraph",
    "Neo4j",
    "Kuzu",
]


# ============================================================
# LOAD RESULTS
# ============================================================

def load_results():
    with open(
        RESULTS_FILE,
        "r",
        newline="",
        encoding="utf-8",
    ) as file:
        return list(csv.DictReader(file))


# ============================================================
# GET METRIC VALUES
# ============================================================

def get_values(rows, metric):
    values = {}

    for database in DATABASES:
        column = f"{database}_{metric}"

        values[database] = [
            float(row[column])
            for row in rows
        ]

    return values


# ============================================================
# CREATE COMPARISON GRAPH
# ============================================================

def create_comparison_graph(
    rows,
    metric,
    ylabel,
    title,
    filename,
):
    queries = [row["query"] for row in rows]

    values = get_values(rows, metric)

    x = list(range(len(queries)))

    database_count = len(DATABASES)

    width = 0.15

    plt.figure(figsize=(14, 8))

    for index, database in enumerate(DATABASES):

        offset = (
            index - (database_count - 1) / 2
        ) * width

        positions = [
            i + offset
            for i in x
        ]

        plt.bar(
            positions,
            values[database],
            width=width,
            label=database,
        )

    plt.xticks(
        x,
        queries,
        rotation=20,
    )

    plt.xlabel("Workload")
    plt.ylabel(ylabel)
    plt.title(title)

    plt.legend()

    plt.tight_layout()

    output_file = GRAPHS_DIR / filename

    plt.savefig(
        output_file,
        dpi=300,
        bbox_inches="tight",
    )

    plt.close()

    print(f"Created: {output_file}")


# ============================================================
# MAIN
# ============================================================

def main():

    rows = load_results()

    print("Generating comparison graphs...")
    print()

    # --------------------------------------------------------
    # P50 LATENCY
    # --------------------------------------------------------

    create_comparison_graph(
        rows=rows,
        metric="P50_ms",
        ylabel="P50 Latency (ms)",
        title="P50 Latency Comparison",
        filename="final_p50_latency_comparison.png",
    )

    # --------------------------------------------------------
    # P95 LATENCY
    # --------------------------------------------------------

    create_comparison_graph(
        rows=rows,
        metric="P95_ms",
        ylabel="P95 Latency (ms)",
        title="P95 Latency Comparison",
        filename="final_p95_latency_comparison.png",
    )

    # --------------------------------------------------------
    # AVERAGE LATENCY
    # --------------------------------------------------------

    create_comparison_graph(
        rows=rows,
        metric="Avg_ms",
        ylabel="Average Latency (ms)",
        title="Average Latency Comparison",
        filename="final_average_latency_comparison.png",
    )

    # --------------------------------------------------------
    # THROUGHPUT
    # --------------------------------------------------------

    create_comparison_graph(
        rows=rows,
        metric="QPS",
        ylabel="Throughput (Queries per Second)",
        title="Throughput Comparison",
        filename="final_throughput_comparison.png",
    )

    print()
    print("----------------------------------------")
    print("All comparison graphs generated!")
    print("----------------------------------------")
    print(f"Location: {GRAPHS_DIR}")


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()