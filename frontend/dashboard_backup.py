
import streamlit as st
import requests
import pandas as pd
import networkx as nx
import plotly.graph_objects as go

# =========================================================
# 1. CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="ResearchGraph | Scientific Analytics",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_URL = "http://127.0.0.1:8000"
CACHE_TTL = 60
PAGE_SIZE = 500

BG = "#0B1120"
PANEL = "#151F32"
BORDER = "#26354B"
TEXT = "#E5EDF8"
MUTED = "#8FA3BF"
ACCENT = "#38BDF8"

COLORS = {
    "Chercheur": "#38BDF8",
    "Publication": "#34D399",
    "Institution": "#FBBF24",
    "Thematique": "#A78BFA"
}

RELATION_COLORS = {
    "A_ECRIT": "#38BDF8",
    "AFFILIE_A": "#FBBF24",
    "TRAITE": "#A78BFA"
}


# =========================================================
# 2. CUSTOM CSS
# =========================================================

st.markdown("""
<style>

@import url(
'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
);

.stApp {
    background: #0B1120;
    color: #E5EDF8;
    font-family: 'Inter', sans-serif;
}

header[data-testid="stHeader"] {
    background: rgba(11,17,32,0.9);
}

.block-container {
    padding-top: 1.8rem;
    padding-bottom: 2rem;
    max-width: 1550px;
}

h1, h2, h3, h4 {
    color: #E5EDF8 !important;
    font-weight: 700 !important;
}

p, label {
    color: #C4D0E0;
}

[data-testid="stSidebar"] {
    background: #111B2D;
    border-right: 1px solid #26354B;
}

[data-testid="stSidebar"] h1 {
    font-size: 24px;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg,#18263B,#121D30);
    border: 1px solid #26354B;
    padding: 20px;
    border-radius: 15px;
    min-height: 120px;
}

[data-testid="stMetricLabel"] {
    color: #8FA3BF !important;
    font-size: 13px;
}

[data-testid="stMetricValue"] {
    color: #F1F5F9 !important;
    font-size: 27px;
    font-weight: 800;
}

div[data-testid="stPlotlyChart"] {
    background: #121D30;
    border: 1px solid #26354B;
    border-radius: 15px;
    padding: 8px;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #26354B;
    border-radius: 12px;
}

.stButton > button {
    background: #2563EB;
    color: white;
    border: 1px solid #3B82F6;
    border-radius: 9px;
    font-weight: 600;
    padding: 7px 16px;
}

.stButton > button:hover {
    background: #3B82F6;
    color: white;
}

div[data-testid="stTextInput"] input {
    background: #18263B;
    color: white;
    border: 1px solid #34445B;
    border-radius: 9px;
}

div[data-testid="stMultiSelect"] > div,
div[data-testid="stSelectbox"] > div {
    background: #18263B;
}

.stSlider {
    padding-top: 10px;
}

hr {
    border-color: #26354B;
}

.rg-hero {
    background: linear-gradient(
        120deg,
        #172B46,
        #172039,
        #251C45
    );
    border: 1px solid #34445B;
    padding: 30px;
    border-radius: 18px;
    margin-bottom: 25px;
}

.rg-hero h1 {
    font-size: 34px;
    margin-bottom: 7px;
}

.rg-hero p {
    color: #A9BCD4;
    font-size: 14px;
    margin-bottom: 0;
}

.rg-section {
    color: #8FA3BF;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 10px;
}

.rg-status {
    background: #12372F;
    border: 1px solid #17664F;
    padding: 10px;
    border-radius: 9px;
    color: #6EE7B7;
    font-size: 13px;
}

.rg-footer {
    color: #64748B;
    text-align: center;
    font-size: 12px;
    padding: 25px;
}

.rg-panel {
    background: #151F32;
    border: 1px solid #26354B;
    padding: 18px;
    border-radius: 14px;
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

    # First request provides the global totals.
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

    # Both collections use the same skip parameter,
    # but their total sizes are different.
    # Continue until the larger collection is complete.

    max_total = max(total_nodes, total_edges)

    for skip in range(PAGE_SIZE, max_total, PAGE_SIZE):

        data = api_get(
            "/graph/",
            {
                "skip": skip,
                "limit": PAGE_SIZE
            }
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
            l=20,
            r=20,
            t=55,
            b=35
        ),
        legend=dict(
            orientation="h",
            y=-0.18
        )
    )


def render_directory(data, columns, search_label, placeholder):

    search = st.text_input(
        search_label,
        placeholder=placeholder
    )

    results = [
        item for item in data
        if search.lower() in str(
            item.get("display_label", "")
        ).lower()
    ]

    st.caption(
        f"Showing {len(results):,} matching records."
    )

    df = pd.DataFrame(
        [
            {
                column: item.get("display_label")
                if key == "display_label"
                else item.get("properties", {}).get(key)
                for column, key in columns.items()
            }
            for item in results
        ],
        columns=list(columns.keys())
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        height=550
    )


# =========================================================
# 5. LOAD APPLICATION DATA
# =========================================================

with st.spinner("Connecting to ResearchGraph..."):

    try:

        stats = load_dashboard_stats()

        nodes, edges, total_nodes, total_edges = (
            load_graph_data()
        )

    except requests.exceptions.RequestException as error:

        st.error("Unable to connect to FastAPI.")

        st.code(str(error))

        st.info(
            "Start your backend using: "
            "uvicorn main:app --reload"
        )

        st.stop()

    except (KeyError, TypeError, ValueError) as error:

        st.error("Unexpected API response.")

        st.code(str(error))

        st.stop()


# =========================================================
# 6. SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown("""
    <h1>🔬 ResearchGraph</h1>
    <p style="color:#8FA3BF;font-size:11px;letter-spacing:1px;">
        SCIENTIFIC KNOWLEDGE PLATFORM
    </p>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown(
        '<p class="rg-section">WORKSPACE</p>',
        unsafe_allow_html=True
    )

    page = st.radio(
        "Navigation",
        [
            "Overview",
            "Knowledge Graph",
            "Researchers",
            "Publications",
            "Institutions",
            "Topics"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown(
        '<p class="rg-section">SYSTEM STATUS</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="rg-status">● API Connected</div>',
        unsafe_allow_html=True
    )

    st.write("")

    st.caption("Database: Neo4j")
    st.caption("Backend: FastAPI")
    st.caption("Frontend: Streamlit")

    st.divider()

    if st.button("↻ Refresh Data", use_container_width=True):

        st.cache_data.clear()

        st.rerun()

    st.caption("ResearchGraph v1.0")
    st.caption("Academic Knowledge Analytics")


# =========================================================
# 7. GLOBAL HEADER
# =========================================================

st.markdown("""
<div class="rg-hero">

    <h1>🔬 ResearchGraph</h1>

    <p>
        Explore scientific knowledge, discover researchers
        and analyze global research connections.
    </p>

</div>
""", unsafe_allow_html=True)


# =========================================================
# 8. OVERVIEW
# =========================================================

if page == "Overview":

    st.markdown(
        '<p class="rg-section">OVERVIEW / ANALYTICS</p>',
        unsafe_allow_html=True
    )

    st.header("Research Overview")

    st.caption(
        "A comprehensive overview of your scientific knowledge graph."
    )

    # KPI CARDS

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Entities",
        format_number(total_nodes)
    )

    c2.metric(
        "Total Relationships",
        format_number(stats["relations"])
    )

    c3.metric(
        "Researchers",
        format_number(stats["researchers"])
    )

    c4.metric(
        "Publications",
        format_number(stats["publications"])
    )

    st.write("")

    c5, c6, c7, c8 = st.columns(4)

    c5.metric(
        "Institutions",
        format_number(stats["institutions"])
    )

    c6.metric(
        "Research Topics",
        format_number(stats["themes"])
    )

    c7.metric(
        "Graph Nodes",
        format_number(total_nodes)
    )

    c8.metric(
        "Graph Edges",
        format_number(total_edges)
    )

    st.divider()

    left, right = st.columns(2)

    # ENTITY DISTRIBUTION

    with left:

        st.subheader("Entity Distribution")

        entity_names = [
            "Researchers",
            "Publications",
            "Institutions",
            "Topics"
        ]

        entity_values = [
            stats["researchers"],
            stats["publications"],
            stats["institutions"],
            stats["themes"]
        ]

        entity_colors = [
            COLORS["Chercheur"],
            COLORS["Publication"],
            COLORS["Institution"],
            COLORS["Thematique"]
        ]

        fig = go.Figure(
            go.Pie(
                labels=entity_names,
                values=entity_values,
                hole=0.65,
                marker=dict(
                    colors=entity_colors,
                    line=dict(color=BG, width=3)
                ),
                textinfo="label+percent",
                hovertemplate=(
                    "%{label}<br>"
                    "Total: %{value:,}<br>"
                    "%{percent}<extra></extra>"
                )
            )
        )

        fig.update_layout(
            **chart_layout(370)
        )

        fig.update_layout(
            annotations=[
                dict(
                    text=f"{total_nodes:,}<br><sup>Nodes</sup>",
                    x=0.5,
                    y=0.5,
                    showarrow=False,
                    font=dict(size=21, color=TEXT)
                )
            ]
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # RELATION DISTRIBUTION

    with right:

        st.subheader("Relationship Distribution")

        relation_data = stats["relation_details"]

        fig = go.Figure(
            go.Bar(
                x=list(relation_data.keys()),
                y=list(relation_data.values()),
                marker=dict(
                    color=[
                        RELATION_COLORS.get(k, "#64748B")
                        for k in relation_data.keys()
                    ]
                ),
                text=[
                    format_number(v)
                    for v in relation_data.values()
                ],
                textposition="outside",
                hovertemplate=(
                    "%{x}<br>Total: %{y:,}<extra></extra>"
                )
            )
        )

        fig.update_layout(
            **chart_layout(370)
        )

        fig.update_layout(
            yaxis_title="Number of relationships"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()

    st.subheader("Relationship Summary")

    relation_df = pd.DataFrame([
        {
            "Relationship": key,
            "Total": value,
            "Percentage": (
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
# 9. KNOWLEDGE GRAPH
# =========================================================

elif page == "Knowledge Graph":

    st.markdown(
        '<p class="rg-section">EXPLORATION / NETWORK</p>',
        unsafe_allow_html=True
    )

    st.header("Interactive Knowledge Graph")

    st.caption(
        "Explore connections between researchers, publications, "
        "institutions and research topics."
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

    col1, col2 = st.columns(2)

    with col1:

        selected_nodes = st.multiselect(
            "Entity Types",
            node_types,
            default=node_types
        )

    with col2:

        selected_relations = st.multiselect(
            "Relationship Types",
            relation_types,
            default=relation_types
        )

    max_edges = st.slider(
        "Maximum relationships to display",
        min_value=50,
        max_value=1000,
        value=300,
        step=50
    )

    filtered_edges = [
        edge for edge in edges
        if edge["type"] in selected_relations
    ]

    filtered_edges = filtered_edges[:max_edges]

    node_lookup = {
        node["id"]: node
        for node in nodes
    }

    selected_ids = {
        node_id
        for edge in filtered_edges
        for node_id in (
            edge["source"],
            edge["target"]
        )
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
            "No relationships match the selected filters."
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

        # Circular layout does not require SciPy.

        positions = nx.circular_layout(G)

        fig = go.Figure()

        # RELATIONSHIP LINES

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
                                relation,
                                "#64748B"
                            ),
                            width=1.1
                        ),
                        name=relation,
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
                    name=node_type,
                    marker=dict(
                        size=12,
                        color=COLORS.get(
                            node_type,
                            "#64748B"
                        ),
                        line=dict(
                            width=1.2,
                            color="#E5EDF8"
                        ),
                        opacity=0.9
                    ),
                    text=[
                        n.get("display_label", "Unknown")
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
                        "ID: %{customdata[0]}<br>"
                        "Type: %{customdata[1]}"
                        "<extra></extra>"
                    )
                )
            )

        fig.update_layout(
            **chart_layout(
                680,
                "Scientific Research Network"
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

        # GRAPH METRICS

        m1, m2, m3 = st.columns(3)

        m1.metric(
            "Visible Entities",
            format_number(len(selected_node_data))
        )

        m2.metric(
            "Visible Relationships",
            format_number(len(visible_edges))
        )

        m3.metric(
            "Entity Types",
            format_number(len(selected_nodes))
        )

        st.caption(
            "Zoom, pan and hover over nodes to explore the network."
        )


# =========================================================
# 10. RESEARCHERS
# =========================================================

elif page == "Researchers":

    st.markdown(
        '<p class="rg-section">DATABASE / RESEARCHERS</p>',
        unsafe_allow_html=True
    )

    st.header("Researchers Directory")

    researchers = get_nodes_by_type(
        nodes,
        "Chercheur"
    )

    col1, col2 = st.columns([3, 1])

    with col1:

        search = st.text_input(
            "Search researchers",
            placeholder="Enter researcher name..."
        )

    with col2:

        st.metric(
            "Researchers",
            format_number(len(researchers))
        )

    results = [
        node for node in researchers
        if search.lower() in str(
            node.get("display_label", "")
        ).lower()
    ]

    df = make_dataframe(
        [
            {
                "Name": n.get("display_label"),
                "ID": n.get("properties", {}).get("id"),
                "Source": n.get("properties", {}).get("id_source")
            }
            for n in results
        ],
        ["Name", "ID", "Source"]
    )

    st.caption(
        f"Showing {len(results):,} matching researchers."
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        height=550
    )


# =========================================================
# 11. PUBLICATIONS
# =========================================================

elif page == "Publications":

    st.markdown(
        '<p class="rg-section">DATABASE / PUBLICATIONS</p>',
        unsafe_allow_html=True
    )

    st.header("Scientific Publications")

    publications = get_nodes_by_type(
        nodes,
        "Publication"
    )

    search = st.text_input(
        "Search publications",
        placeholder="Enter publication title..."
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
                "Title": n.get("display_label"),
                "Year": n.get("properties", {}).get(
                    "publication_year"
                ),
                "Citations": n.get("properties", {}).get(
                    "cited_by_count"
                ),
                "DOI": n.get("properties", {}).get("doi")
            }
            for n in results
        ],
        ["Title", "Year", "Citations", "DOI"]
    )

    if not df.empty:

        df["Year"] = pd.to_numeric(
            df["Year"],
            errors="coerce"
        )

        df["Citations"] = pd.to_numeric(
            df["Citations"],
            errors="coerce"
        )

        df = df.sort_values(
            "Citations",
            ascending=False,
            na_position="last"
        )

    st.metric(
        "Publications",
        format_number(len(publications))
    )

    st.caption(
        f"{len(results):,} matching publications."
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

    st.markdown(
        '<p class="rg-section">DATABASE / INSTITUTIONS</p>',
        unsafe_allow_html=True
    )

    st.header("Research Institutions")

    institutions = get_nodes_by_type(
        nodes,
        "Institution"
    )

    search = st.text_input(
        "Search institutions",
        placeholder="Enter institution name..."
    )

    results = [
        node for node in institutions
        if search.lower() in str(
            node.get("display_label", "")
        ).lower()
    ]

    df = make_dataframe(
        [
            {
                "Institution": n.get("display_label"),
                "ID": n.get("properties", {}).get("id")
            }
            for n in results
        ],
        ["Institution", "ID"]
    )

    st.metric(
        "Institutions",
        format_number(len(institutions))
    )

    st.caption(
        f"{len(results):,} matching institutions."
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        height=550
    )


# =========================================================
# 13. TOPICS
# =========================================================

elif page == "Topics":

    st.markdown(
        '<p class="rg-section">DATABASE / RESEARCH TOPICS</p>',
        unsafe_allow_html=True
    )

    st.header("Research Topics")

    topics = get_nodes_by_type(
        nodes,
        "Thematique"
    )

    search = st.text_input(
        "Search topics",
        placeholder="Enter topic name..."
    )

    results = [
        node for node in topics
        if search.lower() in str(
            node.get("display_label", "")
        ).lower()
    ]

    df = make_dataframe(
        [
            {
                "Topic": n.get("display_label"),
                "ID": n.get("properties", {}).get("id")
            }
            for n in results
        ],
        ["Topic", "ID"]
    )

    st.metric(
        "Research Topics",
        format_number(len(topics))
    )

    st.caption(
        f"{len(results):,} matching topics."
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        height=550
    )


# =========================================================
# 14. FOOTER
# =========================================================

st.divider()

st.markdown("""
<div class="rg-footer">

    <b>ResearchGraph</b>

    <br>

    Scientific Knowledge Graph & Research Analytics

    <br>

    Powered by Neo4j · FastAPI · Streamlit · Plotly

</div>
""", unsafe_allow_html=True)
