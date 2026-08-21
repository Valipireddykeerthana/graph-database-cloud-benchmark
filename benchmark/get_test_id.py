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
        record = session.run(
            "MATCH (n:User) RETURN n.id AS id LIMIT 1"
        ).single()

        print("Test user ID:", record["id"])

finally:
    driver.close()