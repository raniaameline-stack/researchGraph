
import csv
from pathlib import Path

from app.database.connection import (
    driver,
    NEO4J_DATABASE,
    close_connection
)

DATA_DIR = Path(__file__).resolve().parent / "data" / "raw"
BATCH_SIZE = 500


def read_csv(filename):
    path = DATA_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Fichier introuvable: {path}")

    with open(
        path,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        return list(csv.DictReader(file))


def import_nodes(filename, query, label):

    rows = read_csv(filename)
    total = 0

    with driver.session(database=NEO4J_DATABASE) as session:

        for start in range(0, len(rows), BATCH_SIZE):

            batch = rows[start:start + BATCH_SIZE]

            result = session.run(query, rows=batch)
            summary = result.consume()

            total += summary.counters.nodes_created

    print(f"{label}: {len(rows)} lignes traitees.")
    print(f"  Nouveaux noeuds: {total}")


def import_relationships(filename, query, label):

    rows = read_csv(filename)
    total = 0

    with driver.session(database=NEO4J_DATABASE) as session:

        for start in range(0, len(rows), BATCH_SIZE):

            batch = rows[start:start + BATCH_SIZE]

            result = session.run(query, rows=batch)
            summary = result.consume()

            total += summary.counters.relationships_created

    print(f"{label}: {len(rows)} lignes traitees.")
    print(f"  Nouvelles relations: {total}")


def create_constraints():

    queries = [
        """
        CREATE CONSTRAINT chercheur_id_unique IF NOT EXISTS
        FOR (c:Chercheur)
        REQUIRE c.id IS UNIQUE
        """,
        """
        CREATE CONSTRAINT publication_id_unique IF NOT EXISTS
        FOR (p:Publication)
        REQUIRE p.id IS UNIQUE
        """,
        """
        CREATE CONSTRAINT institution_id_unique IF NOT EXISTS
        FOR (i:Institution)
        REQUIRE i.id IS UNIQUE
        """,
        """
        CREATE CONSTRAINT thematique_id_unique IF NOT EXISTS
        FOR (t:Thematique)
        REQUIRE t.id IS UNIQUE
        """
    ]

    with driver.session(database=NEO4J_DATABASE) as session:

        for query in queries:
            session.run(query).consume()

    print("Contraintes d'unicite: OK")


def main():

    if not NEO4J_DATABASE:
        raise ValueError(
            "NEO4J_DATABASE n'est pas configure dans .env"
        )

    print("=" * 55)
    print("          RESEARCHGRAPH - IMPORTATION")
    print("=" * 55)

    try:

        driver.verify_connectivity()

        print("Connexion Neo4j: OK")
        print(f"Base utilisee: {NEO4J_DATABASE}\n")

        # 1. Contraintes d'unicite

        create_constraints()

        # 2. Chercheurs

        import_nodes(
            "researchers.csv",
            """
            UNWIND $rows AS row

            MERGE (c:Chercheur {id: row.id})

            SET c.name = row.name,
                c.id_source = row.id_source
            """,
            "Chercheurs"
        )

        # 3. Publications

        import_nodes(
            "publications.csv",
            """
            UNWIND $rows AS row

            MERGE (p:Publication {id: row.id})

            SET p.title = row.title,
                p.publication_year =
                    CASE
                        WHEN row.publication_year = ''
                        THEN null
                        ELSE toInteger(row.publication_year)
                    END,
                p.doi = row.doi,
                p.cited_by_count = toInteger(row.cited_by_count)
            """,
            "Publications"
        )

        # 4. Institutions

        import_nodes(
            "institutions.csv",
            """
            UNWIND $rows AS row

            MERGE (i:Institution {id: row.id})

            SET i.name = row.name,
                i.country_code = row.country_code
            """,
            "Institutions"
        )

        # 5. Thematiques

        import_nodes(
            "topics.csv",
            """
            UNWIND $rows AS row

            MERGE (t:Thematique {id: row.id})

            SET t.name = row.name,
                t.subfield = row.subfield,
                t.field = row.field
            """,
            "Thematiques"
        )

        print("\n========== RELATIONS ==========\n")

        # 6. Chercheur - Publication

        import_relationships(
            "authorships.csv",
            """
            UNWIND $rows AS row

            MATCH (c:Chercheur {id: row.researcher_id})
            MATCH (p:Publication {id: row.publication_id})

            MERGE (c)-[:A_ECRIT]->(p)
            """,
            "Relations A_ECRIT"
        )

        # 7. Chercheur - Institution

        import_relationships(
            "affiliations.csv",
            """
            UNWIND $rows AS row

            MATCH (c:Chercheur {id: row.researcher_id})
            MATCH (i:Institution {id: row.institution_id})

            MERGE (c)-[:AFFILIE_A]->(i)
            """,
            "Relations AFFILIE_A"
        )

        # 8. Publication - Thematique

        import_relationships(
            "publication_topics.csv",
            """
            UNWIND $rows AS row

            MATCH (p:Publication {id: row.publication_id})
            MATCH (t:Thematique {id: row.topic_id})

            MERGE (p)-[:TRAITE]->(t)
            """,
            "Relations TRAITE"
        )

        print("\n========== VERIFICATION ==========\n")

        with driver.session(database=NEO4J_DATABASE) as session:

            result = session.run("""
                MATCH (c:Chercheur)
                WITH count(c) AS chercheurs

                MATCH (p:Publication)
                WITH chercheurs, count(p) AS publications

                MATCH (i:Institution)
                WITH chercheurs, publications, count(i) AS institutions

                MATCH (t:Thematique)
                RETURN chercheurs, publications,
                       institutions, count(t) AS thematiques
            """)

            record = result.single()

            print(f"Chercheurs   : {record['chercheurs']}")
            print(f"Publications : {record['publications']}")
            print(f"Institutions : {record['institutions']}")
            print(f"Thematiques  : {record['thematiques']}")

        print("\n" + "=" * 55)
        print("IMPORTATION TERMINEE !")
        print("=" * 55)

    finally:
        close_connection()


if __name__ == "__main__":
    main()
