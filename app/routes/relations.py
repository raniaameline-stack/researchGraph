
from fastapi import APIRouter, Query
from app.database.connection import driver, NEO4J_DATABASE

router = APIRouter(
    prefix="/relations",
    tags=["Relations"]
)


# 1. Afficher les relations avec pagination
@router.get("/")
def get_relations(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100)
):
    query = """
    MATCH (a)-[r]->(b)
    WITH a, r, b, elementId(r) AS id
    RETURN
        labels(a) AS source,
        type(r) AS relation,
        labels(b) AS destination,
        properties(r) AS properties,
        id
    ORDER BY relation, id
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
            dict(record)
            for record in result
        ]


# 2. Compter toutes les relations
@router.get("/count")
def count_relations():
    query = """
    MATCH ()-[r]->()
    RETURN count(r) AS total
    """

    with driver.session(database=NEO4J_DATABASE) as session:
        result = session.run(query)

        return {
            "total": result.single()["total"]
        }


# 3. Statistiques par type de relation
@router.get("/statistics")
def relations_statistics():
    query = """
    MATCH ()-[r]->()
    RETURN
        type(r) AS relation,
        count(r) AS total
    ORDER BY relation
    """

    with driver.session(database=NEO4J_DATABASE) as session:
        result = session.run(query)

        return [
            dict(record)
            for record in result
        ]
