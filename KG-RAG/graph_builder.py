
import os
import sys
import json
import certifi

from pathlib import Path
from dotenv import load_dotenv
from langchain_neo4j import Neo4jGraph
from neo4j import TrustCustomCAs

sys.stdout.reconfigure(encoding="utf-8")

# --------------------------------------------------
# 1. Load configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).parent

load_dotenv(
    dotenv_path=BASE_DIR / ".env",
    override=True
)

INPUT_FILE = BASE_DIR / "data" / "cleaned_schemes.json"

# --------------------------------------------------
# 2. Connect to Neo4j
# --------------------------------------------------

graph = Neo4jGraph(
    url=os.environ["NEO4J_URI"].strip().replace(
        "neo4j+s://", "neo4j://", 1
    ),
    username=os.environ["NEO4J_USERNAME"],
    password=os.environ["NEO4J_PASSWORD"],
    database=os.environ["NEO4J_DATABASE"],
    driver_config={
        "encrypted": True,
        "trusted_certificates": TrustCustomCAs(
            certifi.where()
        ),
        "connection_timeout": 30
    }
)

print("Neo4j Graph connected successfully!")

# --------------------------------------------------
# 3. Create uniqueness constraints
# --------------------------------------------------

def create_constraints():

    labels = [
        "Scheme",
        "Department",
        "Beneficiary",
        "BenefitType",
        "Sponsor",
        "Crop",
        "District",
        "BeneficiaryGroup",
        "ApplicationAuthority",
        "Eligibility"
    ]

    for label in labels:

        graph.query(f"""
            CREATE CONSTRAINT {label.lower()}_id_unique
            IF NOT EXISTS
            FOR (n:{label})
            REQUIRE n.id IS UNIQUE
        """)

    print("Uniqueness constraints created.")

# --------------------------------------------------
# 4. Create Scheme node
# --------------------------------------------------

def create_scheme(scheme):

    scheme_id = scheme["source_url"]

    properties = {
        key: value
        for key, value in scheme.items()
        if value is not None
    }

    graph.query("""
        MERGE (s:Scheme {id: $id})
        SET s += $properties
        SET s.name = $name
    """, params={
        "id": scheme_id,
        "name": scheme.get("scheme_name") or scheme.get("title"),
        "properties": properties
    })

# --------------------------------------------------
# 5. Create entity nodes and relationships
# --------------------------------------------------

def create_relationship(
    scheme_id,
    label,
    relationship,
    value
):

    if not value:
        return

    value = " ".join(str(value).split())

    if not value:
        return

    entity_id = value.casefold()

    graph.query(f"""
        MATCH (s:Scheme {{id: $scheme_id}})

        MERGE (n:{label} {{id: $entity_id}})
        SET n.name = $value

        MERGE (s)-[:{relationship}]->(n)

    """, params={
        "scheme_id": scheme_id,
        "entity_id": entity_id,
        "value": value
    })

# --------------------------------------------------
# 6. Build Knowledge Graph
# --------------------------------------------------

def build_graph():

    if not INPUT_FILE.exists():

        raise FileNotFoundError(
            f"Input file not found: {INPUT_FILE}"
        )

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        schemes = json.load(file)

    print(f"\nTotal schemes loaded: {len(schemes)}")

    create_constraints()

    for index, scheme in enumerate(schemes, start=1):

        scheme_id = scheme["source_url"]

        # Create main Scheme node
        create_scheme(scheme)

        # Create Department relationship
        create_relationship(
            scheme_id,
            "Department",
            "LISTED_UNDER",
            scheme.get("department")
        )

        # Create Beneficiary relationship
        create_relationship(
            scheme_id,
            "Beneficiary",
            "BENEFITS",
            scheme.get("beneficiary")
        )

        # Create BenefitType relationship
        create_relationship(
            scheme_id,
            "BenefitType",
            "HAS_BENEFIT",
            scheme.get("benefit_type")
        )

        # Create Sponsor relationship
        create_relationship(
            scheme_id,
            "Sponsor",
            "SPONSORED_BY",
            scheme.get("sponsored_by")
        )

        print(
            f"[{index}/{len(schemes)}] Imported: "
            f"{scheme.get('scheme_name') or scheme.get('title')}"
        )

    graph.refresh_schema()

    print("\nKnowledge Graph created successfully!")

    # Display database statistics

    nodes = graph.query("""
        MATCH (n)
        RETURN count(n) AS total
    """)

    relationships = graph.query("""
        MATCH ()-[r]->()
        RETURN count(r) AS total
    """)

    scheme_count = graph.query("""
        MATCH (s:Scheme)
        RETURN count(s) AS total
    """)

    print("\n========== GRAPH SUMMARY ==========")

    print("Total Nodes:", nodes[0]["total"])

    print(
        "Total Relationships:",
        relationships[0]["total"]
    )

    print(
        "Total Schemes:",
        scheme_count[0]["total"]
    )

    print("\n========== GRAPH SCHEMA ==========")

    print(graph.schema)

# --------------------------------------------------
# 7. Execute the program
# --------------------------------------------------

if __name__ == "__main__":

    build_graph()
