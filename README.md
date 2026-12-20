ResearchGraph

Graphe de connaissances scientifiques et de collaborations entre chercheurs

Présentation

ResearchGraph est une plateforme permettant d'explorer et de visualiser les relations entre chercheurs, publications scientifiques, institutions et domaines de recherche à l'aide de Neo4j.

Technologies utilisées

Python

FastAPI

Streamlit

Neo4j

CSV

Fonctionnalités

Exploration des chercheurs et publications.

Consultation des institutions.

Visualisation des relations scientifiques.

Exploration des collaborations.

Analyse des thématiques de recherche.

Installation

python -m venv venv

.\venv\Scripts\Activate.ps1

pip install -r requirements.txt

Exécution

Backend :

uvicorn main:app --reload

Frontend :

streamlit run frontend/dashboard.py
