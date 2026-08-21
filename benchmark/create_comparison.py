import csv
from pathlib import Path

RESULTS_DIR = Path("results")

DATABASES = {
    "FalkorDB": RESULTS_DIR / "falkordb_results.csv",
    "CognoDB": RESULTS_DIR / "cognodb_results.csv",
    "Memgraph": RESULTS_DIR / "memgraph_results.csv",
    "Neo4j": RESULTS_DIR / "neo4j_results.csv",
    "Kuzu": RESULTS_DIR / "kuzu_results.csv",
}

OUTPUT_FILE = RESULTS_DIR / "comparison_table.csv"


def load_results(path):
    data = {}

    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            data[row["query"]] = row

    return data


all_results = {
    database: load_results(path)
    for database, path in DATABASES.items()
}

queries = list(all_results["FalkorDB"].keys())


fieldnames = ["query"]

for database in DATABASES:
    fieldnames.extend([
        f"{database}_P50_ms",
        f"{database}_P95_ms",
        f"{database}_Avg_ms",
        f"{database}_QPS",
    ])


with open(
    OUTPUT_FILE,
    "w",
    newline="",
    encoding="utf-8"
) as f:

    writer = csv.DictWriter(
        f,
        fieldnames=fieldnames
    )

    writer.writeheader()

    for query in queries:

        row = {"query": query}

        for database in DATABASES:

            result = all_results[database][query]

            row[f"{database}_P50_ms"] = result["p50_ms"]
            row[f"{database}_P95_ms"] = result["p95_ms"]
            row[f"{database}_Avg_ms"] = result["avg_ms"]
            row[f"{database}_QPS"] = result["throughput_qps"]

        writer.writerow(row)


print("Comparison table created successfully!")
print(f"Saved to: {OUTPUT_FILE}")