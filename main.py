
from fastapi import FastAPI
from app.database.connection import verify_connection, close_connection

from app.routes.researchers import router as researchers_router
from app.routes.publications import router as publications_router

from app.routes.institutions import router as institutions_router
from app.routes.themes import router as themes_router
from app.routes.relations import router as relations_router
from app.routes.graph import router as graph_router

# Initialisation de l'application
app = FastAPI(
    title="ResearchGraph API",
    description="API de gestion et d'exploration du graphe scientifique",
    version="1.0.0"
)


# Enregistrement des routes
app.include_router(researchers_router)
app.include_router(publications_router)
app.include_router(institutions_router)
app.include_router(themes_router)
app.include_router(relations_router)
app.include_router(graph_router)

# Route principale
@app.get("/", tags=["Home"])
def home():
    return {
        "message": "Bienvenue dans ResearchGraph API",
        "status": "running"
    }


# Vérification de la connexion Neo4j
@app.get("/health", tags=["System"])
def health():
    connected = verify_connection()

    return {
        "application": "ResearchGraph",
        "database": "Neo4j",
        "connected": connected
    }



# Fermeture de la connexion
@app.on_event("shutdown")
def shutdown():
    close_connection()
