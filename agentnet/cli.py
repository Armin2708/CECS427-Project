"""AgentNet command-line interface.

Examples:
  python -m agentnet info     --data data/research_team.csv
  python -m agentnet simulate --data data/research_team.csv --seeds SearchB --q 0.3
  python -m agentnet simulate --gen ba --n 200 --seeds A0 --q 0.25 --verifiers 5 --strategy greedy
  python -m agentnet sweep    --gen ws --n 200 --seeds A0 A1 A2
  python -m agentnet compare  --gen ba --n 200 --q 0.25 --verifiers 10 --trials 20
  python -m agentnet path     --data data/research_team.csv --source SearchB --target Publisher
"""
import argparse
import json
import os
import random
import statistics

from . import network
from .cascade import blocking_cluster, run_cascade
from .defense import STRATEGIES, place_verifiers
from .visualize import draw_cascade, plot_strategies, plot_threshold_sweep


def _graph(args):
    if args.data:
        return network.load_edge_list(args.data)
    return network.generate(args.gen, n=args.n, seed=args.seed, p=args.p, m=args.m,
                            k=args.k, beta=args.beta)


def cmd_info(args):
    G = _graph(args)
    print(json.dumps(network.summary(G), indent=2))
    top = sorted(G.nodes(), key=lambda v: -G.out_degree(v))[:5]
    print("Most-read agents (out-degree):", ", ".join(f"{v}({G.out_degree(v)})" for v in top))


def cmd_simulate(args):
    G = _graph(args)
    verifiers = place_verifiers(G, args.verifiers, args.strategy, args.seeds, args.q, args.seed)
    res = run_cascade(G, args.seeds, args.q, verifiers)
    clean, dens = blocking_cluster(G, res, verifiers)
    print(f"Agents: {G.number_of_nodes()}  Seeds: {args.seeds}  q = {args.q}")
    print(f"Verifiers ({args.strategy if verifiers else 'none'}): {verifiers}")
    for i, step in enumerate(res["history"]):
        print(f"  round {i}: +{len(step):3d}  {sorted(map(str, step))[:12]}"
              f"{' ...' if len(step) > 12 else ''}")
    print(f"Corrupted: {len(res['corrupted'])}/{G.number_of_nodes()} "
          f"({res['fraction']:.1%}) after {res['rounds']} rounds; complete cascade: {res['complete']}")
    if clean:
        print(f"Blocking cluster: {len(clean)} clean agents, density {dens:.2f} "
              f"(theorem requires > 1 - q = {1 - args.q:.2f})")
    if args.out:
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        draw_cascade(G, res, args.seeds, verifiers, args.out)
        print("Saved figure:", args.out)


def cmd_sweep(args):
    G = _graph(args)
    qs = [round(0.05 * i, 2) for i in range(1, 21)]
    rows = {}
    for strat in (["none"] + ([args.strategy] if args.verifiers else [])):
        k = 0 if strat == "none" else args.verifiers
        pts = []
        for q in qs:
            ver = place_verifiers(G, k, strat, args.seeds, q, args.seed)
            pts.append((q, run_cascade(G, args.seeds, q, ver)["fraction"]))
        rows["no verifiers" if strat == "none" else f"{k} verifiers ({strat})"] = pts
    for name, pts in rows.items():
        print(name)
        print("  " + "  ".join(f"q={q:.2f}:{f:.0%}" for q, f in pts))
    if args.out:
        plot_threshold_sweep(rows, args.out)
        print("Saved figure:", args.out)


def cmd_compare(args):
    """Average over random seed sets: how well does each strategy contain cascades?"""
    G = _graph(args)
    rng = random.Random(args.seed)
    nodes = list(G.nodes())
    seed_sets = [rng.sample(nodes, args.num_seeds) for _ in range(args.trials)]
    out = {}
    for strat in STRATEGIES:
        k = 0 if strat == "none" else args.verifiers
        fr = []
        for t, seeds in enumerate(seed_sets):
            ver = place_verifiers(G, k, strat, seeds, args.q, args.seed + t)
            fr.append(run_cascade(G, seeds, args.q, ver)["fraction"])
        out[strat] = statistics.mean(fr)
        print(f"{strat:12s} mean corrupted {out[strat]:6.1%}   "
              f"max {max(fr):6.1%}   cascades >90% {sum(f > 0.9 for f in fr)}/{len(fr)}")
    if args.out:
        plot_strategies(out, args.out,
                        f"{args.verifiers} verifiers, q={args.q}, {args.trials} trials")
        print("Saved figure:", args.out)


def cmd_path(args):
    G = _graph(args)
    p = network.shortest_contamination_path(G, args.source, args.target)
    print(" -> ".join(p) if p else "No path: an error at the source cannot reach the target.")
    if p:
        print(f"Hops: {len(p) - 1}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="agentnet", description="Hallucination cascades in multi-agent AI networks")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(sp):
        sp.add_argument("--data", help="CSV edge list (source,target,...)")
        sp.add_argument("--gen", choices=["er", "ba", "ws"], default="ba", help="random network type")
        sp.add_argument("--n", type=int, default=100)
        sp.add_argument("--p", type=float, default=0.05, help="ER edge probability")
        sp.add_argument("--m", type=int, default=2, help="BA edges per new agent")
        sp.add_argument("--k", type=int, default=4, help="WS neighbors")
        sp.add_argument("--beta", type=float, default=0.1, help="WS rewiring probability")
        sp.add_argument("--seed", type=int, default=0, help="random seed")
        sp.add_argument("--out", help="save a figure to this path")

    sp = sub.add_parser("info"); common(sp); sp.set_defaults(fn=cmd_info)
    for name, fn in [("simulate", cmd_simulate), ("sweep", cmd_sweep)]:
        sp = sub.add_parser(name); common(sp)
        sp.add_argument("--seeds", nargs="+", required=True, help="hallucinating agent(s)")
        sp.add_argument("--q", type=float, default=0.3)
        sp.add_argument("--verifiers", type=int, default=0)
        sp.add_argument("--strategy", choices=STRATEGIES, default="out_degree")
        sp.set_defaults(fn=fn)
    sp = sub.add_parser("compare"); common(sp)
    sp.add_argument("--q", type=float, default=0.3)
    sp.add_argument("--verifiers", type=int, default=5)
    sp.add_argument("--num-seeds", type=int, default=1)
    sp.add_argument("--trials", type=int, default=20)
    sp.set_defaults(fn=cmd_compare)
    sp = sub.add_parser("path"); common(sp)
    sp.add_argument("--source", required=True); sp.add_argument("--target", required=True)
    sp.set_defaults(fn=cmd_path)

    args = ap.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    main()
