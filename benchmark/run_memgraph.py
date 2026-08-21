import csv
import statistics
import time
from pathlib import Path

import os
from dotenv import load_dotenv
from gqlalchemy import Memgraph

from workloads import WORKLOADS

load_dotenv("../.env")

MEMGRAPH_HOST = os.getenv("MEMGRAPH_HOST")
MEMGRAPH_PORT = int(os.getenv("MEMGRAPH_PORT", "7687"))
MEMGRAPH_USERNAME = os.getenv("MEMGRAPH_USERNAME")
MEMGRAPH_PASSWORD = os.getenv("MEMGRAPH_PASSWORD")


TEST_USER_ID = 14149

WARMUP_RUNS = 10
MEASURED_RUNS = 100

OUTPUT_FILE = Path("results/memgraph_results.csv")


def percentile(values, p):
    values = sorted(values)

    if not values:
        return 0

    index = (len(values) - 1) * p

    lower = int(index)
    upper = min(lower + 1, len(values) - 1)

    if lower == upper:
        return values[lower]

    return (
        values[lower]
        + (values[upper] - values[lower])
        * (index - lower)
    )


def run_query(query):
    if "$user_id" in query:
        parameters = {"user_id": TEST_USER_ID}
    else:
        parameters = {}

    # Consume all results so latency includes query completion
    list(
        db.execute_and_fetch(
            query,
            parameters
        )
    )


def benchmark_query(name, query):

    print(f"Running: {name}")

    # -----------------------------
    # Warm-up
    # -----------------------------

    for _ in range(WARMUP_RUNS):
        try:
            run_query(query)
        except Exception as exc:
            print(f"Warm-up error: {exc}")

    # -----------------------------
    # Measured runs
    # -----------------------------

    latencies = []
    errors = 0

    for _ in range(MEASURED_RUNS):

        start = time.perf_counter()

        try:
            run_query(query)

            elapsed_ms = (
                time.perf_counter() - start
            ) * 1000

            latencies.append(elapsed_ms)

        except Exception as exc:
            errors += 1
            print(f"Error in {name}: {exc}")

    if not latencies:

        return {
            "query": name,
            "runs": MEASURED_RUNS,
            "errors": errors,
            "error_rate": 100.0,
            "p50_ms": None,
            "p95_ms": None,
            "avg_ms": None,
            "throughput_qps": 0,
        }

    total_seconds = sum(latencies) / 1000

    return {
        "query": name,
        "runs": MEASURED_RUNS,
        "errors": errors,
        "error_rate": (
            errors / MEASURED_RUNS
        ) * 100,
        "p50_ms": percentile(
            latencies,
            0.50
        ),
        "p95_ms": percentile(
            latencies,
            0.95
        ),
        "avg_ms": statistics.mean(
            latencies
        ),
        "throughput_qps": (
            len(latencies)
            / total_seconds
        ),
    }


# -----------------------------------
# MAIN
# -----------------------------------

db = Memgraph(
    host=MEMGRAPH_HOST,
    port=MEMGRAPH_PORT,
    username=MEMGRAPH_USERNAME,
    password=MEMGRAPH_PASSWORD,
    encrypted=True,
)

print("Connected to Memgraph!")
print(f"Test user ID: {TEST_USER_ID}")
print(f"Warm-up runs: {WARMUP_RUNS}")
print(f"Measured runs: {MEASURED_RUNS}")
print()

results = []

try:

    for name, query in WORKLOADS.items():

        result = benchmark_query(
            name,
            query
        )

        results.append(result)

        if result["p50_ms"] is not None:
            print(
                f"  P50: {result['p50_ms']:.2f} ms | "
                f"P95: {result['p95_ms']:.2f} ms | "
                f"Avg: {result['avg_ms']:.2f} ms | "
                f"QPS: {result['throughput_qps']:.2f} | "
                f"Errors: {result['errors']}"
            )

        print()

    # -----------------------------------
    # SAVE RESULTS
    # -----------------------------------

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "query",
                "runs",
                "errors",
                "error_rate",
                "p50_ms",
                "p95_ms",
                "avg_ms",
                "throughput_qps",
            ],
        )

        writer.writeheader()
        writer.writerows(results)

    print("Benchmark complete!")
    print(f"Results saved to: {OUTPUT_FILE}")

finally:
    pass