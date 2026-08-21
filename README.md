# Graph Database Cloud Benchmark

A performance benchmark comparing three cloud-hosted graph databases using the same dataset, graph structure, and query workloads.

## Databases

The benchmark compares:

- FalkorDB
- CognoDB
- Memgraph

All databases were tested using the same graph dataset and the same workloads.

---

## Dataset

**Dataset:** soc-Epinions1  
**Source:** Stanford SNAP

### Dataset size

- Nodes: 75,879
- Relationships: 508,837

The same processed dataset was loaded into each database.

---

## Benchmark Methodology

Each database was tested using:

- 10 warm-up runs
- 100 measured runs
- P50 latency
- P95 latency
- Average latency
- Throughput (QPS)
- Error rate

### Workloads

The benchmark contains five workloads:

1. Point lookup
2. One-hop traversal
3. Two-hop traversal
4. Three-hop traversal
5. Count relationships

The same Cypher queries and test user ID were used across the databases wherever supported.

---

# Results

## P50 Latency

| Workload | FalkorDB (ms) | CognoDB (ms) | Memgraph (ms) |
|---|---:|---:|---:|
| Point lookup | 19.62 | 306.91 | 737.85 |
| One-hop | 45.07 | 306.96 | 721.17 |
| Two-hop | 85.66 | 307.23 | 723.48 |
| Three-hop | 102.03 | 307.03 | 714.73 |
| Count relationships | 18.80 | 307.00 | 737.25 |

## P95 Latency

| Workload | FalkorDB (ms) | CognoDB (ms) | Memgraph (ms) |
|---|---:|---:|---:|
| Point lookup | 293.27 | 331.74 | 950.56 |
| One-hop | 269.89 | 318.62 | 843.56 |
| Two-hop | 296.23 | 331.24 | 791.22 |
| Three-hop | 150.51 | 323.85 | 788.95 |
| Count relationships | 289.46 | 346.02 | 779.71 |

## Average Latency

| Workload | FalkorDB (ms) | CognoDB (ms) | Memgraph (ms) |
|---|---:|---:|---:|
| Point lookup | 71.78 | 304.14 | 776.51 |
| One-hop | 78.41 | 302.09 | 755.04 |
| Two-hop | 79.41 | 318.43 | 747.52 |
| Three-hop | 90.08 | 314.38 | 731.39 |
| Count relationships | 83.87 | 310.28 | 744.25 |

## Throughput

| Workload | FalkorDB (QPS) | CognoDB (QPS) | Memgraph (QPS) |
|---|---:|---:|---:|
| Point lookup | 13.93 | 3.29 | 1.29 |
| One-hop | 12.75 | 3.31 | 1.32 |
| Two-hop | 12.59 | 3.14 | 1.34 |
| Three-hop | 11.10 | 3.18 | 1.37 |
| Count relationships | 11.92 | 3.22 | 1.34 |

## Error Rate

All measured workloads completed with:

**0% error rate**

for all three databases.

---

# Performance Summary

Based on the measured benchmark results:

### FalkorDB

FalkorDB recorded the lowest latency and highest throughput across the tested workloads.

Its P50 latency ranged from approximately **18.80 ms to 102.03 ms**, while throughput ranged from approximately **11.10 to 13.93 QPS**.

### CognoDB

CognoDB showed intermediate performance.

P50 latency remained relatively stable at approximately **307 ms**, with throughput around **3.14–3.31 QPS**.

### Memgraph

Memgraph recorded the highest latency in this benchmark configuration.

P50 latency ranged from approximately **714.73 ms to 737.85 ms**, with throughput between **1.29 and 1.37 QPS**.

---

# Performance Comparison

For this benchmark configuration:

**FalkorDB > CognoDB > Memgraph**

in terms of measured query latency and throughput.

This ordering describes the results of this specific experiment and should not be interpreted as a universal ranking of the database systems.

Differences can be affected by:

- Cloud instance specifications
- Network latency
- Database configuration
- Indexing
- Query execution plans
- Client drivers
- Connection overhead
- Dataset loading and storage configuration

---

# Graphs

Final comparison graphs are available in:

```text
results/graphs/