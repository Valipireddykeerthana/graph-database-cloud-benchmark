import csv
import os
import time

from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

URI = os.getenv("COGNODB_URI")
USERNAME = os.getenv("COGNODB_USERNAME")
PASSWORD = os.getenv("COGNODB_PASSWORD")

CSV_FILE = "data/processed/edges.csv"
BATCH_SIZE = 500


def main():
    driver = GraphDatabase.driver(
        URI,
        auth=(USERNAME, PASSWORD)
    )

    start = time.perf_counter()

    try:
        driver.verify_connectivity()
        print("✅ Connected to CognoDB")

        # Start clean
        with driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n").consume()

        print("🧹 Database cleared")

        # Load nodes
        nodes = set()

        with open(CSV_FILE, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            for row in reader:
                nodes.add(row["source"])
                nodes.add(row["target"])

        node_list = [{"id": node_id} for node_id in nodes]

        with driver.session() as session:
            for i in range(0, len(node_list), BATCH_SIZE):
                batch = node_list[i:i + BATCH_SIZE]

                session.run(
                    """
                    UNWIND $nodes AS n
                    CREATE (:User {id: n.id})
                    """,
                    nodes=batch
                ).consume()

                print(
                    f"Nodes loaded: "
                    f"{min(i + BATCH_SIZE, len(node_list)):,}/{len(node_list):,}"
                )

        # Load relationships
        with open(CSV_FILE, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            batch = []
            relationship_count = 0

            with driver.session() as session:
                for row in reader:
                    batch.append({
                        "source": row["source"],
                        "target": row["target"]
                    })

                    if len(batch) == BATCH_SIZE:
                        session.run(
                            """
                            UNWIND $rows AS r
                            MATCH (a:User {id: r.source})
                            MATCH (b:User {id: r.target})
                            CREATE (a)-[:FOLLOWS]->(b)
                            """,
                            rows=batch
                        ).consume()

                        relationship_count += len(batch)
                        batch.clear()

                        print(
                            f"Relationships loaded: "
                            f"{relationship_count:,}"
                        )

                if batch:
                    session.run(
                        """
                        UNWIND $rows AS r
                        MATCH (a:User {id: r.source})
                        MATCH (b:User {id: r.target})
                        CREATE (a)-[:FOLLOWS]->(b)
                        """,
                        rows=batch
                    ).consume()

                    relationship_count += len(batch)

        elapsed = time.perf_counter() - start

        print("\n✅ LOAD COMPLETE")
        print(f"Relationships processed: {relationship_count:,}")
        print(f"Total time: {elapsed:.2f} seconds")
        print(f"Relationships/sec: {relationship_count / elapsed:.2f}")

    finally:
        driver.close()


if __name__ == "__main__":
    main()