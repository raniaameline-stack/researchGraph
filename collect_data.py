
import csv
import os
import time
import re
import unicodedata
import requests

from datetime import datetime, timezone

BASE_URL = "https://api.openalex.org"
SEARCH_TERM = "machine learning"

MIN_PUBLICATIONS = 100
MIN_RESEARCHERS = 80
MIN_TOPICS = 30

MAX_PAGES = 10
PER_PAGE = 100

OUTPUT_DIR = "data/raw"


def get_id(url):
    """Extract the OpenAlex ID from its URL."""

    if not url:
        return None

    return url.rstrip("/").split("/")[-1]


def get_author_id(author):
    """
    Get OpenAlex author ID.
    If unavailable, generate a fallback ID from the author's name.
    """

    openalex_id = get_id(author.get("id"))

    if openalex_id:
        return f"openalex:{openalex_id}"

    name = author.get("display_name") or "Unknown"

    normalized = unicodedata.normalize("NFKD", name)
    normalized = normalized.encode("ascii", "ignore").decode("ascii")
    normalized = normalized.lower()

    normalized = re.sub(
        r"[^a-z0-9]+",
        "-",
        normalized
    ).strip("-")

    return f"fallback:{normalized or 'unknown'}"


def fetch_works():

    works = {}
    researchers = {}
    institutions = {}
    topics = {}

    authorships = set()
    affiliations = set()
    publication_topics = set()

    for page in range(1, MAX_PAGES + 1):

        print(f"\nFetching page {page}...")

        params = {
            "search": SEARCH_TERM,
            "sort": "cited_by_count:desc",
            "per_page": PER_PAGE,
            "page": page
        }

        response = requests.get(
            f"{BASE_URL}/works",
            params=params,
            timeout=60
        )

        response.raise_for_status()

        results = response.json().get("results", [])

        if not results:
            break

        for work in results:

            work_id = get_id(work.get("id"))
            title = work.get("title")

            if not work_id or not title:
                continue

            # Publications

            works[work_id] = {
                "id": work_id,
                "title": title,
                "publication_year": work.get("publication_year"),
                "doi": work.get("doi") or "",
                "cited_by_count": work.get("cited_by_count", 0)
            }

            # Researchers and institutions

            for authorship in work.get("authorships", []):

                author = authorship.get("author") or {}

                if not author.get("display_name"):
                    continue

                author_id = get_author_id(author)

                researchers[author_id] = {
                    "id": author_id,
                    "name": author.get("display_name"),
                    "id_source": (
                        "OpenAlex"
                        if get_id(author.get("id"))
                        else "Fallback"
                    )
                }

                authorships.add((author_id, work_id))

                # Institutions

                for inst in authorship.get("institutions", []):

                    inst_id = get_id(inst.get("id"))

                    if not inst_id:
                        continue

                    institutions[inst_id] = {
                        "id": inst_id,
                        "name": inst.get("display_name") or "Unknown",
                        "country_code": inst.get("country_code") or ""
                    }

                    affiliations.add((author_id, inst_id))

            # Research topics

            for topic in work.get("topics", []):

                topic_id = get_id(topic.get("id"))

                if not topic_id:
                    continue

                topics[topic_id] = {
                    "id": topic_id,
                    "name": topic.get("display_name") or "Unknown",
                    "subfield": (
                        (topic.get("subfield") or {}).get(
                            "display_name", ""
                        )
                    ),
                    "field": (
                        (topic.get("field") or {}).get(
                            "display_name", ""
                        )
                    )
                }

                publication_topics.add((work_id, topic_id))

        print(
            f"Publications: {len(works)} | "
            f"Researchers: {len(researchers)} | "
            f"Topics: {len(topics)}"
        )

        if (
            len(works) >= MIN_PUBLICATIONS
            and len(researchers) >= MIN_RESEARCHERS
            and len(topics) >= MIN_TOPICS
        ):
            break

        time.sleep(0.3)

    return (
        works,
        researchers,
        institutions,
        topics,
        authorships,
        affiliations,
        publication_topics
    )


def save_csv(filename, data, fields):

    path = os.path.join(OUTPUT_DIR, filename)

    with open(
        path,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields
        )

        writer.writeheader()
        writer.writerows(data)

    print(f"Saved: {path} ({len(data)} rows)")


def export_data(data):

    (
        works,
        researchers,
        institutions,
        topics,
        authorships,
        affiliations,
        publication_topics
    ) = data

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    save_csv(
        "researchers.csv",
        list(researchers.values()),
        ["id", "name", "id_source"]
    )

    save_csv(
        "publications.csv",
        list(works.values()),
        [
            "id",
            "title",
            "publication_year",
            "doi",
            "cited_by_count"
        ]
    )

    save_csv(
        "institutions.csv",
        list(institutions.values()),
        ["id", "name", "country_code"]
    )

    save_csv(
        "topics.csv",
        list(topics.values()),
        ["id", "name", "subfield", "field"]
    )

    save_csv(
        "authorships.csv",
        [
            {
                "researcher_id": author_id,
                "publication_id": work_id
            }
            for author_id, work_id in sorted(authorships)
        ],
        ["researcher_id", "publication_id"]
    )

    save_csv(
        "affiliations.csv",
        [
            {
                "researcher_id": author_id,
                "institution_id": inst_id
            }
            for author_id, inst_id in sorted(affiliations)
        ],
        ["researcher_id", "institution_id"]
    )

    save_csv(
        "publication_topics.csv",
        [
            {
                "publication_id": work_id,
                "topic_id": topic_id
            }
            for work_id, topic_id in sorted(publication_topics)
        ],
        ["publication_id", "topic_id"]
    )


def main():

    print("=" * 50)
    print("       ResearchGraph - Data Collection")
    print("=" * 50)

    try:

        data = fetch_works()

        export_data(data)

    except requests.RequestException as error:

        print(f"\nAPI Error: {error}")
        return

    works, researchers, institutions, topics = data[:4]

    print("\n========== FINAL STATISTICS ==========")

    print(f"Publications : {len(works)}")
    print(f"Researchers  : {len(researchers)}")
    print(f"Institutions : {len(institutions)}")
    print(f"Topics       : {len(topics)}")

    print("\n========== VALIDATION ==========")

    checks = {
        "Publications >= 100": (
            len(works) >= MIN_PUBLICATIONS
        ),
        "Researchers >= 80": (
            len(researchers) >= MIN_RESEARCHERS
        ),
        "Topics >= 30": (
            len(topics) >= MIN_TOPICS
        )
    }

    for name, passed in checks.items():

        print(
            f"{name}: "
            f"{'OK' if passed else 'NOT REACHED'}"
        )

    with open(
        os.path.join(OUTPUT_DIR, "source_info.txt"),
        "w",
        encoding="utf-8"
    ) as file:

        file.write("Source: OpenAlex API\n")
        file.write(f"Search: {SEARCH_TERM}\n")

        file.write(
            "Collection date: "
            + datetime.now(timezone.utc).isoformat()
            + "\n"
        )

    if all(checks.values()):

        print("\nDataset meets all minimum requirements!")

    else:

        print("\nWARNING: Dataset minimums not reached.")
        print("More collection or a broader search is needed.")


if __name__ == "__main__":
    main()
