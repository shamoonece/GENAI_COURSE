import os
import socket

from pathlib import Path
from urllib.parse import urlparse
from dotenv import load_dotenv
from neo4j import GraphDatabase

# Load environment variables
load_dotenv(
    Path(__file__).resolve().parent / ".env",
    override=True
)

uri = os.environ["NEO4J_URI"]
username = os.environ["NEO4J_USERNAME"]
password = os.environ["NEO4J_PASSWORD"]
database = os.environ["NEO4J_DATABASE"]

hostname = urlparse(uri).hostname

print(f"URI: {uri}")
print(f"Username: {username}")
print(f"Database: {database}")

try:

    # Test DNS resolution
    print("\nTesting DNS resolution...")

    ip_address = socket.gethostbyname(hostname)

    print(f"DNS resolution successful: {ip_address}")

    # Test Neo4j connection
    print("\nConnecting to Neo4j...")

    with GraphDatabase.driver(
        uri,
        auth=(username, password)
    ) as driver:

        driver.verify_connectivity()

        print("Neo4j connection successful!")

        with driver.session(database=database) as session:

            result = session.run(
                "MATCH (n) RETURN count(n) AS total"
            )

            print(
                f"Existing nodes: "
                f"{result.single()['total']}"
            )

            print("Database is ready.")

except Exception as error:

    print(f"Error Type: {type(error).__name__}")
    print(f"Error Details: {error}")
