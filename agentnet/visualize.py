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
        elif v in result["corrupted"]:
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
    for c, lab in [(SEED, "seed (hallucinating)"), (BAD, "corrupted"),
                   (CLEAN, "clean"), (VERIFIER, "verifier")]:
        ax.scatter([], [], c=c, label=lab, edgecolors="black")
    ax.legend(loc="lower left", fontsize=8)
    ax.set_title(title or f"Corrupted: {len(result['corrupted'])}/{G.number_of_nodes()} "
                          f"in {result['rounds']} rounds")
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
    ax.set_ylabel("fraction of agents corrupted")
    ax.set_title(title)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_strategies(results, path, title="Verifier placement strategies"):
    """results: dict strategy -> mean fraction corrupted."""
    fig, ax = plt.subplots(figsize=(6, 3.5))
    names = list(results)
    ax.bar(names, [results[n] for n in names], color=["#cfcfcf" if n == "none" else "#a9bcd0" for n in names], edgecolor="#111111")
    for i, n in enumerate(names):
        ax.text(i, results[n] + 0.01, f"{results[n]:.0%}", ha="center", fontsize=8)
    ax.set_ylabel("fraction corrupted")
    ax.set_ylim(0, 1.05)
    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
