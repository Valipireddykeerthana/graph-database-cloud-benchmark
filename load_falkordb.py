import os
from pathlib import Path
from dotenv import load_dotenv
from falkordb import FalkorDB

load_dotenv()

HOST = os.getenv("FALKORDB_HOST")
PORT = int(os.getenv("FALKORDB_PORT", "56910"))
USERNAME = os.getenv("FALKORDB_USERNAME")
PASSWORD = os.getenv("FALKORDB_PASSWORD")

INPUT = Path("data/raw/soc-Epinions1.txt")

db = FalkorDB(
    host=HOST,
    port=PORT,
    username=USERNAME,
    password=PASSWORD,
    ssl=False
)

graph = db.select_graph("epinions")

# Check existing edges
result = graph.query(
    "MATCH ()-[r:FOLLOWS]->() RETURN count(r)"
).result_set

existing_edges = int(result[0][0])

print(f"Existing edges: {existing_edges}")
print(f"Total edges: 508837")
print(f"Remaining: {508837 - existing_edges}")

if existing_edges >= 508837:
    print("✅ All edges are already loaded.")
    raise SystemExit

BATCH_SIZE = 5000
edges = []
processed = 0

print("Loading remaining edges...")

with INPUT.open("r", encoding="utf-8") as f:

    for line in f:
        line = line.strip()

        if not line or line.startswith("#"):
            continue

        parts = line.split()

        if len(parts) != 2:
            continue

        # Skip edges already loaded
        if processed < existing_edges:
            processed += 1
            continue

        src, dst = map(int, parts)
        edges.append([src, dst])
        processed += 1

        if len(edges) == BATCH_SIZE:
            graph.query(
                """
                UNWIND $edges AS e
                MATCH (a:User {id: e[0]})
                MATCH (b:User {id: e[1]})
                CREATE (a)-[:FOLLOWS]->(b)
                """,
                params={"edges": edges}
            )

            print(
                f"Loaded: {processed}/{508837}",
                flush=True
            )

            edges.clear()

if edges:
    graph.query(
        """
        UNWIND $edges AS e
        MATCH (a:User {id: e[0]})
        MATCH (b:User {id: e[1]})
        CREATE (a)-[:FOLLOWS]->(b)
        """,
        params={"edges": edges}
    )

print("✅ Remaining edges loaded!")

result = graph.query(
    "MATCH ()-[r:FOLLOWS]->() RETURN count(r)"
).result_set

print("Final edges:", result)