# ResearchGraph
### Graphe de connaissances scientifiques et de collaborations entre chercheurs

## 1. Présentation du projet

ResearchGraph est une plateforme web dédiée à l'exploration et à la visualisation des connaissances scientifiques. Elle repose sur une base de données orientée graphe Neo4j afin de représenter les relations entre chercheurs, publications scientifiques, institutions et domaines de recherche.

Le projet vise à faciliter l'accès aux informations scientifiques, l'identification des collaborations entre chercheurs et l'exploration des thématiques de recherche communes.

## 2. Objectifs

- Centraliser et organiser les données scientifiques.
- Explorer les chercheurs et leurs publications.
- Identifier les collaborations scientifiques.
- Analyser les relations entre chercheurs et institutions.
- Visualiser les connexions entre les différentes entités du graphe.

## 3. Technologies utilisées

| Technologie | Rôle |
|---|---|
| Python | Langage principal |
| FastAPI | Développement du backend et des API REST |
| Streamlit | Interface utilisateur et tableau de bord |
| Neo4j | Base de données orientée graphe |
| Cypher | Requêtes et manipulation des données du graphe |
| Pandas | Traitement et préparation des données CSV |
| CSV | Stockage des données sources |

## 4. Architecture du projet

Le projet adopte une architecture organisée en trois parties principales :

- **Backend :** gère la logique applicative, les routes API et la communication avec Neo4j.
- **Base de données :** stocke les entités scientifiques et leurs relations sous forme de graphe.
- **Frontend :** fournit une interface interactive pour consulter et explorer les informations.

## 5. Structure du projet

```text
ResearchGraph/
│
├── app/
│   ├── database/       # Connexion à Neo4j
│   ├── models/         # Modèles de données
│   ├── routes/         # Routes de l'API
│   └── services/       # Logique métier et requêtes
│
├── data/
│   └── raw/            # Données scientifiques au format CSV
│
├── frontend/
│   └── dashboard.py   # Interface Streamlit
│
├── tests/              # Tests et vérifications
│
├── main.py             # Point d'entrée du backend
├── collect_data.py     # Collecte des données
├── import_data.py      # Importation des données
├── researchers.py      # Gestion des chercheurs
├── requirements.txt    # Dépendances Python
└── README.md           # Documentation du projet
```

## 6. Fonctionnalités principales

- Consultation des chercheurs et des publications.
- Exploration des institutions scientifiques.
- Visualisation des relations entre les entités.
- Identification des collaborations scientifiques.
- Exploration des domaines et thématiques de recherche.

## 7. Installation et exécution

### Prérequis
- Python
- Neo4j
- Git

### Installation

```bash
git clone https://github.com/raniaameline-stack/researchGraph.git
cd researchGraph

python -m venv venv
```

Activation sous Windows :

```powershell
.\venv\Scripts\Activate.ps1
```

Installation des dépendances :

```bash
pip install -r requirements.txt
```

### Configuration

Configurer les paramètres de connexion à Neo4j dans le fichier `.env`, en utilisant `.env.example` comme modèle.

### Démarrage du backend

```bash
uvicorn main:app --reload
```

### Démarrage du frontend

Dans un deuxième terminal :

```bash
streamlit run frontend/dashboard.py
```

## 8. Auteur

**Réalisé par : Rania El Amri**

**Projet : P44 – ResearchGraph**

**Année universitaire : 2026–2027**
