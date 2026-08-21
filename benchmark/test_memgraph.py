from gqlalchemy import Memgraph

MEMGRAPH_HOST = "18.156.155.20"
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

node_result = db.execute_and_fetch(
    "MATCH (n:User) RETURN count(n) AS count"
)

relationship_result = db.execute_and_fetch(
    "MATCH ()-[r:FOLLOWS]->() RETURN count(r) AS count"
)

print("Nodes:", next(node_result)["count"])
print("Relationships:", next(relationship_result)["count"])
db.execute("CREATE INDEX ON :User(id)")
print("Index created")