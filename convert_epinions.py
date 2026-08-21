from pathlib import Path

INPUT = Path("data/raw/soc-Epinions1.txt")
OUTPUT = Path("data/raw/epinions_falkordb.cypher")

NUM_NODES = 75879
BATCH_SIZE = 1000

with INPUT.open("r", encoding="utf-8") as f, \
     OUTPUT.open("w", encoding="utf-8") as out:

    # Create nodes
    out.write("// Create all Epinions users\n")
    out.write(
        f"UNWIND range(0, {NUM_NODES - 1}) AS id "
        "CREATE (:User {id: id});\n"
    )

    edges = []

    for line in f:
        line = line.strip()

        if not line or line.startswith("#"):
            continue

        parts = line.split()

        if len(parts) != 2:
            continue

        src, dst = parts
        edges.append(f"[{src},{dst}]")

        if len(edges) == BATCH_SIZE:
            out.write(
                "UNWIND [" + ",".join(edges) + "] AS e\n"
                "MATCH (a:User {id:e[0]})\n"
                "MATCH (b:User {id:e[1]})\n"
                "CREATE (a)-[:FOLLOWS]->(b);\n"
            )
            edges.clear()

    if edges:
        out.write(
            "UNWIND [" + ",".join(edges) + "] AS e\n"
            "MATCH (a:User {id:e[0]})\n"
            "MATCH (b:User {id:e[1]})\n"
            "CREATE (a)-[:FOLLOWS]->(b);\n"
        )

print(f"Created: {OUTPUT}")