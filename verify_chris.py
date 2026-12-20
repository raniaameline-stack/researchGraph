import requests

ids = [
    "A5052891951",
    "A5088169017",
    "A5045639197",
    "A5055089084",
    "A5054578483"
]

for author_id in ids:
    params = {
        "filter": f"author.id:{author_id}",
        "search": "Pattern Recognition and Machine Learning",
        "per_page": 10
    }

    response = requests.get(
        "https://api.openalex.org/works",
        params=params,
        timeout=30
    )
    response.raise_for_status()

    results = response.json()["results"]

    print("\nAuthor:", author_id)
    print("Matching publications:", len(results))

    for work in results:
        print("Title:", work.get("title"))
        print("Work ID:", work.get("id")) 
import requests

url = "https://api.openalex.org/works/W4212863985"
work = requests.get(url, timeout=30).json()

print("\nTARGET PUBLICATION:")
print("Title:", work.get("title"))
print("Authors:")

for authorship in work.get("authorships", []):
    author = authorship.get("author") or {}
    print(
        author.get("display_name"),
        "|",
        author.get("id"),
        "|",
        author.get("orcid")
    )