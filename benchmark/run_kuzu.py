import csv
import statistics
import time
from pathlib import Path

import kuzu

from benchmark_config import WARMUP_RUNS, MEASURED_RUNS, TEST_USER_ID
from workloads import WORKLOADS


# -----------------------------------
# Paths
# -----------------------------------

DB_PATH = Path("../data/kuzu_db")
OUTPUT_FILE = Path("results/kuzu_results.csv")


# -----------------------------------
# Percentile calculation
# -----------------------------------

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


# -----------------------------------
# Run a single query
# -----------------------------------

def run_query(conn, query):

    # Replace the parameter used by your existing workloads
    if "$user_id" in query:
        query = query.replace(
            "$user_id",
            str(TEST_USER_ID)
        )

    # Execute query
    result = conn.execute(query)

    # Consume all results
    while result.has_next():
        result.get_next()


# -----------------------------------
# Benchmark one workload
# -----------------------------------

def benchmark_query(conn, name, query):

    print(f"Running: {name}")

    # --------------------------------
    # Warm-up runs
    # --------------------------------

    for _ in range(WARMUP_RUNS):

        try:
            run_query(
                conn,
                query
            )

        except Exception as exc:
            print(
                f"Warm-up error in {name}: {exc}"
            )

    # --------------------------------
    # Measured runs
    # --------------------------------

    latencies = []
    errors = 0

    for _ in range(MEASURED_RUNS):

        start = time.perf_counter()

        try:

            run_query(
                conn,
                query
            )

            elapsed_ms = (
                time.perf_counter()
                - start
            ) * 1000

            latencies.append(
                elapsed_ms
            )

        except Exception as exc:

            errors += 1

            print(
                f"Error in {name}: {exc}"
            )

    # --------------------------------
    # No successful runs
    # --------------------------------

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

    # --------------------------------
    # Calculate metrics
    # --------------------------------

    total_seconds = (
        sum(latencies) / 1000
    )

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
# Main
# -----------------------------------

def main():

    print("Connecting to Kùzu...")
    print()

    # Create parent directory
    DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------
    # Create / open Kùzu database
    # --------------------------------

    db = kuzu.Database(
        str(DB_PATH)
    )

    conn = kuzu.Connection(
        db
    )

    print("Connected to Kùzu")
    print(
        f"Database path: {DB_PATH}"
    )
    print(
        f"Test user ID: {TEST_USER_ID}"
    )
    print(
        f"Warm-up runs: {WARMUP_RUNS}"
    )
    print(
        f"Measured runs: {MEASURED_RUNS}"
    )
    print()

    # --------------------------------
    # Run all workloads
    # --------------------------------

    results = []

    for name, query in WORKLOADS.items():

        result = benchmark_query(
            conn,
            name,
            query
        )

        results.append(
            result
        )

        # --------------------------------
        # Print results
        # --------------------------------

        if result["p50_ms"] is not None:

            print(
                f"  P50: "
                f"{result['p50_ms']:.2f} ms | "
                f"P95: "
                f"{result['p95_ms']:.2f} ms | "
                f"Avg: "
                f"{result['avg_ms']:.2f} ms | "
                f"QPS: "
                f"{result['throughput_qps']:.2f} | "
                f"Errors: "
                f"{result['errors']}"
            )

        print()

    # --------------------------------
    # Create results directory
    # --------------------------------

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------
    # Save CSV
    # --------------------------------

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

        writer.writerows(
            results
        )

    # --------------------------------
    # Finished
    # --------------------------------

    print(
        "Kùzu benchmark complete!"
    )

    print(
        f"Results saved to: "
        f"{OUTPUT_FILE}"
    )


# -----------------------------------
# Entry point
# -----------------------------------

if __name__ == "__main__":
    main()