"""Link analysis on the agent network (The Web, Link Analysis and Web Search lecture).

Both algorithms are written exactly as the lecture's update rules, using the
Principle of Repeated Improvement.

Edge u -> v means v reads u, so a link "points" from a source to its reader.
  * authority(v): v reads many good hubs  (an aggregator, e.g. Memory, Writer)
  * hub(u):       u feeds many good authorities (a key source, e.g. a search agent)
  * PageRank:     importance that flows along the reading links (where information pools)
"""


def hits(G, k=20):
    """HITS: start all scores at 1; k times apply the Authority Update Rule, then the
    Hub Update Rule, then normalize each set of scores to sum to 1."""
    nodes = list(G.nodes())
    auth = {p: 1.0 for p in nodes}
    hub = {p: 1.0 for p in nodes}
    for _ in range(k):
        # Authority Update Rule: auth(p) = sum of hub scores of pages pointing to p
        auth = {p: sum(hub[q] for q in G.predecessors(p)) for p in nodes}
        # Hub Update Rule: hub(p) = sum of authority scores of pages p points to
        hub = {p: sum(auth[q] for q in G.successors(p)) for p in nodes}
        sa, sh = sum(auth.values()) or 1.0, sum(hub.values()) or 1.0
        auth = {p: v / sa for p, v in auth.items()}
        hub = {p: v / sh for p, v in hub.items()}
    return hub, auth


def pagerank(G, s=0.85, k=100):
    """Scaled PageRank. Start every node at 1/n. Each step:
    Basic PageRank Update Rule (divide your PageRank equally over your out-links;
    a node with no out-links keeps it), then scale everything by s and give each
    node (1 - s)/n. With s = 1 this is the basic rule."""
    nodes = list(G.nodes())
    n = len(nodes)
    pr = {v: 1.0 / n for v in nodes}
    for _ in range(k):
        new = {v: 0.0 for v in nodes}
        for u in nodes:
            outs = list(G.successors(u))
            if outs:
                share = pr[u] / len(outs)
                for v in outs:
                    new[v] += share
            else:
                new[u] += pr[u]
        pr = {v: s * new[v] + (1 - s) / n for v in nodes}
    return pr


def top(scores, k=5):
    return sorted(scores.items(), key=lambda kv: (-kv[1], str(kv[0])))[:k]
