"""AgentNet command-line interface.

  python3 -m agentnet info      --data data/aurascan_workflow.csv
  python3 -m agentnet structure --data data/aurascan_workflow.csv --source LitRetriever
  python3 -m agentnet rank      --data data/aurascan_workflow.csv
  python3 -m agentnet simulate  --data data/aurascan_workflow.csv --seeds LitRetriever --a 3 --b 1
  python3 -m agentnet animate   --data data/aurascan_workflow.csv --seeds LitRetriever --q 0.25 --out results/anim_aurascan_cascade.mp4
  python3 -m agentnet animate   --data data/aurascan_workflow.csv --seeds LitRetriever --q 0.25 --verifiers 1 --strategy betweenness --before-after --out results/anim_before_after.mp4
  python3 -m agentnet decide    --data data/aurascan_workflow.csv --agent EvidenceSynth --q 0.50 --out results/anim_agent_decision.mp4
  python3 -m agentnet sweep     --gen ws --n 200 --seeds A0
  python3 -m agentnet compare   --gen ba --n 200 --q 0.25 --verifiers 10
  python3 -m agentnet path      --data data/aurascan_workflow.csv --source LitRetriever --target ContentHub
  python3 -m agentnet herd      --n 20 --acc 0.6
"""
import argparse
import json
import os
import random
import statistics

from . import herding, network
from .cascade import blocking_cluster, q_from_payoffs, run_cascade
from .defense import STRATEGIES, place_verifiers
from .linkanalysis import hits, pagerank, top
from .visualize import (
    animate_agent_decision,
    animate_before_after,
    animate_cascade,
    draw_cascade,
    draw_teams,
    plot_herding,
    plot_strategies,
    plot_threshold_sweep,
)


def _graph(args):
    if args.data:
        return network.load_edge_list(args.data)
    return network.generate(args.gen, n=args.n, seed=args.seed, p=args.p, m=args.m, k=args.k, beta=args.beta)


def _q(args, G):
    """Threshold: from payoffs (q = b/(a+b)) if given, else --q; --role-q overrides by role."""
    q = q_from_payoffs(args.a, args.b) if args.a and args.b else args.q
    if not args.role_q:
        return q, f"{q:.3g}"
    per_role = dict((r.split("=")[0], float(r.split("=")[1])) for r in args.role_q)
    qs = {v: per_role.get(G.nodes[v].get("role"), q) for v in G.nodes()}
    return qs, f"{q:.3g} (role overrides: {per_role})"


def cmd_info(args):
    G = _graph(args)
    print(json.dumps(network.summary(G), indent=2))
    hubs = sorted(G.nodes(), key=lambda v: -G.out_degree(v))[:5]
    print("Highest out-degree (most-read) agents:", ", ".join(f"{v}({G.out_degree(v)})" for v in hubs))


def cmd_structure(args):
    G = _graph(args)
    if args.source:
        print(f"BFS layers from {args.source} (who can receive its error after d hand-offs):")
        for d, layer in enumerate(network.bfs_layers(G, args.source)):
            print(f"  distance {d}: {', '.join(sorted(map(str, layer)))}")
    bt = network.bow_tie(G)
    print("Bow-tie:", {k: len(v) for k, v in bt.items()})
    cc = sorted(((network.local_clustering(G, v), v) for v in G), reverse=True)
    print("Highest clustering coefficient:", ", ".join(f"{v}({c:.2f})" for c, v in cc[:5]))
    lb = network.local_bridges(G)
    print(f"Local bridges (neighborhood overlap 0): {len(lb)}")
    for u, v in lb[:10]:
        print(f"  {u} -- {v}")
    groups, removed = network.girvan_newman(G, args.groups)
    print(f"Girvan-Newman into {len(groups)} groups (removed {len(removed)} ties):")
    for i, g in enumerate(groups):
        print(f"  team {i + 1}: {', '.join(map(str, g))}")
    if args.out:
        draw_teams(G, groups, lb, args.out)
        print("Saved figure:", args.out)


