import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

driver = GraphDatabase.driver(
    os.getenv("COGNODB_URI"),
    auth=(
        os.getenv("COGNODB_USERNAME"),
        os.getenv("COGNODB_PASSWORD")
    )
)

try:
    with driver.session() as session:

        nodes = session.run(
            "MATCH (n:User) RETURN count(n) AS count"
        ).single()["count"]

        relationships = session.run(
            "MATCH ()-[r:FOLLOWS]->() RETURN count(r) AS count"
        ).single()["count"]

    print(f"Nodes: {nodes:,}")
    print(f"Relationships: {relationships:,}")

finally:
    driver.close()