WARMUP_RUNS = 5
MEASURED_RUNS = 100

QUERIES = {
    "point_lookup": """
        MATCH (n:User {id: $user_id})
        RETURN n.id AS id
    """,

    "one_hop": """
        MATCH (n:User {id: $user_id})-[:FOLLOWS]->(m)
        RETURN m.id AS id
        LIMIT 20
    """,

    "two_hop": """
        MATCH (n:User {id: $user_id})
              -[:FOLLOWS]->()
              -[:FOLLOWS]->(m)
        RETURN DISTINCT m.id AS id
        LIMIT 20
    """,
    "three_hop": """
    MATCH (n:User {id: $user_id})
          -[:FOLLOWS]->()
          -[:FOLLOWS]->()
          -[:FOLLOWS]->(m)
    RETURN DISTINCT m.id AS id
    LIMIT 20
""",

    "count_relationships": """
        MATCH ()-[r:FOLLOWS]->()
        RETURN count(r) AS relationship_count
    """,
}
