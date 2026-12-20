
from fastapi import APIRouter, Query
from app.database.connection import driver, NEO4J_DATABASE

router = APIRouter(
    prefix="/researchers",
    tags=["Researchers"]
)


@router.get("/")
def get_researchers(
    skip: int = 0,
    limit: int = Query(default=20, ge=1, le=100)
):
    query = """
    MATCH (c:Chercheur)
    RETURN c
    ORDER BY c.name
    SKIP $skip
    LIMIT $limit
    """

    with driver.session(database=NEO4J_DATABASE) as session:
        result = session.run(query, skip=skip, limit=limit)
        return [dict(record["c"]) for record in result]


@router.get("/count")
def count_researchers():
    query = """
    MATCH (c:Chercheur)
    RETURN count(c) AS total
    """

    with driver.session(database=NEO4J_DATABASE) as session:
        result = session.run(query)
        return {"total": result.single()["total"]}


@router.get("/search")
def search_researchers(name: str = Query(..., min_length=2)):
    query = """
    MATCH (c:Chercheur)
    WHERE toLower(c.name) CONTAINS toLower($name)
    RETURN c
    ORDER BY c.name
    LIMIT 50
    """

    with driver.session(database=NEO4J_DATABASE) as session:
        result = session.run(query, name=name)
        return [dict(record["c"]) for record in result]
