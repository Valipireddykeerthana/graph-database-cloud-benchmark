# Graph Database Cloud Benchmark

A reproducible performance benchmark comparing five graph databases using the same dataset, graph structure, query workloads, and benchmark methodology.

The benchmark evaluates:

- CognoDB
- FalkorDB
- Memgraph
- Neo4j
- Kuzu

CognoDB is the primary comparison target, while the other four systems provide reference points under the documented benchmark configuration.

> **Important:** Results represent the specific configurations and experimental conditions used in this project. They should not be interpreted as a universal ranking of graph database products.

---

## Databases

The benchmark includes five graph database systems:

| Database | Execution / Deployment |
|---|---|
| CognoDB | Cloud-hosted |
| FalkorDB | Cloud-hosted |
| Memgraph | Cloud-hosted |
| Neo4j | Cloud-hosted configuration |
| Kuzu | Local execution |

The benchmark uses the same dataset and workload definitions wherever the database supports the required query model.

Because Kuzu is executed locally while several other systems are accessed through network connections, Kuzu results should not be interpreted as a direct cloud-cost or cloud-latency comparison.

---

# Dataset

**Dataset:** `soc-Epinions1`

**Source:** Stanford SNAP

### Dataset size

- Nodes: **75,879**
- Relationships: **508,837**

The same processed Epinions graph structure is used throughout the benchmark.

Raw and processed datasets are intentionally excluded from the Git repository when they are large or generated locally.

---

# Benchmark Methodology

Each standard benchmark workload uses:

- **10 warm-up runs**
- **100 measured runs**
- P50 latency
- P95 latency
- Average latency
- Throughput (QPS)
- Error rate

Warm-up runs are excluded from the reported latency and throughput statistics.

The measured runs are used for the final P50, P95, average latency, throughput, and error-rate calculations.

This separation reduces the influence of initial connection establishment, cache population, and other startup effects.

---

## Workloads

The benchmark contains five graph workloads:

1. **Point lookup**
2. **One-hop traversal**
3. **Two-hop traversal**
4. **Three-hop traversal**
5. **Count relationships**

The same workload definitions and test user ID are used across the databases wherever supported.

---

# Standard Benchmark Results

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

For the completed standard benchmark runs represented by the tables above:

**0% recorded error rate**

The concurrency experiment is reported separately because some database/configuration combinations experienced failures under concurrent load.

---

# Concurrency Benchmark

A separate mixed-workload concurrency experiment was performed using:

- **1 client**
- **10 clients**
- **40 clients**
- **5 requests per client**

The concurrency benchmark records successful requests and failed requests separately.

Failed requests are not converted into latency values.

## Observed Results

### Memgraph

| Clients | P50 | P95 | Average | QPS | Errors |
|---:|---:|---:|---:|---:|---:|
| 1 | 1689.88 ms | 1722.77 ms | 1663.83 ms | 0.60 | 0 |
| 10 | 12337.06 ms | 27864.45 ms | 14015.09 ms | 0.57 | 0 |
| 40 | 17093.34 ms | 66672.25 ms | 24160.03 ms | 0.61 | 0 |

### Kuzu

| Clients | P50 | P95 | Average | QPS | Errors |
|---:|---:|---:|---:|---:|---:|
| 1 | 50.12 ms | 139.48 ms | 73.35 ms | 13.60 | 0 |
| 10 | 78.39 ms | 106.48 ms | 77.12 ms | 12.94 | 41 |
| 40 | 83.42 ms | 227.33 ms | 113.76 ms | 8.78 | 183 |

### FalkorDB

The mixed-workload concurrency run failed for the tested configuration:

| Clients | Errors |
|---:|---:|
| 1 | 5 |
| 10 | 50 |
| 40 | 200 |

### CognoDB

The mixed-workload concurrency run failed for the tested configuration:

| Clients | Errors |
|---:|---:|
| 1 | 5 |
| 10 | 50 |
| 40 | 200 |

### Neo4j

Neo4j's concurrency driver connection returned:

```text
Unable to retrieve routing information