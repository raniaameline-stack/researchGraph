import requests

ids = ["W4212863985", "W1491541693"]

for work_id in ids:
    url = f"https://api.openalex.org/works/{work_id}"
    response = requests.get(url, timeout=30)
    response.raise_for_status()

    work = response.json()

    print("\n==========================")
    print("ID:", work.get("id"))
    print("Title:", work.get("title"))
    print("Year:", work.get("publication_year"))
    print("DOI:", work.get("doi"))
    print("Type:", work.get("type"))

    print("Authors:")
    for item in work.get("authorships", []):
        author = item.get("author") or {}
        print(
            author.get("display_name"),
            "|",
            author.get("id")
        )