def cmd_rank(args):
    G = _graph(args)
    hub, auth = hits(G, args.steps)
    pr = pagerank(G, args.s)
    for name, sc in [("Scaled PageRank (s=%.2f)" % args.s, pr), ("HITS hub", hub), ("HITS authority", auth)]:
        print(f"{name}: " + ", ".join(f"{v} {x:.3f}" for v, x in top(sc, 5)))


def cmd_simulate(args):
    G = _graph(args)
    q, qtxt = _q(args, G)
    qnum = q if not isinstance(q, dict) else args.q
    verifiers = place_verifiers(G, args.verifiers, args.strategy, args.seeds, qnum, args.seed)
    res = run_cascade(G, args.seeds, q, verifiers)
    print(f"Agents: {G.number_of_nodes()}  Initial adopters: {args.seeds}  q = {qtxt}")
    print(f"Verifiers ({args.strategy if verifiers else 'none'}): {verifiers}")
    for i, step in enumerate(res["history"]):
        names = sorted(map(str, step))
        print(f"  step {i}: +{len(step):3d}  {names[:12]}{' ...' if len(names) > 12 else ''}")
    print(f"Adopted false claim: {len(res['adopters'])}/{G.number_of_nodes()} ({res['fraction']:.1%}) "
          f"after {res['steps']} steps; complete cascade: {res['complete']}")
    clean, dens = blocking_cluster(G, res, verifiers)
    if clean and not isinstance(q, dict):
        print(f"Blocking cluster: {len(clean)} agents, density {dens:.2f} > 1 - q = {1 - q:.2f}")
    if args.out:
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        draw_cascade(G, res, args.seeds, verifiers, args.out)
        print("Saved figure:", args.out)
    if getattr(args, "animate", None):
        animate_cascade(G, res, args.seeds, verifiers, args.animate, fps=args.fps)
        print("Saved animation:", args.animate)


def cmd_animate(args):
    G = _graph(args)
    q, qtxt = _q(args, G)
    qnum = q if not isinstance(q, dict) else args.q
    verifiers = place_verifiers(G, args.verifiers, args.strategy, args.seeds, qnum, args.seed)
    if args.before_after:
        res_before = run_cascade(G, args.seeds, q, ())
        res_after = run_cascade(G, args.seeds, q, verifiers)
        animate_before_after(
            G, res_before, res_after, args.seeds, verifiers, args.out,
            strategy=args.strategy if verifiers else "none",
            title=args.title or f"AuraScan Cascade: Before vs. After Verifier (q = {qtxt})",
            fps=args.fps,
        )
        print(f"Before: {len(res_before['adopters'])}/{G.number_of_nodes()} in {res_before['steps']} steps | "
              f"After ({args.strategy}: {verifiers}): {len(res_after['adopters'])}/{G.number_of_nodes()} in {res_after['steps']} steps")
    else:
        res = run_cascade(G, args.seeds, q, verifiers)
        animate_cascade(
            G, res, args.seeds, verifiers, args.out,
            title=args.title or f"Hallucination Cascade Step by Step (q = {qtxt})",
            fps=args.fps,
        )
        print(f"Adopted false claim: {len(res['adopters'])}/{G.number_of_nodes()} ({res['fraction']:.1%}) in {res['steps']} steps")
    print("Saved animation:", args.out)


def cmd_decide(args):
    if args.sources:
        sources = list(args.sources)
    elif args.data:
        G = network.load_edge_list(args.data)
        if args.agent not in G:
            raise KeyError(f"agent {args.agent!r} not in network")
        sources = sorted(G.predecessors(args.agent))
    else:
        sources = ["Source1", "Source2", "Source3", "Source4"]
    q = q_from_payoffs(args.a, args.b) if args.a and args.b else args.q
    animate_agent_decision(
        args.agent, sources, q, args.out,
        title=args.title or f"One Agent Deciding: {args.agent} (q = {q:.2f})",
        fps=args.fps,
    )
    print(f"Agent: {args.agent}  Sources ({len(sources)}): {sources}  q = {q:.2f}")
    print("Saved animation:", args.out)


