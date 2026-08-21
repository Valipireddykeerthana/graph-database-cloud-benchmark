import pandas as pd

# Load all database results
f = pd.read_csv("results/falkordb_results.csv")
c = pd.read_csv("results/cognodb_results.csv")
n = pd.read_csv("results/neo4j_results.csv")
m = pd.read_csv("results/memgraph_results.csv")

# Start with query names
table = f[["query"]].copy()


def add_database(table, df, name):
    table[f"{name}_P50_ms"] = df["p50_ms"].values
    table[f"{name}_P95_ms"] = df["p95_ms"].values
    table[f"{name}_Avg_ms"] = df["avg_ms"].values
    table[f"{name}_QPS"] = df["throughput_qps"].values

    return table


# Add all four databases
table = add_database(table, f, "FalkorDB")
table = add_database(table, c, "CognoDB")
table = add_database(table, n, "Neo4j")
table = add_database(table, m, "Memgraph")

# Save comparison table
table.to_csv(
    "results/comparison_table.csv",
    index=False
)

print("Comparison table created!")
print()
print(table.round(2).to_string(index=False))