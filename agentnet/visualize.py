"""Drawing agent networks and cascade results with matplotlib."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx

CLEAN, BAD, SEED, VERIFIER = "#ffffff", "#7a7a7a", "#111111", "#a9bcd0"


def draw_cascade(G, result, seeds, verifiers, path, title="", layout_seed=7):
    seeds, verifiers = set(seeds), set(verifiers)
    pos = nx.spring_layout(G, seed=layout_seed, k=1.2 / max(1, G.number_of_nodes()) ** 0.5)
    colors = []
    for v in G.nodes():
        if v in seeds:
            colors.append(SEED)
        elif v in verifiers:
            colors.append(VERIFIER)
        elif v in result["adopters"]:
            colors.append(BAD)
        else:
            colors.append(CLEAN)
    small = G.number_of_nodes() <= 40
    fig, ax = plt.subplots(figsize=(8, 6))
    nx.draw_networkx_edges(G, pos, ax=ax, alpha=0.35, arrows=small, arrowsize=10,
                           node_size=600 if small else 60)
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=colors, node_size=600 if small else 60,
                           edgecolors="black", linewidths=0.5)
    if small:
        nx.draw_networkx_labels(G, pos, ax=ax, font_size=6)
    for c, lab in [(SEED, "initial adopter (hallucinating)"), (BAD, "adopted false claim"),
                   (CLEAN, "clean"), (VERIFIER, "verifier")]:
        ax.scatter([], [], c=c, label=lab, edgecolors="black")
    ax.legend(loc="lower left", fontsize=8)
    ax.set_title(title or f"Adopted false claim: {len(result['adopters'])}/{G.number_of_nodes()} "
                          f"in {result['steps']} steps")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_threshold_sweep(rows, path, title="Cascade size vs. agent skepticism q"):
    """rows: dict name -> list of (q, fraction)."""
    fig, ax = plt.subplots(figsize=(6, 4))
    styles = [("#111111", "-", "o"), ("#7a7a7a", "--", "s"), ("#6f8aa6", "-.", "^")]
    for i, (name, pts) in enumerate(rows.items()):
        xs, ys = zip(*pts)
        c, ls, mk = styles[i % len(styles)]
        ax.plot(xs, ys, color=c, linestyle=ls, marker=mk, ms=4, lw=2, label=name)
    ax.set_xlabel("threshold q (fraction of sources that must agree)")
    ax.set_ylabel("fraction of agents adopting")
    ax.set_title(title)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_strategies(results, path, title="Verifier placement strategies"):
    """results: dict strategy -> mean fraction adopting."""
    fig, ax = plt.subplots(figsize=(8, 3.8))
    names = list(results)
    ax.bar(names, [results[n] for n in names], color=["#cfcfcf" if n == "none" else "#a9bcd0" for n in names], edgecolor="#111111")
    for i, n in enumerate(names):
        ax.text(i, results[n] + 0.01, f"{results[n]:.0%}", ha="center", fontsize=8)
    ax.set_ylabel("fraction adopting false claim")
    ax.set_ylim(0, 1.05)
    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_herding(accs, rows, path):
    """Final-decision accuracy of sequential (herding) reviewers vs. independent majority vote."""
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(accs, [r["independent_majority_correct"] for r in rows], color="#6f8aa6", marker="^", lw=2,
            label="independent checks, majority vote")
    ax.plot(accs, [r["herding_final_correct"] for r in rows], color="#111111", marker="o", lw=2,
            label="sequential, see earlier verdicts (herding)")
    ax.plot(accs, accs, color="#7a7a7a", ls="--", lw=1.5, label="one reviewer alone")
    ax.set_xlabel("accuracy of each reviewer's private check")
    ax.set_ylabel("probability final decision is correct")
    ax.set_title(f"{rows[0]['reviewers']} reviewer agents in sequence")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def draw_teams(G, groups, bridges, path, layout_seed=7):
    """Girvan-Newman teams (fill shades) with local bridges drawn dashed."""
    import networkx as nx  # noqa: F811
    shades = ["#a9bcd0", "#ffffff", "#cfcfcf", "#7f97b0", "#9a9a9a"]
    team = {v: i for i, g in enumerate(groups) for v in g}
    pos = nx.spring_layout(G, seed=layout_seed, k=1.2 / max(1, G.number_of_nodes()) ** 0.5)
    UG = nx.Graph(G.to_undirected())
    bset = {tuple(sorted(e)) for e in bridges}
    strong = [e for e in UG.edges() if tuple(sorted(e)) not in bset]
    weak = [e for e in UG.edges() if tuple(sorted(e)) in bset]
    fig, ax = plt.subplots(figsize=(10, 6))
    nx.draw_networkx_edges(UG, pos, edgelist=strong, ax=ax, width=2, edge_color="#111111", alpha=0.7)
    nx.draw_networkx_edges(UG, pos, edgelist=weak, ax=ax, width=1.2, style="dashed", edge_color="#7a7a7a")
    nx.draw_networkx_nodes(G, pos, ax=ax, node_size=650, edgecolors="black", linewidths=0.6,
                           node_color=[shades[team[v] % len(shades)] for v in G.nodes()])
    nx.draw_networkx_labels(G, pos, ax=ax, font_size=6)
    for i, g in enumerate(groups):
        ax.scatter([], [], s=80, c=shades[i % len(shades)], edgecolors="black", label=f"team {i + 1} ({len(g)} agent{'s' if len(g) > 1 else ''})")
    ax.plot([], [], color="#111111", lw=2, label="tie with overlap > 0")
    ax.plot([], [], color="#7a7a7a", lw=1.2, ls="--", label="local bridge (overlap = 0)")
    ax.legend(loc="center left", bbox_to_anchor=(1.0, 0.5), fontsize=8, frameon=False)
    ax.set_title(f"Girvan-Newman teams ({len(groups)}) and local bridges")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
