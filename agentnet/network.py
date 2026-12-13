"""Building multi-agent networks.

Convention used everywhere in AgentNet:
    A directed edge u -> v means "agent v consumes (reads) agent u's output".
So the in-neighbors of v are the agents whose outputs v relies on.
"""
import csv
import random

import networkx as nx


def load_edge_list(path):
    """Load a directed agent network from a CSV file with columns: source,target[,role_source,role_target]."""
    G = nx.DiGraph()
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            u, v = row["source"].strip(), row["target"].strip()
            G.add_edge(u, v)
            if row.get("source_role"):
                G.nodes[u]["role"] = row["source_role"].strip()
            if row.get("target_role"):
                G.nodes[v]["role"] = row["target_role"].strip()
    return G


def _to_directed(UG, seed, reciprocal=0.5):
    """Turn an undirected graph into a directed one.
    Each undirected edge becomes two-way with probability `reciprocal`,
    otherwise a single random direction."""
    rng = random.Random(seed)
    G = nx.DiGraph()
    G.add_nodes_from(UG.nodes())
    for u, v in UG.edges():
        if rng.random() < reciprocal:
            G.add_edge(u, v)
            G.add_edge(v, u)
        elif rng.random() < 0.5:
            G.add_edge(u, v)
        else:
            G.add_edge(v, u)
    return nx.relabel_nodes(G, {n: f"A{n}" for n in G.nodes()})


def generate(kind, n=100, seed=0, p=0.05, m=2, k=4, beta=0.1, reciprocal=0.5):
    """Generate a random agent network.

    kind:
      'er' - Erdos-Renyi G(n, p): agents connected at random
      'ba' - Barabasi-Albert (m edges per new node): a few 'hub' agents many others rely on
      'ws' - Watts-Strogatz (k neighbors, rewiring beta): clustered teams with a few shortcuts
    """
    if kind == "er":
        UG = nx.gnp_random_graph(n, p, seed=seed)
    elif kind == "ba":
        UG = nx.barabasi_albert_graph(n, m, seed=seed)
    elif kind == "ws":
        UG = nx.watts_strogatz_graph(n, k, beta, seed=seed)
    else:
        raise ValueError(f"unknown network kind: {kind}")
    return _to_directed(UG, seed, reciprocal)


def summary(G):
    """Basic network-structure measurements."""
    UG = G.to_undirected()
    n, e = G.number_of_nodes(), G.number_of_edges()
    return {
        "agents": n,
        "edges": e,
        "density": round(nx.density(G), 4),
        "avg_in_degree": round(e / n, 2) if n else 0,
        "clustering": round(nx.average_clustering(UG), 3),
        "weakly_connected_components": nx.number_weakly_connected_components(G),
        "strongly_connected_components": nx.number_strongly_connected_components(G),
    }


def shortest_contamination_path(G, source, target):
    """BFS shortest path along which an error at `source` could reach `target`."""
    try:
        return nx.shortest_path(G, source, target)
    except (nx.NetworkXNoPath, nx.NodeNotFound):
        return None
