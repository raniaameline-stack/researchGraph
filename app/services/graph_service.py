
from app.database.connection import driver, NEO4J_DATABASE


def get_graph_data(skip=0, limit=100):

    nodes_query = """
    MATCH (n)
    RETURN
        elementId(n) AS node_id,
        labels(n) AS node_labels,
        properties(n) AS node_properties
    ORDER BY node_id
    SKIP $skip
    LIMIT $limit
    """

    edges_query = """
    MATCH (a)-[r]->(b)
    WHERE elementId(a) IN $node_ids
       OR elementId(b) IN $node_ids
    RETURN
        elementId(r) AS relation_id,
        elementId(a) AS source_id,
        elementId(b) AS target_id,
        type(r) AS relation_type,
        properties(r) AS relation_properties
    ORDER BY relation_id
    """

    with driver.session(database=NEO4J_DATABASE) as session:

        total_nodes = session.run("""
            MATCH (n)
            RETURN count(n) AS total
        """).single()["total"]

        total_edges = session.run("""
            MATCH ()-[r]->()
            RETURN count(r) AS total
        """).single()["total"]

        node_records = list(session.run(
            nodes_query,
            skip=skip,
            limit=limit
        ))

        nodes = []

        for record in node_records:

            properties = dict(record["node_properties"])
            labels = record["node_labels"]
            node_id = record["node_id"]

            display_label = (
                properties.get("name")
                or properties.get("title")
                or properties.get("id")
                or node_id
            )

            nodes.append({
                "id": node_id,
                "labels": labels,
                "display_label": display_label,
                "properties": properties
            })

        node_ids = [node["id"] for node in nodes]

        edges = []

        if node_ids:

            edge_records = session.run(
                edges_query,
                node_ids=node_ids
            )

            for record in edge_records:

                edges.append({
                    "id": record["relation_id"],
                    "source": record["source_id"],
                    "target": record["target_id"],
                    "type": record["relation_type"],
                    "properties": dict(record["relation_properties"])
                })

    return {
        "total_nodes": total_nodes,
        "total_edges": total_edges,
        "returned_nodes": len(nodes),
        "returned_edges": len(edges),
        "skip": skip,
        "limit": limit,
        "nodes": nodes,
        "edges": edges
    }
