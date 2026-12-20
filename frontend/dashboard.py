import streamlit as st
import requests
import pandas as pd
import networkx as nx
import plotly.graph_objects as go

# =========================================================
# 1. CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="ResearchGraph | Intelligence Scientifique",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_URL = "http://127.0.0.1:8000"
CACHE_TTL = 60
PAGE_SIZE = 500

# Premium Dark palette: violet + blue + muted emerald
BG = "#090E1B"
PANEL = "#151D30"
TEXT = "#F1F3FA"
MUTED = "#9AA7BD"
VIOLET = "#8068D8"
BLUE = "#568BB8"
EMERALD = "#4FAF91"

# Harmonious, restrained entity colors
COLORS = {
    "Chercheur": "#A78BFA",
    "Publication": "#40c2bd",
    "Institution": "#4FAF91",
    "Thematique": "#0c0b75"
}

RELATION_COLORS = {
    "A_ECRIT": "#A78BFA",
    "AFFILIE_A": "#4FAF91",
    "TRAITE": "#0c0b75"
}

TYPE_FR = {
    "Chercheur": "Chercheurs",
    "Publication": "Publications",
    "Institution": "Institutions",
    "Thematique": "Thématiques"
}

RELATION_FR = {
    "A_ECRIT": "A écrit",
    "AFFILIE_A": "Affilié à",
    "TRAITE": "Traite"
}

# =========================================================
# 2. DESIGN SYSTEM
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

:root {
    --bg: #090E1B;
    --panel: #151D30;
    --panel2: #1B263B;
    --border: rgba(157,172,202,.13);
    --text: #F1F3FA;
    --muted: #9AA7BD;
    --violet: #8068D8;
    --blue: #568BB8;
    --emerald: #4FAF91;
}

.stApp {
    background:
        radial-gradient(ellipse at 88% 0%, rgba(128,104,216,.12), transparent 34%),
        radial-gradient(ellipse at 0% 48%, rgba(86,139,184,.07), transparent 34%),
        var(--bg);
    color: var(--text);
    font-family: 'Inter', sans-serif;
}

header[data-testid="stHeader"] {
    background: rgba(9,14,27,.86);
}

.block-container {
    max-width: 1700px;
    padding: 2rem 2.7rem 3rem;
}

h1, h2, h3, h4 {
    color: var(--text) !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 750 !important;
    letter-spacing: -.7px;
}

h1 { font-size: 34px !important; }
h2 { font-size: 25px !important; }
h3 { font-size: 19px !important; }

p, label {
    color: #CBD3E2;
}

[data-testid="stCaptionContainer"] {
    color: var(--muted);
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#121A2C,#090E1B);
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] > div:first-child {
    padding: 1.6rem 1rem;
}

[data-testid="stSidebar"] h1 {
    font-size: 23px !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 10px 12px;
    border-radius: 11px;
    transition: .2s ease;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #202A40;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label p {
    font-size: 13px;
    font-weight: 600;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg,#19243A,#121A2B);
    border: 1px solid rgba(157,172,202,.15);
    border-radius: 17px;
    padding: 20px;
    min-height: 125px;
    box-shadow: 0 12px 35px rgba(0,0,0,.16);
    transition: all .25s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    border-color: rgba(128,104,216,.48);
    box-shadow: 0 15px 35px rgba(70,55,130,.13);
}

[data-testid="stMetricLabel"] {
    color: #AAB5C9 !important;
    font-size: 12px !important;
    font-weight: 600 !important;
}

[data-testid="stMetricValue"] {
    color: #F5F6FB !important;
    font-size: 29px !important;
    font-weight: 800 !important;
}

[data-testid="stMetricDelta"] {
    color: var(--emerald) !important;
}

