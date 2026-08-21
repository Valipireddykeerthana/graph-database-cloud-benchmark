import pandas as pd

# Load benchmark results
f = pd.read_csv("results/falkordb_results.csv")
c = pd.read_csv("results/cognodb_results.csv")
n = pd.read_csv("results/neo4j_results.csv")
m = pd.read_csv("results/memgraph_results.csv")
k = pd.read_csv("results/kuzu_results.csv")


# Start with query names
table = f[["query"]].copy()


# -----------------------------
# Helper function
# -----------------------------

def add_database(table, df, prefix):
    table[f"{prefix}_P50_ms"] = df["p50_ms"].values
    table[f"{prefix}_P95_ms"] = df["p95_ms"].values
    table[f"{prefix}_Avg_ms"] = df["avg_ms"].values
    table[f"{prefix}_QPS"] = df["throughput_qps"].values

    return table


# -----------------------------
# Add all databases
# -----------------------------

table = add_database(table, f, "FalkorDB")
table = add_database(table, c, "CognoDB")
table = add_database(table, n, "Neo4j")
table = add_database(table, m, "Memgraph")
table = add_database(table, k, "Kuzu")


# -----------------------------
# Save comparison table
# -----------------------------

table.to_csv(
    "results/comparison_table.csv",
    index=False
)


print("Comparison table created!")
print()
print(table.round(2).to_string(index=False))