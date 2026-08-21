from gqlalchemy import Memgraph

MEMGRAPH_HOST = "3.67.44.89"
MEMGRAPH_PORT = 7687
MEMGRAPH_USERNAME = "23951A1251@iare.ac.in"
MEMGRAPH_PASSWORD = "Qwertyuiop@22"

db = Memgraph(
    host=MEMGRAPH_HOST,
    port=MEMGRAPH_PORT,
    username=MEMGRAPH_USERNAME,
    password=MEMGRAPH_PASSWORD,
    encrypted=True
)

print("Connected to Memgraph!")

print("Checking loaded data...")

node_count = next(
    db.execute_and_fetch(
        "MATCH (n:User) RETURN count(n) AS count"
    )
)["count"]

relationship_count = next(
    db.execute_and_fetch(
        "MATCH ()-[r:FOLLOWS]->() RETURN count(r) AS count"
    )
)["count"]

print(f"Nodes: {node_count}")
print(f"Relationships: {relationship_count}")