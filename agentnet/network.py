"""Graph representation and structure analysis.

Course topics used here
  * Graphs: directed graphs, paths, BFS layers, connectivity, components,
    Erdos-Renyi G(n, p) random graphs
  * Strong and Weak Ties: local clustering coefficient, neighborhood overlap,
    local bridges, Girvan-Newman (edge betweenness) partitioning
  * The Web / Link Analysis: strongly connected components and the bow-tie structure

Convention used everywhere in AgentNet:
    A directed edge u -> v means "agent v reads (consumes) agent u's output".
So the in-neighbors of v are the agents whose outputs v relies on, and
information (and errors) flow in the direction of the arrows.
"""
import csv
import random
from collections import deque
from itertools import combinations

import networkx as nx


# ---------------------------------------------------------------- building
def load_edge_list(path):
    """Load a directed agent network from a CSV with columns source,target[,source_role,target_role]."""
    G = nx.DiGraph()
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            u, v = row["source"].strip(), row["target"].strip()
            G.add_edge(u, v)
            if row.get("source_role"):
                G.nodes[u]["role"] = row["source_role"].strip()
            if row.get("target_role"):
                G.nodes[v]["role"] = row["target_role"].strip()
    return G


def _to_directed(UG, seed, reciprocal=0.5):
    """Each undirected edge becomes two-way with probability `reciprocal`,
    otherwise one random direction."""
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
    """Random agent networks.
      'er' - Erdos-Renyi G(n, p): every pair linked independently with probability p (Graphs lecture)
      'ba' - Barabasi-Albert: new agents attach to popular ones, so hubs form
      'ws' - Watts-Strogatz: clustered local teams plus a few shortcuts ("small world")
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


# ---------------------------------------------------------------- Graphs lecture
def bfs_layers(G, source):
    """Breadth-first search from `source`, following edge directions.
    Returns a list of layers: layer d = agents at distance d (reachable in d hops).
    For a hallucinating agent, layer d is who could receive its error after d hand-offs."""
    if source not in G:
        raise KeyError(source)
    dist = {source: 0}
    layers = [[source]]
    queue = deque([source])
    while queue:
        u = queue.popleft()
        for v in G.successors(u):
            if v not in dist:
                dist[v] = dist[u] + 1
                if dist[v] == len(layers):
                    layers.append([])
                layers[dist[v]].append(v)
                queue.append(v)
    return layers


def shortest_contamination_path(G, source, target):
    """Shortest directed path (BFS) along which an error at `source` reaches `target`."""
    try:
        return nx.shortest_path(G, source, target)
    except (nx.NetworkXNoPath, nx.NodeNotFound):
        return None


def bow_tie(G):
    """Bow-tie decomposition (Link Analysis lecture, Broder et al.):
    giant SCC, IN (can reach the SCC), OUT (reachable from the SCC), and everything else."""
    sccs = sorted(nx.strongly_connected_components(G), key=len, reverse=True)
    core = set(sccs[0]) if sccs else set()
    if not core:
        return {"scc": set(), "in": set(), "out": set(), "other": set(G.nodes())}
    anyc = next(iter(core))
    reach_from = nx.descendants(G, anyc) | {anyc}
    reach_to = nx.ancestors(G, anyc) | {anyc}
    out = reach_from - core
    inn = reach_to - core
    other = set(G.nodes()) - core - out - inn
    return {"scc": core, "in": inn, "out": out, "other": other}


# ---------------------------------------------------------------- Strong & Weak Ties lecture
def _undirected(G):
    """Ties ignore direction: two agents are tied if either reads the other."""
    return nx.Graph(G.to_undirected())


def local_clustering(G, v):
    """Local clustering coefficient = (edges among v's neighbors) / (n(n-1)/2)."""
    UG = _undirected(G)
    nbrs = list(UG.neighbors(v))
    n = len(nbrs)
    if n < 2:
        return 0.0
    links = sum(1 for a, b in combinations(nbrs, 2) if UG.has_edge(a, b))
    return links / (n * (n - 1) / 2)


def neighborhood_overlap(G, u, v):
    """NO(u, v) = I / T, I = neighbors of both, T = neighbors of at least one
    (not counting u and v themselves). 0 means the tie is a local bridge."""
    UG = _undirected(G)
    nu = set(UG.neighbors(u)) - {v}
    nv = set(UG.neighbors(v)) - {u}
    T = nu | nv
    return len(nu & nv) / len(T) if T else 0.0


def local_bridges(G):
    """Ties whose endpoints have no friends in common: removing one pushes the
    endpoints' distance above 2. These weak ties connect different agent teams."""
    UG = _undirected(G)
    return sorted(tuple(sorted((u, v))) for u, v in UG.edges()
                  if not (set(UG.neighbors(u)) & set(UG.neighbors(v))))


def girvan_newman(G, k=2):
    """Divisive partitioning: repeatedly remove the tie(s) of highest edge betweenness
    until the network splits into at least k groups. Returns (groups, removed ties)."""
    UG = _undirected(G)
    removed = []
    while nx.number_connected_components(UG) < k and UG.number_of_edges():
        eb = nx.edge_betweenness_centrality(UG)
        top = max(eb.values())
        for e, val in eb.items():
            if abs(val - top) < 1e-12:
                UG.remove_edge(*e)
                removed.append(tuple(sorted(e)))
    groups = sorted((sorted(c) for c in nx.connected_components(UG)), key=len, reverse=True)
    return groups, removed


# ---------------------------------------------------------------- summary
def summary(G):
    UG = _undirected(G)
    n, e = G.number_of_nodes(), G.number_of_edges()
    bt = bow_tie(G)
    largest_wcc = max((len(c) for c in nx.weakly_connected_components(G)), default=0)
    return {
        "agents": n,
        "directed_edges": e,
        "avg_sources_per_agent": round(e / n, 2) if n else 0,
        "avg_clustering_coefficient": round(sum(local_clustering(G, v) for v in G) / n, 3) if n else 0,
        "weakly_connected_components": nx.number_weakly_connected_components(G),
        "giant_component_share": round(largest_wcc / n, 3) if n else 0,
        "bow_tie": {k: len(v) for k, v in bt.items()},
        "local_bridges": len(local_bridges(G)),
    }
