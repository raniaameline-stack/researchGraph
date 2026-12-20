
from fastapi import APIRouter, Query
from app.services.graph_service import get_graph_data

router = APIRouter(prefix="/graph", tags=["Graph Visualization"])


@router.get("/")
def visualize_graph(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500)
):
    return get_graph_data(skip=skip, limit=limit)
