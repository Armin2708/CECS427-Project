"""Where to place k verifier (fact-checking) agents.

Strategies and the lecture each comes from
  random       baseline
  degree       Graphs: hubs = high-degree nodes (here: agents read by the most others)
  betweenness  Strong & Weak Ties: agents carrying the most shortest-path "flow"
  pagerank     Link Analysis: scaled PageRank (where information pools)
  hub          Link Analysis: HITS hub score (sources that feed many aggregators)
  authority    Link Analysis: HITS authority score (aggregators that read many sources)
  greedy       simulation-based, in the spirit of Kempe, Kleinberg & Tardos (2003);
               it knows the seeds, so it is a best-case benchmark
"""
import random

import networkx as nx

from .cascade import run_cascade
from .linkanalysis import hits, pagerank

STRATEGIES = ["none", "random", "degree", "betweenness", "pagerank", "hub", "authority", "greedy"]


def _rank(candidates, score, k):
    return sorted(candidates, key=lambda v: (-score[v], str(v)))[:k]


def place_verifiers(G, k, strategy, seeds=(), q=0.5, rng_seed=0):
    seeds = set(seeds)
    candidates = [v for v in G.nodes() if v not in seeds]
    k = min(k, len(candidates))
    if k <= 0 or strategy == "none":
        return []
    if strategy == "random":
        return random.Random(rng_seed).sample(candidates, k)
    if strategy == "degree":
        return _rank(candidates, dict(G.out_degree()), k)
    if strategy == "betweenness":
        return _rank(candidates, nx.betweenness_centrality(G), k)
    if strategy == "pagerank":
        return _rank(candidates, pagerank(G), k)
    if strategy in ("hub", "authority"):
        hub, auth = hits(G)
        return _rank(candidates, hub if strategy == "hub" else auth, k)
    if strategy == "greedy":
        return greedy(G, k, seeds, q, candidates)
    raise ValueError(f"unknown strategy: {strategy}")


def greedy(G, k, seeds, q, candidates=None):
    """Repeatedly add the verifier that most reduces the final number of adopters."""
    candidates = list(candidates if candidates is not None else G.nodes())
    chosen = []
    for _ in range(k):
        base = run_cascade(G, seeds, q, chosen)["adopters"]
        pool = [v for v in candidates if v in base and v not in chosen and v not in seeds]
        if not pool:
            break
        best = min(pool, key=lambda v: (len(run_cascade(G, seeds, q, chosen + [v])["adopters"]), str(v)))
        chosen.append(best)
    return chosen
