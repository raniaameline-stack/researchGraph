import requests

doi = "10.1007/978-0-387-45528-0"

url = f"https://api.crossref.org/works/{doi}"

response = requests.get(url, timeout=30)
response.raise_for_status()

data = response.json()["message"]

print("TITLE:", data.get("title"))
print("PUBLISHED:", data.get("published"))
print("AUTHORS:")

for author in data.get("author", []):
    print(
        "Name:",
        author.get("given", ""),
        author.get("family", ""),
        "| ORCID:",
        author.get("ORCID")
    )