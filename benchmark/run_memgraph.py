import csv
import os
import statistics
import time
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase

from benchmark_config import WARMUP_RUNS, MEASURED_RUNS, TEST_USER_ID
from workloads import WORKLOADS


load_dotenv(".env")
load_dotenv("../.env")

URI = os.getenv("MEMGRAPH_URI")
USERNAME = os.getenv("MEMGRAPH_USERNAME")
PASSWORD = os.getenv("MEMGRAPH_PASSWORD")

OUTPUT_FILE = Path("results/memgraph_results.csv")


def percentile(values, p):
    values = sorted(values)

    if not values:
        return None

    index = (len(values) - 1) * p
    lower = int(index)
    upper = min(lower + 1, len(values) - 1)

    if lower == upper:
        return values[lower]

    return values[lower] + (
        values[upper] - values[lower]
    ) * (index - lower)


def run_query(session, query):
    if "$user_id" in query:
        return session.run(
            query,
            user_id=int(TEST_USER_ID)
        ).consume()

    return session.run(query).consume()


def benchmark_query(session, name, query):

    print(f"Running: {name}")

    # -------------------------
    # Warm-up
    # -------------------------

    for i in range(WARMUP_RUNS):

        try:
            run_query(session, query)

        except Exception as exc:
            print(
                f"Warm-up error {i + 1}: "
                f"{type(exc).__name__}: {exc}"
            )

    # -------------------------
    # Measured runs
    # -------------------------

    latencies = []
    errors = 0

    for _ in range(MEASURED_RUNS):

        start = time.perf_counter()

        try:

            run_query(session, query)

            elapsed_ms = (
                time.perf_counter() - start
            ) * 1000

            latencies.append(elapsed_ms)

        except Exception as exc:

            errors += 1

            print(
                f"Error in {name}: "
                f"{type(exc).__name__}: {exc}"
            )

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
            len(latencies) /
            total_seconds
        ),
    }


def main():

    print("Connecting to Memgraph...")

    if not URI:
        raise RuntimeError(
            "MEMGRAPH_URI is missing from .env"
        )

    print(f"URI: {URI}")

    driver = GraphDatabase.driver(
        URI,
        auth=(
            USERNAME,
            PASSWORD
        ) if USERNAME else None,
    )

    driver.verify_connectivity()

    print("Connected to Memgraph!")
    print(f"Test user ID: {TEST_USER_ID}")
    print(f"Warm-up runs: {WARMUP_RUNS}")
    print(f"Measured runs: {MEASURED_RUNS}")
    print()

    results = []

    with driver.session() as session:

        for name, query in WORKLOADS.items():

            result = benchmark_query(
                session,
                name,
                query
            )

            results.append(result)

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

            else:

                print(
                    f"  FAILED | "
                    f"Errors: {result['errors']}"
                )

            print()

    driver.close()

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

    print("================================")
    print("MEMGRAPH BENCHMARK COMPLETE")
    print("================================")
    print(f"Results saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()