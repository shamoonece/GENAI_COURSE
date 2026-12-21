
import os
import certifi

from pathlib import Path
from dotenv import load_dotenv
from neo4j import GraphDatabase, TrustCustomCAs

load_dotenv(
    dotenv_path=Path(__file__).parent / ".env",
    override=True
)

URI = os.environ["NEO4J_URI"].strip()
USERNAME = os.environ["NEO4J_USERNAME"]
PASSWORD = os.environ["NEO4J_PASSWORD"]

URI = URI.replace("neo4j+s://", "neo4j://", 1)

print("Connecting to:", URI)
print("Username:", USERNAME)

try:
    with GraphDatabase.driver(
        URI,
        auth=(USERNAME, PASSWORD),
        encrypted=True,
        trusted_certificates=TrustCustomCAs(
            certifi.where()
        ),
        connection_timeout=30
    ) as driver:

        driver.verify_connectivity()

        print("\nNeo4j connection successful!")

        # Automatically select the default database
        with driver.session() as session:

            result = session.run(
                "RETURN 'Database is ready' AS message"
            )

            print(result.single()["message"])

            summary = result.consume()
            print("Connected Database:", summary.database)

            result = session.run("""
                MATCH (n)
                RETURN count(n) AS total_nodes
            """)

            print(
                "Existing nodes:",
                result.single()["total_nodes"]
            )

except Exception as error:

    print("\nConnection failed!")
    print("Error Type:", type(error).__name__)
    print("Error Details:", str(error))
