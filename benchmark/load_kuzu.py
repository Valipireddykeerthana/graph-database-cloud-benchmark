import kuzu
from pathlib import Path


DB_PATH = Path("../data/kuzu_db").resolve()
USERS_FILE = Path("../data/processed/kuzu_users.csv").resolve()
EDGES_FILE = Path("../data/processed/kuzu_edges.csv").resolve()


def main():

    print("Creating Kùzu database...")
    print(f"Database: {DB_PATH}")
    print()

    db = kuzu.Database(str(DB_PATH))
    conn = kuzu.Connection(db)

    # -----------------------------
    # Create schema
    # -----------------------------

    print("Creating schema...")

    conn.execute("""
        CREATE NODE TABLE User(
            id INT64,
            PRIMARY KEY(id)
        )
    """)

    conn.execute("""
        CREATE REL TABLE FOLLOWS(
            FROM User TO User
        )
    """)

    print("Schema created.")
    print()

    # -----------------------------
    # Bulk load Users
    # -----------------------------

    print("Loading 75,879 users...")

    conn.execute(
        f"""
        COPY User
        FROM '{USERS_FILE.as_posix()}'
        (header=true, delimiter=',')
        """
    )

    print("Users loaded successfully.")
    print()

    # -----------------------------
    # Bulk load relationships
    # -----------------------------

    print("Loading 508,837 relationships...")
    print("This should be much faster than individual CREATE queries.")

    conn.execute(
        f"""
        COPY FOLLOWS
        FROM '{EDGES_FILE.as_posix()}'
        (header=true, delimiter=',')
        """
    )

    print("Relationships loaded successfully.")
    print()

    # -----------------------------
    # Verify
    # -----------------------------

    result = conn.execute(
        "MATCH (u:User) RETURN count(u)"
    )

    print("User count:", result.get_next())

    result = conn.execute(
        "MATCH ()-[r:FOLLOWS]->() RETURN count(r)"
    )

    print("Relationship count:", result.get_next())

    print()
    print("================================")
    print("✅ Kùzu dataset loading complete!")
    print("================================")


if __name__ == "__main__":
    main()