div[data-testid="stPlotlyChart"] {
    background: linear-gradient(145deg,#151F32,#111929);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 10px;
    box-shadow: 0 10px 30px rgba(0,0,0,.13);
}

div[data-testid="stDataFrame"] {
    border: 1px solid var(--border);
    border-radius: 14px;
    overflow: hidden;
}

.stButton > button {
    background: linear-gradient(110deg,#725CC5,#496F99);
    color: white;
    border: 1px solid rgba(151,132,220,.35);
    border-radius: 11px;
    font-weight: 700;
    padding: 10px 16px;
    transition: .2s ease;
}

.stButton > button:hover {
    background: linear-gradient(110deg,#8068D8,#568BB8);
    color: white;
    border-color: #A99BE8;
    transform: translateY(-2px);
}

div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input {
    background: #182338;
    color: white;
    border: 1px solid #344158;
    border-radius: 10px;
}

div[data-testid="stTextInput"] input:focus {
    border-color: var(--violet);
    box-shadow: 0 0 0 1px var(--violet);
}

div[data-testid="stMultiSelect"] > div,
div[data-testid="stSelectbox"] > div {
    background: #182338;
    border-radius: 10px;
}

.stSlider {
    padding: 12px 0;
}

hr {
    border-color: var(--border) !important;
}

.rg-brand {
    display: flex;
    align-items: center;
    gap: 11px;
    margin-bottom: 5px;
}

.rg-logo {
    width: 43px;
    height: 43px;
    border-radius: 13px;
    background: linear-gradient(135deg,#8068D8,#568BB8);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 23px;
    box-shadow: 0 5px 22px rgba(128,104,216,.22);
}

.rg-brand-name {
    font-size: 20px;
    font-weight: 850;
    color: white;
    letter-spacing: -.8px;
}

.rg-brand-sub {
    font-size: 9px;
    color: #91A0B9;
    letter-spacing: 1.7px;
    margin-top: 3px;
}

.rg-hero {
    position: relative;
    overflow: hidden;
    background:
        radial-gradient(circle at 91% 15%,rgba(128,104,216,.25),transparent 31%),
        radial-gradient(circle at 70% 100%,rgba(79,175,145,.09),transparent 34%),
        linear-gradient(115deg,#17243B,#1A2036 68%,#252342);
    border: 1px solid rgba(151,135,205,.24);
    border-radius: 23px;
    padding: 39px 40px;
    margin-bottom: 30px;
    box-shadow: 0 15px 50px rgba(0,0,0,.22);
}

.rg-hero:after {
    content: "✧";
    position: absolute;
    right: 7%;
    top: 5%;
    font-size: 125px;
    color: rgba(255,255,255,.055);
    pointer-events: none;
}

.rg-hero h1 {
    font-size: 37px !important;
    margin: 10px 0 !important;
}

.rg-hero p {
    color: #C0CADB;
    font-size: 14px;
    max-width: 650px;
    line-height: 1.8;
}

.rg-eyebrow {
    color: #B5A8EA;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 2.6px;
}

.rg-section {
    color: #B5A8EA !important;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 2.4px;
    margin-bottom: 10px;
}

.rg-status {
    background: rgba(79,175,145,.09);
    border: 1px solid rgba(79,175,145,.25);
    padding: 11px;
    border-radius: 11px;
    color: #79C6AA;
    font-size: 12px;
    font-weight: 700;
}

.rg-panel {
    background: linear-gradient(145deg,#19243A,#131B2C);
    border: 1px solid var(--border);
    border-radius: 17px;
    padding: 19px 21px;
    margin-bottom: 15px;
}

.rg-footer {
    color: #7E8BA2;
    text-align: center;
    font-size: 11px;
    line-height: 2;
    padding: 30px 10px;
    border-top: 1px solid var(--border);
    margin-top: 40px;
}

.rg-tag {
    display: inline-block;
    background: rgba(128,104,216,.12);
    border: 1px solid rgba(128,104,216,.25);
    color: #C0B4F0;
    border-radius: 20px;
    padding: 5px 11px;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: .5px;
}

@media(max-width:900px) {
    .block-container {
        padding: 1.2rem 1rem;
    }
    .rg-hero {
        padding: 25px;
    }
    .rg-hero h1 {
        font-size: 29px !important;
    }
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. API FUNCTIONS
# =========================================================

def api_get(endpoint, params=None):
    response = requests.get(
        f"{API_URL}{endpoint}",
        params=params,
        timeout=60
    )
    response.raise_for_status()
    return response.json()


@st.cache_data(ttl=CACHE_TTL)
def load_dashboard_stats():
    endpoints = {
        "researchers": "/researchers/count",
        "publications": "/publications/count",
        "institutions": "/institutions/count",
        "themes": "/themes/count",
        "relations": "/relations/count"
    }

    stats = {}

    for key, endpoint in endpoints.items():
        data = api_get(endpoint)
        stats[key] = int(data["total"])

    relation_data = api_get("/relations/statistics")
    stats["relation_details"] = {
        item["relation"]: int(item["total"])
        for item in relation_data
    }

    return stats



@st.cache_data(ttl=CACHE_TTL)
def load_graph_data():

    nodes = {}
    edges = {}

    first = api_get(
        "/graph/",
        {"skip": 0, "limit": PAGE_SIZE}
    )

    total_nodes = int(first["total_nodes"])
    total_edges = int(first["total_edges"])

    def collect(data):

        for node in data.get("nodes", []):
            nodes[node["id"]] = node

        for edge in data.get("edges", []):
            edges[edge["id"]] = edge

    collect(first)

    for skip in range(PAGE_SIZE, total_nodes, PAGE_SIZE):

        data = api_get(
            "/graph/",
            {"skip": skip, "limit": PAGE_SIZE}
        )

        collect(data)

    return (
        list(nodes.values()),
        list(edges.values()),
        total_nodes,
        total_edges
    )



# =========================================================
# 4. HELPERS
# =========================================================

def format_number(number):
    return f"{number:,}"


def get_nodes_by_type(nodes, node_type):
    return [
        node for node in nodes
        if node_type in node.get("labels", [])
    ]


def make_dataframe(data, columns):
    if not data:
        return pd.DataFrame(columns=columns)

    return pd.DataFrame(data, columns=columns)


def chart_layout(height=370, title=None):
    return dict(
        template="plotly_dark",
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        font=dict(
            family="Inter",
            color=TEXT
        ),
        height=height,
        title=dict(
            text=title,
            font=dict(size=17, color=TEXT)
        ) if title else None,
        margin=dict(
            l=25,
            r=25,
            t=55,
            b=45
        ),
        legend=dict(
            orientation="h",
            y=-0.2
        )
    )


def page_header(section, title, description):
    st.markdown(
        f'<p class="rg-section">{section}</p>',
        unsafe_allow_html=True
    )
    st.header(title)
    st.caption(description)


def render_directory(
    items,
    search_label,
    placeholder,
    metric_label,
    columns,
    height=540
):
    col1, col2 = st.columns([3, 1])

    with col1:
        search = st.text_input(
            search_label,
            placeholder=placeholder
        )

    with col2:
        st.metric(
            metric_label,
            format_number(len(items))
        )

    results = [
        item for item in items
        if search.lower() in str(
            item.get("display_label", "")
        ).lower()
    ]

    df = pd.DataFrame(
        [
            {
                column: (
                    item.get("display_label")
                    if key == "display_label"
                    else item.get("properties", {}).get(key)
                )
                for column, key in columns.items()
            }
            for item in results
        ],
        columns=list(columns.keys())
    )

    st.caption(
        f"{format_number(len(results))} résultat(s) trouvé(s)."
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        height=height
    )


# =========================================================
# 5. LOAD APPLICATION DATA
# =========================================================

with st.spinner("Connexion à la plateforme ResearchGraph..."):
    try:
        stats = load_dashboard_stats()
        nodes, edges, total_nodes, total_edges = load_graph_data()

    except requests.exceptions.RequestException as error:
        st.error("Impossible de contacter le serveur FastAPI.")
        st.code(str(error))
        st.info(
            "Vérifiez que le backend est démarré sur le port 8000."
        )
        st.stop()

    except (KeyError, TypeError, ValueError) as error:
        st.error("Une erreur est survenue lors du chargement des données.")
        st.code(str(error))
        st.stop()


# =========================================================
# 6. SIDEBAR
# =========================================================

PAGES = {
    "Vue d'ensemble": "⌂",
    "Exploration du graphe": "◈",
    "Chercheurs": "♙",
    "Publications": "▤",
    "Institutions": "⌂",
    "Thématiques": "✧"
}

with st.sidebar:
    st.markdown("""
    <div class="rg-brand">
        <div class="rg-logo">🔬</div>
        <div>
            <div class="rg-brand-name">ResearchGraph</div>
            <div class="rg-brand-sub">INTELLIGENCE SCIENTIFIQUE</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    st.divider()

    st.markdown(
        '<p class="rg-section">ESPACE DE TRAVAIL</p>',
        unsafe_allow_html=True
    )

    page = st.radio(
        "Navigation",
        list(PAGES.keys()),
        format_func=lambda x: f"{PAGES[x]}  {x}",
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown(
        '<p class="rg-section">ÉTAT DU SYSTÈME</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="rg-status">●  API connectée</div>',
        unsafe_allow_html=True
    )

    st.write("")
    st.caption("Base de données : Neo4j")
    st.caption("Backend : FastAPI")
    st.caption("Interface : Streamlit")

    st.divider()

    if st.button("↻ Actualiser les données", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.write("")
    st.caption("ResearchGraph · Version 2.0")
    st.caption("Plateforme d'analyse scientifique")


# =========================================================
# 7. GLOBAL HERO
# =========================================================

st.markdown("""
<div class="rg-hero">
    <div class="rg-eyebrow">
        PLATEFORME D'INTELLIGENCE SCIENTIFIQUE
    </div>
    <h1>ResearchGraph</h1>
    <p>
        Explorez les connaissances scientifiques,
        découvrez les collaborations entre chercheurs
        et analysez les connexions au sein de l'écosystème
        de la recherche.
    </p>
    <span class="rg-tag">KNOWLEDGE GRAPH · DATA ANALYTICS</span>
</div>
""", unsafe_allow_html=True)


# =========================================================
# 8. VUE D'ENSEMBLE
# =========================================================

if page == "Vue d'ensemble":
    page_header(
        "ACCUEIL / ANALYSE",
        "Vue d'ensemble",
        "Une vision globale de votre écosystème scientifique."
    )

    st.write("")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Entités scientifiques",
        format_number(total_nodes),
        help="Nombre total de nœuds dans le graphe."
    )
    c2.metric(
        "Relations",
        format_number(stats["relations"]),
        help="Nombre total de relations scientifiques."
    )
    c3.metric("Chercheurs", format_number(stats["researchers"]))
    c4.metric("Publications", format_number(stats["publications"]))

    st.write("")

    c5, c6, c7, c8 = st.columns(4)

    c5.metric("Institutions", format_number(stats["institutions"]))
    c6.metric("Thématiques", format_number(stats["themes"]))
    c7.metric("Nœuds du graphe", format_number(total_nodes))
    c8.metric("Connexions du graphe", format_number(total_edges))

    st.write("")
    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Répartition des entités")

        labels = [
            "Chercheurs",
            "Publications",
            "Institutions",
            "Thématiques"
        ]

        values = [
            stats["researchers"],
            stats["publications"],
            stats["institutions"],
            stats["themes"]
        ]

        colors = [
            COLORS["Chercheur"],
            COLORS["Publication"],
            COLORS["Institution"],
            COLORS["Thematique"]
        ]

        fig = go.Figure(
            go.Pie(
                labels=labels,
                values=values,
                hole=0.72,
                marker=dict(
                    colors=colors,
                    line=dict(color=BG, width=4)
                ),
                textinfo="label+percent",
                hovertemplate=(
                    "<b>%{label}</b><br>"
                    "Total : %{value:,}<br>"
                    "%{percent}<extra></extra>"
                )
            )
        )

        fig.update_layout(**chart_layout(380))
        fig.update_layout(
            annotations=[
                dict(
                    text=f"<b>{total_nodes:,}</b><br><sup>Entités</sup>",
                    x=0.5,
                    y=0.5,
                    showarrow=False,
                    font=dict(size=21, color=TEXT)
                )
            ]
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Répartition des relations")

        relation_data = stats["relation_details"]
        relation_labels = [
            RELATION_FR.get(key, key)
            for key in relation_data
        ]

        fig = go.Figure(
            go.Bar(
                x=relation_labels,
                y=list(relation_data.values()),
                marker=dict(
                    color=[
                        RELATION_COLORS.get(k, "#78869D")
                        for k in relation_data
                    ],
                    line=dict(width=0)
                ),
                text=[
                    format_number(v)
                    for v in relation_data.values()
                ],
                textposition="outside",
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Total : %{y:,}<extra></extra>"
                )
            )
        )

        fig.update_layout(**chart_layout(380))
        fig.update_layout(
            yaxis_title="Nombre de relations",
            xaxis_title="Type de relation"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.divider()
    st.subheader("Synthèse des relations")

    relation_df = pd.DataFrame([
        {
            "Type de relation": RELATION_FR.get(key, key),
            "Total": value,
            "Pourcentage": (
                round(value / stats["relations"] * 100, 2)
                if stats["relations"] else 0
            )
        }
        for key, value in relation_data.items()
    ])

    st.dataframe(
        relation_df,
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# 9. EXPLORATION DU GRAPHE
# =========================================================

elif page == "Exploration du graphe":
    page_header(
        "EXPLORATION / RÉSEAU",
        "Graphe de connaissances",
        "Visualisez les connexions entre les différents acteurs de la recherche."
    )

    node_types = sorted({
        label
        for node in nodes
        for label in node.get("labels", [])
        if label in COLORS
    })

    relation_types = sorted({
        edge["type"]
        for edge in edges
    })

    st.markdown(
        '<div class="rg-panel">'
        '<b>Filtres de visualisation</b><br>'
        '<span style="color:#9AA7BD;font-size:12px;">'
        'Personnalisez les entités et les relations affichées.'
        '</span></div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        selected_nodes = st.multiselect(
            "Types d'entités",
            node_types,
            default=node_types,
            format_func=lambda x: TYPE_FR.get(x, x)
        )

    with col2:
        selected_relations = st.multiselect(
            "Types de relations",
            relation_types,
            default=relation_types,
            format_func=lambda x: RELATION_FR.get(x, x)
        )

    max_edges = st.slider(
        "Nombre maximal de relations à afficher",
        min_value=50,
        max_value=1000,
        value=300,
        step=50
    )

    filtered_edges = [
        edge for edge in edges
        if edge["type"] in selected_relations
    ][:max_edges]

    node_lookup = {
        node["id"]: node
        for node in nodes
    }

    selected_ids = {
        node_id
        for edge in filtered_edges
        for node_id in (edge["source"], edge["target"])
    }

    selected_node_data = [
        node_lookup[node_id]
        for node_id in selected_ids
        if node_id in node_lookup
        and any(
            label in selected_nodes
            for label in node_lookup[node_id].get("labels", [])
        )
    ]

    allowed_ids = {
        node["id"]
        for node in selected_node_data
    }

    visible_edges = [
        edge for edge in filtered_edges
        if edge["source"] in allowed_ids
        and edge["target"] in allowed_ids
    ]

    if not visible_edges:
        st.warning(
            "Aucune relation ne correspond aux filtres sélectionnés."
        )
    else:
        G = nx.Graph()

        for node in selected_node_data:
            G.add_node(node["id"])

        for edge in visible_edges:
            G.add_edge(
                edge["source"],
                edge["target"],
                relation=edge["type"]
            )

        positions = nx.spring_layout(
            G,
            seed=42,
            k=0.5,
            iterations=40
        )

        fig = go.Figure()

        # RELATION LINES
        for relation in selected_relations:
            x_values = []
            y_values = []

            for edge in visible_edges:
                if edge["type"] != relation:
                    continue

                source = positions[edge["source"]]
                target = positions[edge["target"]]

                x_values.extend([
                    float(source[0]),
                    float(target[0]),
                    None
                ])
                y_values.extend([
                    float(source[1]),
                    float(target[1]),
                    None
                ])

            if x_values:
                fig.add_trace(
                    go.Scatter(
                        x=x_values,
                        y=y_values,
                        mode="lines",
                        line=dict(
                            color=RELATION_COLORS.get(
                                relation, "#78869D"
                            ),
                            width=1.2
                        ),
                        name=RELATION_FR.get(relation, relation),
                        hoverinfo="skip"
                    )
                )

        # ENTITY NODES
        for node_type in selected_nodes:
            group = [
                node for node in selected_node_data
                if node_type in node.get("labels", [])
            ]

            if not group:
                continue

            x = [
                float(positions[n["id"]][0])
                for n in group
            ]
            y = [
                float(positions[n["id"]][1])
                for n in group
            ]

            fig.add_trace(
                go.Scatter(
                    x=x,
                    y=y,
                    mode="markers",
                    name=TYPE_FR.get(node_type, node_type),
                    marker=dict(
                        size=13,
                        color=COLORS.get(node_type, "#78869D"),
                        line=dict(width=1.5, color="#E7EAF2"),
                        opacity=0.94
                    ),
                    text=[
                        n.get("display_label", "Inconnu")
                        for n in group
                    ],
                    customdata=[
                        [
                            n["id"],
                            ", ".join(n.get("labels", []))
                        ]
                        for n in group
                    ],
                    hovertemplate=(
                        "<b>%{text}</b><br>"
                        "Identifiant : %{customdata[0]}<br>"
                        "Type : %{customdata[1]}"
                        "<extra></extra>"
                    )
                )
            )

        fig.update_layout(
            **chart_layout(
                680,
                "Réseau des connaissances scientifiques"
            ),
            showlegend=True,
            hovermode="closest",
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            dragmode="pan"
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={
                "scrollZoom": True,
                "displayModeBar": True,
                "responsive": True
            }
        )

        st.write("")
        m1, m2, m3 = st.columns(3)

        m1.metric(
            "Entités visibles",
            format_number(len(selected_node_data))
        )
        m2.metric(
            "Relations visibles",
            format_number(len(visible_edges))
        )
        m3.metric(
            "Types d'entités",
            format_number(len(selected_nodes))
        )

        st.caption(
            "Utilisez le zoom, le déplacement et le survol pour explorer le réseau."
        )


# =========================================================
# 10. CHERCHEURS
# =========================================================

elif page == "Chercheurs":
    page_header(
        "RÉPERTOIRE / CHERCHEURS",
        "Chercheurs",
        "Consultez et recherchez les profils présents dans votre graphe scientifique."
    )

    researchers = get_nodes_by_type(nodes, "Chercheur")

    render_directory(
        researchers,
        "Rechercher un chercheur",
        "Saisissez le nom du chercheur...",
        "Total des chercheurs",
        {
            "Nom du chercheur": "display_label",
            "Identifiant": "id",
            "Source": "id_source"
        }
    )


# =========================================================
# 11. PUBLICATIONS
# =========================================================

elif page == "Publications":
    page_header(
        "RÉPERTOIRE / PUBLICATIONS",
        "Publications scientifiques",
        "Explorez les travaux et les publications scientifiques enregistrés."
    )

    publications = get_nodes_by_type(nodes, "Publication")

    search = st.text_input(
        "Rechercher une publication",
        placeholder="Saisissez le titre d'une publication..."
    )

    results = [
        node for node in publications
        if search.lower() in str(
            node.get("display_label", "")
        ).lower()
    ]

    df = make_dataframe(
        [
            {
                "Titre": n.get("display_label"),
                "Année": n.get("properties", {}).get("publication_year"),
                "Citations": n.get("properties", {}).get("cited_by_count"),
                "DOI": n.get("properties", {}).get("doi")
            }
            for n in results
        ],
        ["Titre", "Année", "Citations", "DOI"]
    )

    if not df.empty:
        df["Année"] = pd.to_numeric(df["Année"], errors="coerce")
        df["Citations"] = pd.to_numeric(
            df["Citations"],
            errors="coerce"
        )
        df = df.sort_values(
            "Citations",
            ascending=False,
            na_position="last"
        )

    c1, c2 = st.columns(2)

    c1.metric(
        "Publications enregistrées",
        format_number(len(publications))
    )
    c2.metric(
        "Résultats correspondants",
        format_number(len(results))
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        height=550
    )


# =========================================================
# 12. INSTITUTIONS
# =========================================================

elif page == "Institutions":
    page_header(
        "RÉPERTOIRE / INSTITUTIONS",
        "Institutions de recherche",
        "Découvrez les établissements et les organismes scientifiques du réseau."
    )

    institutions = get_nodes_by_type(nodes, "Institution")

    render_directory(
        institutions,
        "Rechercher une institution",
        "Saisissez le nom de l'institution...",
        "Total des institutions",
        {
            "Institution": "display_label",
            "Identifiant": "id"
        }
    )


# =========================================================
# 13. THÉMATIQUES
# =========================================================

elif page == "Thématiques":
    page_header(
        "RÉPERTOIRE / THÉMATIQUES",
        "Thématiques de recherche",
        "Explorez les domaines et les sujets scientifiques représentés dans le réseau."
    )

    topics = get_nodes_by_type(nodes, "Thematique")

    render_directory(
        topics,
        "Rechercher une thématique",
        "Saisissez un domaine scientifique...",
        "Total des thématiques",
        {
            "Thématique": "display_label",
            "Identifiant": "id"
        }
    )


# =========================================================
# 14. FOOTER
# =========================================================

st.markdown("""
<div class="rg-footer">
    <b style="color:#B9ADEB;font-size:14px;">🔬 ResearchGraph</b>
    <br>
    Plateforme d'intelligence et d'analyse scientifique
    <br>
    Propulsé par Neo4j · FastAPI · Streamlit · Plotly
    <br>
    <span style="color:#64748B;">
        Scientific Knowledge Graph · Version 2.0
    </span>
</div>
""", unsafe_allow_html=True)
