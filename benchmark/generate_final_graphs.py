import csv
from pathlib import Path

import matplotlib.pyplot as plt


RESULTS_FILE = Path("results/comparison_table.csv")
GRAPHS_DIR = Path("results/graphs")

GRAPHS_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# LOAD COMPARISON DATA
# --------------------------------------------------

rows = []

with open(
    RESULTS_FILE,
    "r",
    newline="",
    encoding="utf-8"
) as file:

    reader = csv.DictReader(file)

    for row in reader:
        rows.append(row)


queries = [row["query"] for row in rows]

databases = [
    "FalkorDB",
    "CognoDB",
    "Memgraph"
]


# --------------------------------------------------
# HELPER FUNCTION
# --------------------------------------------------

def get_values(metric):

    values = {}

    for database in databases:

        column = f"{database}_{metric}"

        values[database] = [
            float(row[column])
            for row in rows
        ]

    return values


def create_comparison_graph(
    metric,
    ylabel,
    title,
    filename
):

    values = get_values(metric)

    x = list(range(len(queries)))

    width = 0.25

    plt.figure(figsize=(12, 7))

    for index, database in enumerate(databases):

        positions = [
            i + (index - 1) * width
            for i in x
        ]

        plt.bar(
            positions,
            values[database],
            width=width,
            label=database
        )

    plt.xticks(
        x,
        queries,
        rotation=20
    )

    plt.ylabel(ylabel)
    plt.xlabel("Workload")
    plt.title(title)

    plt.legend()

    plt.tight_layout()

    output = GRAPHS_DIR / filename

    plt.savefig(
        output,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print(f"Created: {output}")


# --------------------------------------------------
# 1. P50 LATENCY
# --------------------------------------------------

create_comparison_graph(
    metric="P50_ms",
    ylabel="P50 Latency (ms)",
    title="P50 Latency Comparison",
    filename="final_p50_latency_comparison.png"
)


# --------------------------------------------------
# 2. P95 LATENCY
# --------------------------------------------------

create_comparison_graph(
    metric="P95_ms",
    ylabel="P95 Latency (ms)",
    title="P95 Latency Comparison",
    filename="final_p95_latency_comparison.png"
)


# --------------------------------------------------
# 3. AVERAGE LATENCY
# --------------------------------------------------

create_comparison_graph(
    metric="Avg_ms",
    ylabel="Average Latency (ms)",
    title="Average Latency Comparison",
    filename="final_average_latency_comparison.png"
)


# --------------------------------------------------
# 4. THROUGHPUT
# --------------------------------------------------

create_comparison_graph(
    metric="QPS",
    ylabel="Throughput (Queries per Second)",
    title="Throughput Comparison",
    filename="final_throughput_comparison.png"
)


print()
print("--------------------------------")
print("Final graphs generated!")
print("--------------------------------")
print(f"Location: {GRAPHS_DIR}")