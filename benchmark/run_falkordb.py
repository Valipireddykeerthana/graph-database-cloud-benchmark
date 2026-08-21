import csv
import os
import statistics
import time
from pathlib import Path

from dotenv import load_dotenv
from falkordb import FalkorDB

from benchmark_config import WARMUP_RUNS, MEASURED_RUNS, TEST_USER_ID
from workloads import WORKLOADS


PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


HOST = os.getenv("FALKORDB_HOST")
PORT = int(os.getenv("FALKORDB_PORT", "56910"))
USERNAME = os.getenv("FALKORDB_USERNAME")
PASSWORD = os.getenv("FALKORDB_PASSWORD")

OUTPUT_FILE = Path("results/falkordb_results.csv")


def percentile(values, p):
    values = sorted(values)

    if not values:
        return 0

    index = (len(values) - 1) * p
    lower = int(index)
    upper = min(lower + 1, len(values) - 1)

    if lower == upper:
        return values[lower]

    return values[lower] + (
        values[upper] - values[lower]
    ) * (index - lower)


def run_query(graph, query):
    if "$user_id" in query:
        return graph.query(
            query,
            params={"user_id": int(TEST_USER_ID)}
        )

    return graph.query(query)


def benchmark_query(graph, name, query):
    print(f"Running: {name}")

    # Warm-up
    for _ in range(WARMUP_RUNS):
        run_query(graph, query)

    latencies = []
    errors = 0

    # Measured runs
    for _ in range(MEASURED_RUNS):
        start = time.perf_counter()

        try:
            run_query(graph, query)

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
        "p50_ms": percentile(latencies, 0.50),
        "p95_ms": percentile(latencies, 0.95),
        "avg_ms": statistics.mean(latencies),
        "throughput_qps": (
            len(latencies) / total_seconds
        ),
    }


def main():
    print("Connecting to FalkorDB...")

    db = FalkorDB(
        host=HOST,
        port=PORT,
        username=USERNAME,
        password=PASSWORD,
        ssl=False,
    )

    graph = db.select_graph("epinions")

    print("Connected to FalkorDB")
    print(f"Test user ID: {TEST_USER_ID}")
    print(f"Warm-up runs: {WARMUP_RUNS}")
    print(f"Measured runs: {MEASURED_RUNS}")
    print()

    results = []

    for name, query in WORKLOADS.items():

        result = benchmark_query(
            graph,
            name,
            query,
        )

        results.append(result)

        print(
            f"  p50: {result['p50_ms']:.2f} ms | "
            f"p95: {result['p95_ms']:.2f} ms | "
            f"Errors: {result['errors']}"
        )
        print()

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

    print("✅ FalkorDB benchmark complete")
    print(f"Results saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()