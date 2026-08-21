import csv
import os
import statistics
import time
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase

from config import QUERIES, WARMUP_RUNS, MEASURED_RUNS


TEST_USER_ID = "14149"
OUTPUT_FILE = Path("results/neo4j_results.csv")

def percentile(values, p):
    values = sorted(values)

    if not values:
        return 0

    index = (len(values) - 1) * p
    lower = int(index)
    upper = min(lower + 1, len(values) - 1)

    if lower == upper:
        return values[lower]

    return values[lower] + (values[upper] - values[lower]) * (index - lower)


def run_query(session, query, needs_user_id):
    if needs_user_id:
        return session.run(
            query,
            user_id=TEST_USER_ID
        ).consume()

    return session.run(query).consume()


def benchmark_query(driver, name, query):
    needs_user_id = "$user_id" in query

    # Warm-up
    with driver.session() as session:
        for _ in range(WARMUP_RUNS):
            run_query(session, query, needs_user_id)

    latencies = []
    errors = 0

    # Measured runs
    for _ in range(MEASURED_RUNS):
        start = time.perf_counter()

        try:
            with driver.session() as session:
                run_query(session, query, needs_user_id)

            elapsed_ms = (time.perf_counter() - start) * 1000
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
        "error_rate": (errors / MEASURED_RUNS) * 100,
        "p50_ms": percentile(latencies, 0.50),
        "p95_ms": percentile(latencies, 0.95),
        "avg_ms": statistics.mean(latencies),
        "throughput_qps": len(latencies) / total_seconds,
    }


def main():
    load_dotenv("../.env")

    driver = GraphDatabase.driver(
    os.getenv("NEO4J_URI"),
    auth=(
        os.getenv("NEO4J_USERNAME"),
        os.getenv("NEO4J_PASSWORD"),
    ),
)
    try:
        driver.verify_connectivity()
        print("Connected to Neo4j")
        print(f"Test user ID: {TEST_USER_ID}")
        print(f"Warm-up runs: {WARMUP_RUNS}")
        print(f"Measured runs: {MEASURED_RUNS}\n")

        results = []

        for name, query in QUERIES.items():
            print(f"Running: {name}")

            result = benchmark_query(
                driver,
                name,
                query,
            )

            results.append(result)

            print(
                f"  p50: {result['p50_ms']:.2f} ms | "
                f"p95: {result['p95_ms']:.2f} ms | "
                f"Errors: {result['errors']}"
            )

        OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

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

        print("\n✅ Benchmark complete")
        print(f"Results saved to: {OUTPUT_FILE}")

    finally:
        driver.close()


if __name__ == "__main__":
    main()