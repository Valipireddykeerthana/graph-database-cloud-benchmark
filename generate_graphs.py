import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# -----------------------------
# Load benchmark results
# -----------------------------

falkordb = pd.read_csv("results/falkordb_results.csv")
cognodb = pd.read_csv("results/cognodb_results.csv")

# Output folder
output_dir = Path("results/graphs")
output_dir.mkdir(parents=True, exist_ok=True)

# -----------------------------
# Common workloads
# -----------------------------

workloads = [
    "point_lookup",
    "one_hop",
    "two_hop",
    "three_hop",
    "count_relationships"
]

falkordb = falkordb.set_index("query").loc[workloads]
cognodb = cognodb.set_index("query").loc[workloads]

x = range(len(workloads))
width = 0.35


# -----------------------------
# 1. P50 Latency
# -----------------------------

plt.figure(figsize=(10, 6))

plt.bar(
    [i - width / 2 for i in x],
    falkordb["p50_ms"],
    width,
    label="FalkorDB"
)

plt.bar(
    [i + width / 2 for i in x],
    cognodb["p50_ms"],
    width,
    label="CognoDB"
)

plt.xticks(x, workloads, rotation=20)
plt.ylabel("Latency (ms)")
plt.title("P50 Latency Comparison")
plt.legend()
plt.tight_layout()

plt.savefig(output_dir / "p50_latency.png", dpi=300)
plt.close()


# -----------------------------
# 2. P95 Latency
# -----------------------------

plt.figure(figsize=(10, 6))

plt.bar(
    [i - width / 2 for i in x],
    falkordb["p95_ms"],
    width,
    label="FalkorDB"
)

plt.bar(
    [i + width / 2 for i in x],
    cognodb["p95_ms"],
    width,
    label="CognoDB"
)

plt.xticks(x, workloads, rotation=20)
plt.ylabel("Latency (ms)")
plt.title("P95 Latency Comparison")
plt.legend()
plt.tight_layout()

plt.savefig(output_dir / "p95_latency.png", dpi=300)
plt.close()


# -----------------------------
# 3. Average Latency
# -----------------------------

plt.figure(figsize=(10, 6))

plt.bar(
    [i - width / 2 for i in x],
    falkordb["avg_ms"],
    width,
    label="FalkorDB"
)

plt.bar(
    [i + width / 2 for i in x],
    cognodb["avg_ms"],
    width,
    label="CognoDB"
)

plt.xticks(x, workloads, rotation=20)
plt.ylabel("Average Latency (ms)")
plt.title("Average Latency Comparison")
plt.legend()
plt.tight_layout()

plt.savefig(output_dir / "average_latency.png", dpi=300)
plt.close()


# -----------------------------
# 4. Throughput
# -----------------------------

plt.figure(figsize=(10, 6))

plt.bar(
    [i - width / 2 for i in x],
    falkordb["throughput_qps"],
    width,
    label="FalkorDB"
)

plt.bar(
    [i + width / 2 for i in x],
    cognodb["throughput_qps"],
    width,
    label="CognoDB"
)

plt.xticks(x, workloads, rotation=20)
plt.ylabel("Throughput (queries/sec)")
plt.title("Throughput Comparison")
plt.legend()
plt.tight_layout()

plt.savefig(output_dir / "throughput.png", dpi=300)
plt.close()


# -----------------------------
# 5. Error Rate
# -----------------------------

plt.figure(figsize=(10, 6))

plt.bar(
    [i - width / 2 for i in x],
    falkordb["error_rate"],
    width,
    label="FalkorDB"
)

plt.bar(
    [i + width / 2 for i in x],
    cognodb["error_rate"],
    width,
    label="CognoDB"
)

plt.xticks(x, workloads, rotation=20)
plt.ylabel("Error Rate (%)")
plt.title("Error Rate Comparison")
plt.legend()
plt.tight_layout()

plt.savefig(output_dir / "error_rate.png", dpi=300)
plt.close()


print("✅ All graphs generated successfully!")
print(f"Graphs saved in: {output_dir}")