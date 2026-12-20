import pandas as pd

publications = pd.read_csv("data/raw/publications.csv")
authorships = pd.read_csv("data/raw/authorships.csv")

linked = set(authorships["publication_id"])

missing = publications[
    ~publications["id"].isin(linked)
]

print("Total publications:", len(publications))
print("Publications with authors:", len(linked))
print("Publications without authors:", len(missing))

print("\nMissing publications:")
print(missing[["id", "title"]].to_string(index=False))