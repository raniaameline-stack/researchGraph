
from fastapi import APIRouter, Query
from app.database.connection import driver, NEO4J_DATABASE

router = APIRouter(
    prefix="/publications",
    tags=["Publications"]
)


@router.get("/")
def get_publications(
    skip: int = 0,
    limit: int = Query(default=20, ge=1, le=100)
):
    query = """
    MATCH (p:Publication)
    RETURN p
    ORDER BY p.title
    SKIP $skip
    LIMIT $limit
    """

    with driver.session(database=NEO4J_DATABASE) as session:
        result = session.run(
            query,
            skip=skip,
            limit=limit
        )

        return [
            dict(record["p"])
            for record in result
        ]


@router.get("/count")
def count_publications():
    query = """
    MATCH (p:Publication)
    RETURN count(p) AS total
    """

    with driver.session(database=NEO4J_DATABASE) as session:
        result = session.run(query)

        return {
            "total": result.single()["total"]
        }


@router.get("/search")
def search_publications(
    title: str = Query(..., min_length=2)
):
    query = """
    MATCH (p:Publication)
    WHERE toLower(p.title) CONTAINS toLower($title)
    RETURN p
    ORDER BY p.title
    LIMIT 50
    """

    with driver.session(database=NEO4J_DATABASE) as session:
        result = session.run(query, title=title)

        return [
            dict(record["p"])
            for record in result
        ]
