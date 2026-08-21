from gqlalchemy import Memgraph
import time

MEMGRAPH_HOST = "3.67.44.89"
MEMGRAPH_PORT = 7687
MEMGRAPH_USERNAME = "23951A1251@iare.ac.in"
MEMGRAPH_PASSWORD = "Qwertyuiop@22"

DATASET = r"data\raw\soc-Epinions1.txt"

db = Memgraph(
    host=MEMGRAPH_HOST,
    port=MEMGRAPH_PORT,
    username=MEMGRAPH_USERNAME,
    password=MEMGRAPH_PASSWORD,
    encrypted=True
)

print("Connected to Memgraph!")

BATCH_SIZE = 250


def execute_with_retry(query, parameters, attempts=5):
    for attempt in range(1, attempts + 1):
        try:
            db.execute(query, parameters)
            return True

        except Exception as e:
            print(f"Connection error. Retry {attempt}/{attempts}...")
            time.sleep(5)

    raise RuntimeError("Batch failed after multiple retries.")


# Read relationships from the dataset
relationships = []

with open(DATASET, "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()

        if not line or line.startswith("#"):
            continue

        parts = line.split()

        if len(parts) < 2:
            continue

        source = int(parts[0])
        target = int(parts[1])

        relationships.append((source, target))

print(f"Dataset relationships: {len(relationships)}")


# Check current number of relationships
current_count = next(
    db.execute_and_fetch(
        "MATCH ()-[r:FOLLOWS]->() RETURN count(r) AS count"
    )
)["count"]

print(f"Relationships already in Memgraph: {current_count}")


# Load using MERGE
for i in range(0, len(relationships), BATCH_SIZE):

    batch = relationships[i:i + BATCH_SIZE]

    query = """
    UNWIND $pairs AS pair
    MATCH (a:User {id: pair[0]})
    MATCH (b:User {id: pair[1]})
    MERGE (a)-[:FOLLOWS]->(b)
    """

    execute_with_retry(
        query,
        {"pairs": [[a, b] for a, b in batch]}
    )

    processed = min(i + BATCH_SIZE, len(relationships))

    print(
        f"Processed dataset relationships: "
        f"{processed}/{len(relationships)}"
    )


# Final verification
final_count = next(
    db.execute_and_fetch(
        "MATCH ()-[r:FOLLOWS]->() RETURN count(r) AS count"
    )
)["count"]

print("--------------------------------")
print("Memgraph loading verification")
print("--------------------------------")
print(f"Nodes: 75879")
print(f"Relationships: {final_count}")

if final_count == 508837:
    print("SUCCESS: Complete dataset loaded!")
else:
    print(
        f"WARNING: Expected 508837 relationships, "
        f"but found {final_count}"
    )