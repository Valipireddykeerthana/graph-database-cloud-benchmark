import csv
import statistics
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pandas as pd

from workloads import WORKLOADS


# =================================================
# SETTINGS
# =================================================

CLIENTS = [1, 10, 40]
RUNS_PER_CLIENT = 5

OUTPUT = Path("results/concurrency_results.csv")

TEST_USER_ID = 14149


# =================================================
# DATABASE RUNNERS
# =================================================

def run_falkordb(query):
    import os
    from dotenv import load_dotenv
    from falkordb import FalkorDB

    load_dotenv("../.env")

    db = FalkorDB(
        host=os.getenv("FALKORDB_HOST"),
        port=int(os.getenv("FALKORDB_PORT")),
        username=os.getenv("FALKORDB_USERNAME"),
        password=os.getenv("FALKORDB_PASSWORD"),
        ssl=False,
    )

    graph = db.select_graph("epinions")

    if "$user_id" in query:
        graph.query(
            query,
            params={"user_id": TEST_USER_ID}
        )
    else:
        graph.query(query)


def run_cognodb(query):
    import os
    from dotenv import load_dotenv
    from neo4j import GraphDatabase

    load_dotenv("../.env")

    driver = GraphDatabase.driver(
        os.getenv("COGNODB_URI"),
        auth=(
            os.getenv("COGNODB_USERNAME"),
            os.getenv("COGNODB_PASSWORD"),
        ),
    )

    with driver.session() as session:

        if "$user_id" in query:
            session.run(
                query,
                user_id=str(TEST_USER_ID)
            ).consume()
        else:
            session.run(query).consume()

    driver.close()


def run_memgraph(query):
    import os
    from dotenv import load_dotenv
    from gqlalchemy import Memgraph

    load_dotenv("../.env")

    db = Memgraph(
        host=os.getenv("MEMGRAPH_HOST"),
        port=int(os.getenv("MEMGRAPH_PORT", "7687")),
        username=os.getenv("MEMGRAPH_USERNAME"),
        password=os.getenv("MEMGRAPH_PASSWORD"),
        encrypted=True,
    )

    params = (
        {"user_id": TEST_USER_ID}
        if "$user_id" in query
        else {}
    )

    list(
        db.execute_and_fetch(
            query,
            params
        )
    )


def run_kuzu(query):
    import kuzu

    db = kuzu.Database("../data/kuzu_db")
    conn = kuzu.Connection(db)

    if "$user_id" in query:
        conn.execute(
            query,
            {"user_id": TEST_USER_ID}
        )
    else:
        conn.execute(query)


# =================================================
# DATABASES
# =================================================

DATABASES = {
    "FalkorDB": run_falkordb,
    "CognoDB": run_cognodb,
    "Memgraph": run_memgraph,
    "Kuzu": run_kuzu,
}


# =================================================
# MIXED WORKLOAD
# =================================================

# Instead of running 5 separate workloads,
# each request randomly cycles through all
# benchmark workloads.

WORKLOAD_LIST = list(WORKLOADS.items())


def get_mixed_query(index):
    name, query = WORKLOAD_LIST[
        index % len(WORKLOAD_LIST)
    ]

    return name, query


# =================================================
# SINGLE REQUEST
# =================================================

def execute_request(runner, query):

    start = time.perf_counter()

    try:

        runner(query)

        elapsed_ms = (
            time.perf_counter() - start
        ) * 1000

        return elapsed_ms, False

    except Exception:

        return None, True


# =================================================
# BENCHMARK
# =================================================

def benchmark_database(
    database,
    runner,
    clients,
):

    workload_name = "mixed_workload"

    print(
        f"{database} | "
        f"{workload_name} | "
        f"{clients} clients"
    )

    latencies = []
    errors = 0

    total_runs = (
        RUNS_PER_CLIENT * clients
    )

    total_start = time.perf_counter()

    with ThreadPoolExecutor(
        max_workers=clients
    ) as executor:

        futures = []

        for i in range(total_runs):

            _, query = get_mixed_query(i)

            futures.append(
                executor.submit(
                    execute_request,
                    runner,
                    query,
                )
            )

        for future in as_completed(futures):

            latency, error = future.result()

            if error:
                errors += 1
            else:
                latencies.append(latency)

    total_seconds = (
        time.perf_counter()
        - total_start
    )

    # ---------------------------------------------
    # Complete failure
    # ---------------------------------------------

    if not latencies:

        return {
            "database": database,
            "query": workload_name,
            "clients": clients,
            "runs": total_runs,
            "errors": errors,
            "error_rate": 100.0,
            "p50_ms": None,
            "p95_ms": None,
            "avg_ms": None,
            "throughput_qps": 0,
        }

    # ---------------------------------------------
    # Successful result
    # ---------------------------------------------

    return {
        "database": database,
        "query": workload_name,
        "clients": clients,
        "runs": total_runs,
        "errors": errors,
        "error_rate": (
            errors / total_runs
        ) * 100,

        "p50_ms": statistics.median(
            latencies
        ),

        "p95_ms": pd.Series(
            latencies
        ).quantile(0.95),

        "avg_ms": statistics.mean(
            latencies
        ),

        "throughput_qps": (
            len(latencies)
            / total_seconds
        ),
    }


# =================================================
# MAIN
# =================================================

def main():

    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    results = []

    print()
    print("================================")
    print("MIXED WORKLOAD CONCURRENCY TEST")
    print("================================")
    print(
        f"Clients: {CLIENTS}"
    )
    print(
        f"Runs per client: {RUNS_PER_CLIENT}"
    )
    print()

    for database, runner in DATABASES.items():

        for clients in CLIENTS:

            result = benchmark_database(
                database,
                runner,
                clients,
            )

            results.append(result)

            if result["p50_ms"] is None:

                print(
                    f"  FAILED | "
                    f"Errors={result['errors']}"
                )

            else:

                print(
                    f"  P50={result['p50_ms']:.2f} ms | "
                    f"P95={result['p95_ms']:.2f} ms | "
                    f"Avg={result['avg_ms']:.2f} ms | "
                    f"QPS={result['throughput_qps']:.2f} | "
                    f"Errors={result['errors']}"
                )

            print()

    # =================================================
    # SAVE
    # =================================================

    with open(
        OUTPUT,
        "w",
        newline="",
        encoding="utf-8",
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=[
                "database",
                "query",
                "clients",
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

    print()
    print("================================")
    print("CONCURRENCY BENCHMARK COMPLETE")
    print("================================")
    print(
        f"Saved to: {OUTPUT}"
    )


if __name__ == "__main__":
    main()