def cmd_sweep(args):
    G = _graph(args)
    qs = [round(0.05 * i, 2) for i in range(1, 21)]
    pts = [(q, run_cascade(G, args.seeds, q)["fraction"]) for q in qs]
    print("  ".join(f"q={q:.2f}:{f:.0%}" for q, f in pts))
    if args.out:
        plot_threshold_sweep({"no verifiers": pts}, args.out)
        print("Saved figure:", args.out)


def cmd_compare(args):
    G = _graph(args)
    rng = random.Random(args.seed)
    nodes = list(G.nodes())
    seed_sets = [rng.sample(nodes, args.num_seeds) for _ in range(args.trials)]
    out = {}
    for strat in STRATEGIES:
        k = 0 if strat == "none" else args.verifiers
        fr = [run_cascade(G, s, args.q, place_verifiers(G, k, strat, s, args.q, args.seed + t))["fraction"]
              for t, s in enumerate(seed_sets)]
        out[strat] = statistics.mean(fr)
        print(f"{strat:12s} mean adopters {out[strat]:6.1%}   max {max(fr):6.1%}   "
              f"cascades >90% {sum(f > 0.9 for f in fr)}/{len(fr)}")
    if args.out:
        plot_strategies(out, args.out, f"{args.verifiers} verifiers, q={args.q}, {args.trials} trials")
        print("Saved figure:", args.out)


def cmd_path(args):
    G = _graph(args)
    p = network.shortest_contamination_path(G, args.source, args.target)
    print(" -> ".join(p) + f"\nDistance: {len(p) - 1} hops" if p else "No path: the error cannot reach the target.")


