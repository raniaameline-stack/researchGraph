
import csv
import os

BASE = "data/raw"

FILES = {
    "researchers": "researchers.csv",
    "publications": "publications.csv",
    "institutions": "institutions.csv",
    "topics": "topics.csv"
}


def load(filename):
    with open(
        os.path.join(BASE, filename),
        encoding="utf-8-sig",
        newline=""
    ) as f:
        return list(csv.DictReader(f))


def validate_entities(name, filename):
    rows = load(filename)
    ids = [r["id"] for r in rows]

    empty = sum(not value.strip() for value in ids)
    duplicates = len(ids) - len(set(ids))

    print(f"\n{name}")
    print("Rows:", len(rows))
    print("Empty IDs:", empty)
    print("Duplicate IDs:", duplicates)

    return set(ids), empty == 0 and duplicates == 0


def validate_relations(filename, col1, col2, ids1, ids2):
    rows = load(filename)

    missing = sum(
        r[col1] not in ids1 or r[col2] not in ids2
        for r in rows
    )

    pairs = [(r[col1], r[col2]) for r in rows]
    duplicates = len(pairs) - len(set(pairs))

    print(f"\n{filename}")
    print("Rows:", len(rows))
    print("Invalid references:", missing)
    print("Duplicate relations:", duplicates)

    return missing == 0 and duplicates == 0


def validate_authorship_coverage():
    publications = load("publications.csv")
    authorships = load("authorships.csv")

    linked_ids = {
        row["publication_id"]
        for row in authorships
    }

    missing = [
        row for row in publications
        if row["id"] not in linked_ids
    ]

    print("\n===== AUTHORSHIP COVERAGE =====")
    print("Total publications:", len(publications))
    print("Publications with authors:",
          len(publications) - len(missing))
    print("Publications without authors:", len(missing))

    for publication in missing:
        print(
            "Missing:",
            publication["id"],
            "|",
            publication["title"]
        )

    return len(missing) == 0


def main():
    print("===== ENTITY VALIDATION =====")

    ids = {}
    success = True

    for name, filename in FILES.items():
        ids[name], valid = validate_entities(name, filename)
        success = success and valid

    print("\n===== RELATION VALIDATION =====")

    relations = [
        ("authorships.csv", "researcher_id",
         "publication_id", "researchers", "publications"),

        ("affiliations.csv", "researcher_id",
         "institution_id", "researchers", "institutions"),

        ("publication_topics.csv", "publication_id",
         "topic_id", "publications", "topics")
    ]

    for filename, c1, c2, e1, e2 in relations:
        valid = validate_relations(
            filename, c1, c2, ids[e1], ids[e2]
        )
        success = success and valid

    coverage_valid = validate_authorship_coverage()
    success = success and coverage_valid

    print("\n===== FINAL RESULT =====")
    print(
        "DATASET VALID"
        if success
        else "DATASET NEEDS CORRECTION"
    )


if __name__ == "__main__":
    main()
