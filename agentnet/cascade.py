"""Cascading behavior: the networked coordination game and the linear threshold model
(Games and Cascading Behavior in Networks lectures).

Each agent chooses behavior A = "accept the false claim" or B = "reject it".
On every reading link the two agents play a coordination game:
    both A -> payoff a,  both B -> payoff b,  mismatch -> 0.
An agent whose fraction p of sources use A earns p*d*a for A and (1-p)*d*b for B,
so A is the better choice exactly when p >= q = b / (a + b)   (threshold formula).

Linear threshold model: start from a seed set of initial adopters (the hallucinating
agents); in each unit step every other agent switches B -> A if at least a fraction q
of its sources use A; stop when no one switches. If everyone ends up with A, the seeds
caused a COMPLETE CASCADE at threshold q.

Verifiers are agents that fact-check and never switch to A.
"""


def q_from_payoffs(a, b):
    """Threshold formula from the lecture: q = b / (a + b)."""
    if a <= 0 or b <= 0:
        raise ValueError("payoffs a and b must be positive")
    return b / (a + b)


def _threshold(q, v):
    return q[v] if isinstance(q, dict) else q


def run_cascade(G, seeds, q, verifiers=(), max_steps=1000):
    """Synchronous linear threshold model.

    q may be one number for everyone, or a dict {agent: q_v} for heterogeneous
    thresholds (lecture extension: node-specific payoffs a_v, b_v).

    Returns dict: adopters (set using A at the end), history (new adopters per step,
    step 0 = initial adopters), steps, fraction, complete (complete cascade?).
    """
    verifiers = set(verifiers)
    for v in G.nodes():
        t = _threshold(q, v)
        if not 0 < t <= 1:
            raise ValueError("every threshold q must be in (0, 1]")
    for s in seeds:
        if s not in G:
            raise KeyError(f"seed agent {s!r} not in network")

    adopters = set(seeds) - verifiers
    history = [set(adopters)]
    for _ in range(max_steps):
        switch = set()
        for v in G.nodes():
            if v in adopters or v in verifiers:
                continue
            sources = list(G.predecessors(v))
            if not sources:
                continue
            p = sum(1 for u in sources if u in adopters) / len(sources)
            if p >= _threshold(q, v):
                switch.add(v)
        if not switch:
            break
        adopters |= switch
        history.append(switch)

    n = G.number_of_nodes()
    return {
        "adopters": adopters,
        "history": history,
        "steps": len(history) - 1,
        "fraction": len(adopters) / n if n else 0.0,
        "complete": len(adopters) == n - len(verifiers & set(G.nodes())),
    }


def cluster_density(G, S):
    """A cluster of density p: every member has at least a p fraction of its
    neighbors (here: its sources) inside the set. Returns the largest such p."""
    S = set(S)
    vals = [sum(1 for u in G.predecessors(v) if u in S) / G.in_degree(v)
            for v in S if G.in_degree(v)]
    return min(vals) if vals else 1.0


def blocking_cluster(G, result, verifiers=()):
    """Clusters are the only obstacles to cascades (Claim, part II): if the cascade
    is not complete, the agents still using B form a cluster of density > 1 - q.
    Verifiers always use B, so they count as part of that cluster.
    Returns (agents still using B, excluding verifiers; density)."""
    holdouts = set(G.nodes()) - result["adopters"]
    clean = holdouts - set(verifiers)
    vals = [sum(1 for u in G.predecessors(v) if u in holdouts) / G.in_degree(v)
            for v in clean if G.in_degree(v)]
    return clean, (min(vals) if vals else 1.0)
