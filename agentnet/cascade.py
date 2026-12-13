"""Threshold cascade model (Easley & Kleinberg, Networks, Crowds, and Markets, Ch. 19)
applied to hallucinations spreading between AI agents.

Each agent is either CLEAN or CORRUPTED (it has accepted a false claim).
An agent switches to CORRUPTED when at least a fraction q of the agents it reads from
(its in-neighbors) are corrupted. q models how skeptical agents are:
low q = gullible agents, high q = agents need many sources to agree before believing.

Verifier agents fact-check everything and never become corrupted.
"""


def run_cascade(G, seeds, q, verifiers=(), max_rounds=1000):
    """Run a synchronous threshold cascade.

    Returns a dict with:
      corrupted  - set of corrupted agents at the end
      history    - list of sets: agents newly corrupted in each round (round 0 = seeds)
      rounds     - number of rounds until no change
      fraction   - corrupted / total agents
      complete   - True if every non-verifier agent ended corrupted
    """
    if not 0 < q <= 1:
        raise ValueError("threshold q must be in (0, 1]")
    verifiers = set(verifiers)
    for s in seeds:
        if s not in G:
            raise KeyError(f"seed agent {s!r} not in network")
    corrupted = set(seeds) - verifiers
    history = [set(corrupted)]

    for _ in range(max_rounds):
        newly = set()
        for v in G.nodes():
            if v in corrupted or v in verifiers:
                continue
            sources = list(G.predecessors(v))
            if not sources:
                continue
            bad = sum(1 for u in sources if u in corrupted)
            if bad / len(sources) >= q:
                newly.add(v)
        if not newly:
            break
        corrupted |= newly
        history.append(newly)

    n = G.number_of_nodes()
    return {
        "corrupted": corrupted,
        "history": history,
        "rounds": len(history) - 1,
        "fraction": len(corrupted) / n if n else 0.0,
        "complete": len(corrupted) == n - len(verifiers & set(G.nodes())),
    }


def cluster_density(G, S):
    """Density of a set S (Easley & Kleinberg definition, directed version):
    the minimum, over members of S that have sources, of the fraction of their
    sources that are also in S."""
    S = set(S)
    vals = []
    for v in S:
        preds = list(G.predecessors(v))
        if preds:
            vals.append(sum(1 for u in preds if u in S) / len(preds))
    return min(vals) if vals else 1.0


def blocking_cluster(G, result, verifiers=()):
    """The set of clean (non-verifier) agents that stopped the cascade, and its density.

    Cascade theorem: a cascade stops before reaching everyone iff the remaining agents
    contain a cluster of density > 1 - q. Verifiers count as 'remaining' for their
    neighbors because they never flip, so we measure the clean agents' density against
    clean agents plus verifiers.
    """
    clean = set(G.nodes()) - result["corrupted"] - set(verifiers)
    shield = clean | set(verifiers)
    vals = []
    for v in clean:
        preds = list(G.predecessors(v))
        if preds:
            vals.append(sum(1 for u in preds if u in shield) / len(preds))
    return clean, (min(vals) if vals else 1.0)