def cmd_herd(args):
    r = herding.simulate(args.n, args.acc, args.trials, args.seed)
    print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}, indent=2))
    if args.out:
        accs = [0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9]
        rows = [herding.simulate(args.n, a, args.trials, args.seed) for a in accs]
        plot_herding(accs, rows, args.out)
        print("Saved figure:", args.out)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="agentnet", description="Hallucination cascades in multi-agent AI networks")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def graph_opts(sp):
        sp.add_argument("--data", help="CSV edge list (source,target[,source_role,target_role])")
        sp.add_argument("--gen", choices=["er", "ba", "ws"], default="ba", help="random network model")
        sp.add_argument("--n", type=int, default=100)
        sp.add_argument("--p", type=float, default=0.05, help="Erdos-Renyi edge probability")
        sp.add_argument("--m", type=int, default=2, help="Barabasi-Albert edges per new agent")
        sp.add_argument("--k", type=int, default=4, help="Watts-Strogatz neighbors")
        sp.add_argument("--beta", type=float, default=0.1, help="Watts-Strogatz rewiring probability")
        sp.add_argument("--seed", type=int, default=0, help="random seed")
        sp.add_argument("--out", help="save a figure or animation here")

    sp = sub.add_parser("info", help="network summary"); graph_opts(sp); sp.set_defaults(fn=cmd_info)
    sp = sub.add_parser("structure", help="BFS layers, bow-tie, clustering, local bridges, Girvan-Newman")
    graph_opts(sp); sp.add_argument("--source"); sp.add_argument("--groups", type=int, default=5)
    sp.set_defaults(fn=cmd_structure)
    sp = sub.add_parser("rank", help="PageRank and HITS scores"); graph_opts(sp)
    sp.add_argument("--s", type=float, default=0.85, help="PageRank scaling factor")
    sp.add_argument("--steps", type=int, default=20, help="HITS steps k"); sp.set_defaults(fn=cmd_rank)
    for name, fn in [("simulate", cmd_simulate), ("sweep", cmd_sweep)]:
        sp = sub.add_parser(name, help="linear threshold cascade" if name == "simulate" else "cascade size vs q")
        graph_opts(sp)
        sp.add_argument("--seeds", nargs="+", required=True, help="initial adopters (hallucinating agents)")
        sp.add_argument("--q", type=float, default=0.3, help="threshold q")
        sp.add_argument("--a", type=float, help="coordination payoff for both using A (accept)")
        sp.add_argument("--b", type=float, help="coordination payoff for both using B (reject); q = b/(a+b)")
        sp.add_argument("--role-q", nargs="*", help="heterogeneous thresholds, e.g. synthesizer=0.5")
        sp.add_argument("--verifiers", type=int, default=0)
        sp.add_argument("--strategy", choices=STRATEGIES, default="degree")
        if name == "simulate":
            sp.add_argument("--animate", help="optional path (.mp4 or .gif) to save a step-by-step animation")
            sp.add_argument("--fps", type=float, default=1.0, help="frames per second for animation")
        sp.set_defaults(fn=fn)
    sp = sub.add_parser("animate", help="animated step-by-step cascade or before/after comparison")
    graph_opts(sp)
    sp.add_argument("--seeds", nargs="+", required=True, help="initial adopters (hallucinating agents)")
    sp.add_argument("--q", type=float, default=0.25, help="threshold q")
    sp.add_argument("--a", type=float, help="coordination payoff for both using A")
    sp.add_argument("--b", type=float, help="coordination payoff for both using B")
    sp.add_argument("--role-q", nargs="*", help="heterogeneous thresholds")
    sp.add_argument("--verifiers", type=int, default=0)
    sp.add_argument("--strategy", choices=STRATEGIES, default="betweenness")
    sp.add_argument("--before-after", action="store_true", help="side-by-side without vs. with verifiers")
    sp.add_argument("--fps", type=float, default=1.0, help="frames per second")
    sp.add_argument("--title", default="", help="custom animation title")
    sp.set_defaults(fn=cmd_animate)
    sp = sub.add_parser("decide", help="animate one agent deciding as sources turn red one by one")
    sp.add_argument("--data", help="optional CSV edge list to read the agent's upstream sources from")
    sp.add_argument("--agent", default="EvidenceSynth", help="name of the deciding agent")
    sp.add_argument("--sources", nargs="+", help="explicit list of upstream sources (overrides --data)")
    sp.add_argument("--q", type=float, default=0.5, help="threshold q")
    sp.add_argument("--a", type=float, help="coordination payoff a")
    sp.add_argument("--b", type=float, help="coordination payoff b")
    sp.add_argument("--fps", type=float, default=1.0, help="frames per second")
    sp.add_argument("--title", default="", help="custom animation title")
    sp.add_argument("--out", required=True, help="output animation path (.mp4 or .gif)")
    sp.set_defaults(fn=cmd_decide)
    sp = sub.add_parser("compare", help="compare verifier strategies"); graph_opts(sp)
    sp.add_argument("--q", type=float, default=0.3); sp.add_argument("--verifiers", type=int, default=5)
    sp.add_argument("--num-seeds", type=int, default=1); sp.add_argument("--trials", type=int, default=20)
    sp.set_defaults(fn=cmd_compare)
    sp = sub.add_parser("path", help="BFS shortest contamination path"); graph_opts(sp)
    sp.add_argument("--source", required=True); sp.add_argument("--target", required=True)
    sp.set_defaults(fn=cmd_path)
    sp = sub.add_parser("herd", help="information cascade among sequential reviewer agents")
    sp.add_argument("--n", type=int, default=20, help="number of reviewers")
    sp.add_argument("--acc", type=float, default=0.6, help="accuracy of each private check, > 0.5")
    sp.add_argument("--trials", type=int, default=10000); sp.add_argument("--seed", type=int, default=0)
    sp.add_argument("--out"); sp.set_defaults(fn=cmd_herd)

    args = ap.parse_args(argv)
    if args.cmd == "animate" and not args.out:
        ap.error("animate requires --out (e.g. results/anim_aurascan_cascade.mp4)")
    args.fn(args)


if __name__ == "__main__":
    main()

