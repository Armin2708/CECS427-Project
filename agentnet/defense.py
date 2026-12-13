"""Strategies for choosing which agents become verifiers (fact-checkers).

Given a budget of k verifiers, where should they go to limit the cascade?
"""
import random

import networkx as nx

from .cascade import run_cascade


def place_verifiers(G, k, strategy, seeds=(), q=0.5, rng_seed=0):
    candidates = [v for v in G.nodes() if v not in set(seeds)]
    k = min(k, len(candidates))
    if k <= 0:
        return []

    if strategy == "none":
        return []
    if strategy == "random":
        return random.Random(rng_seed).sample(candidates, k)
    if strategy == "out_degree":
        # agents whose output is read by the most other agents
        return sorted(candidates, key=lambda v: (-G.out_degree(v), str(v)))[:k]
    if strategy == "betweenness":
        # agents that sit on the most shortest paths (information brokers)
        bc = nx.betweenness_centrality(G, seed=rng_seed)
        return sorted(candidates, key=lambda v: (-bc[v], str(v)))[:k]
    if strategy == "greedy":
        return greedy(G, k, seeds, q, candidates)
    raise ValueError(f"unknown strategy: {strategy}")


def greedy(G, k, seeds, q, candidates=None):
    """Greedy: repeatedly add the verifier that most reduces the final cascade size.
    Uses the actual seeds, so it is the best-informed (and slowest) strategy."""
    candidates = list(candidates if candidates is not None else G.nodes())
    # only agents that would otherwise be corrupted are worth protecting
    chosen = []
    for _ in range(k):
        base = run_cascade(G, seeds, q, chosen)["corrupted"]
        pool = [v for v in candidates if v in base and v not in chosen and v not in set(seeds)]
        if not pool:
            break
        best, best_size = None, None
        for v in pool:
            size = len(run_cascade(G, seeds, q, chosen + [v])["corrupted"])
            if best_size is None or size < best_size or (size == best_size and str(v) < str(best)):
                best, best_size = v, size
        chosen.append(best)
    return chosen


STRATEGIES = ["none", "random", "out_degree", "betweenness", "greedy"]
