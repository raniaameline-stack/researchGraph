
from fastapi import APIRouter, Query
from app.database.connection import driver, NEO4J_DATABASE

router = APIRouter(
    prefix="/institutions",
    tags=["Institutions"]
)


@router.get("/")
def get_institutions(
    skip: int = 0,
    limit: int = Query(default=20, ge=1, le=100)
):
    query = """
    MATCH (i:Institution)
    RETURN i
    ORDER BY i.name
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
            dict(record["i"])
            for record in result
        ]


@router.get("/count")
def count_institutions():
    query = """
    MATCH (i:Institution)
    RETURN count(i) AS total
    """

    with driver.session(database=NEO4J_DATABASE) as session:
        result = session.run(query)

        return {
            "total": result.single()["total"]
        }


@router.get("/search")
def search_institutions(
    name: str = Query(..., min_length=2)
):
    query = """
    MATCH (i:Institution)
    WHERE toLower(i.name) CONTAINS toLower($name)
    RETURN i
    ORDER BY i.name
    LIMIT 50
    """

    with driver.session(database=NEO4J_DATABASE) as session:
        result = session.run(query, name=name)

        return [
            dict(record["i"])
            for record in result
        ]
