import os
from dotenv import load_dotenv
from falkordb import FalkorDB

load_dotenv()

HOST = os.getenv("FALKORDB_HOST")
PORT = int(os.getenv("FALKORDB_PORT", "56910"))
USERNAME = os.getenv("FALKORDB_USERNAME")
PASSWORD = os.getenv("FALKORDB_PASSWORD")

try:
    db = FalkorDB(
        host=HOST,
        port=PORT,
        username=USERNAME,
        password=PASSWORD,
        ssl=False
    )

    print("✅ FalkorDB connection successful!")

    print("PING:", db.connection.ping())

except Exception as e:
    print("❌ FalkorDB connection failed:")
    print(e)