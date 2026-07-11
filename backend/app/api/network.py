from fastapi import APIRouter
from app.core.envelope import wrap
from app.core.network_stats import build_network_graph
from app.core.database import get_db
import networkx as nx
import community as community_louvain
import json

router = APIRouter(prefix="/api/network", tags=["network"])

@router.get("/graph")
def get_graph(entity: str = None):
    """
    Returns nodes and edges for rendering in Cytoscape.js.
    If entity is provided, returns its egocentric 2-hop neighborhood.
    Otherwise, returns the active organized crime network components.
    """
    try:
        graph_data = build_network_graph(entity)
        return wrap(
            result=graph_data,
            method="NetworkX Bipartite Graph Analysis",
            evidence=["FIR accused associations", "Linked bank account transfers"]
        )
    except Exception as e:
        return wrap(
            result={"elements": [], "error": str(e)},
            method="NetworkX Bipartite Graph Analysis"
        )

@router.get("/communities")
def detect_communities():
    """
    Identifies candidate organized crime rings using Louvain Community Detection.
    Summarizes each group's members, kingpin, associated cases, and financial links.
    """
    try:
        # We reuse our network building logic
        db = get_db()
        
        # Load the graph elements
        res = build_network_graph()
        elements = res.get("elements", [])
        
        # Reconstruct graph from elements to run community analysis
        G = nx.Graph()
        node_details = {}
        
        for el in elements:
            data = el["data"]
            if "source" in data:
                G.add_edge(data["source"], data["target"], type=data.get("type", "link"))
            else:
                G.add_node(data["id"])
                node_details[data["id"]] = data
                
        # If empty graph
        if len(G) == 0:
            return wrap(result=[], method="Louvain Community Detection")
            
        # Run Louvain
        try:
            partition = community_louvain.best_partition(G)
            betweenness = nx.betweenness_centrality(G)
        except Exception:
            partition = {n: 0 for n in G.nodes()}
            betweenness = {n: 0.0 for n in G.nodes()}
            
        # Group nodes by community
        community_groups = {}
        for node, comm_id in partition.items():
            if comm_id not in community_groups:
                community_groups[comm_id] = []
            community_groups[comm_id].append(node)
            
        # Format communities
        groups_list = []
        for comm_id, nodes in community_groups.items():
            accused_nodes = [n for n in nodes if node_details.get(n, {}).get("type") == "accused"]
            incident_nodes = [n for n in nodes if node_details.get(n, {}).get("type") == "incident"]
            account_nodes = [n for n in nodes if node_details.get(n, {}).get("type") == "account"]
            
            # Skip small communities that don't represent organized rings
            if len(accused_nodes) < 2 or len(incident_nodes) < 2:
                continue
                
            # Find the kingpin (node with highest betweenness centrality among accused)
            kingpin = None
            max_bet = -1.0
            for a in accused_nodes:
                bet_val = betweenness.get(a, 0.0)
                if bet_val > max_bet:
                    max_bet = bet_val
                    kingpin = a
                    
            kingpin_name = node_details.get(kingpin, {}).get("label", "Unknown") if kingpin else "Unknown"
            
            # Summarize crime heads
            crime_heads = {}
            total_value = 0.0
            for inc in incident_nodes:
                details = node_details.get(inc, {})
                ch = details.get("crime_head", "unknown")
                crime_heads[ch] = crime_heads.get(ch, 0) + 1
                total_value += details.get("property_value", 0.0)
                
            top_crime = max(crime_heads, key=crime_heads.get) if crime_heads else "unknown"
            
            # Format accused list
            members = []
            for a in accused_nodes:
                det = node_details.get(a, {})
                members.append({
                    "id": a,
                    "name": det.get("label", a),
                    "role": "Kingpin (High Centrality)" if a == kingpin else "Associate",
                    "rowdy_sheeter": det.get("rowdy_sheeter", False),
                    "centrality": round(betweenness.get(a, 0.0), 4)
                })
                
            # Evidence detail
            evidence_desc = f"Community contains {len(accused_nodes)} co-offenders linked across {len(incident_nodes)} incidents (primarily {top_crime.replace('_', ' ')})."
            
            groups_list.append({
                "community_id": comm_id,
                "kingpin_id": kingpin,
                "kingpin_name": kingpin_name,
                "primary_crime": top_crime,
                "total_cases": len(incident_nodes),
                "total_accounts": len(account_nodes),
                "total_value": round(total_value, 2),
                "members": sorted(members, key=lambda x: x["centrality"], reverse=True),
                "incident_ids": incident_nodes[:10],  # sample list
                "recommended_action": {
                    "text": f"Initiate joint interrogation of {kingpin_name} and associates under BNS 61 (Criminal Conspiracy). Subpoena bank account records for the {len(account_nodes)} identified financial nodes.",
                    "target": {"kingpin": kingpin_name, "community": comm_id},
                    "basis": f"Louvain community modularity detection identified dense co-offending subgraph of size {len(nodes)}."
                }
            })
            
        # Sort groups by size of members descending
        groups_list.sort(key=lambda x: len(x["members"]), reverse=True)
            
        return wrap(
            result=groups_list,
            method="Louvain Modularity Cluster Partition",
            evidence=["Modularity partitioning on co-accused & transaction graph"]
        )
    except Exception as e:
        return wrap(
            result={"error": str(e)},
            method="Louvain Modularity Cluster Partition"
        )
