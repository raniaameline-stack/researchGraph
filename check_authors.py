import requests

ids = [
    "A5052891951",
    "A5088169017",
    "A5045639197",
    "A5055089084",
    "A5054578483"
]

for author_id in ids:
    url = f"https://api.openalex.org/authors/{author_id}"
    response = requests.get(url, timeout=30)
    response.raise_for_status()

    data = response.json()

    print("\n--------------------------")
    print("ID:", author_id)
    print("Name:", data.get("display_name"))
    print("ORCID:", data.get("orcid"))
    print("Works:", data.get("works_count"))

    institutions = data.get("last_known_institutions") or []

    print(
        "Institutions:",
        [i.get("display_name") for i in institutions]
    )