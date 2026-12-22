"""Drawing and animating agent networks and cascade results with matplotlib."""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FFMpegWriter, FuncAnimation, PillowWriter
import networkx as nx

CLEAN = "#f8fafc"
BAD = "#dc2626"
NEW_BAD = "#ef4444"
SEED = "#7f1d1d"
VERIFIER = "#2563eb"
EDGE_BG = "#cbd5e1"
EDGE_ACTIVE = "#dc2626"
TEXT_DARK = "#0f172a"

# Stage ordering used to lay out role-annotated pipeline workflows left-to-right.
_PIPELINE_STAGE = {
    "ingestion": 0,
    "parser": 1,
    "retriever": 2,
    "synthesizer": 3,
    "cache": 4,
    "grader": 5,
    "analyzer": 6,
    "personalizer": 6,
    "surface": 7,
    "publisher": 8,
}


def _layout(G, layout_seed=7):
    """Compute node coordinates.

    Role-annotated pipeline workflows (like AuraScan) get a deterministic
    left-to-right stage layout so arrows and feedback arcs stay readable;
    other graphs use spring layout.
    """
    roles = nx.get_node_attributes(G, "role")
    if roles and len(roles) == G.number_of_nodes() and all(r in _PIPELINE_STAGE for r in roles.values()):
        cols = {}
        for node in sorted(G.nodes()):
            stage = _PIPELINE_STAGE[roles[node]]
            cols.setdefault(stage, []).append(node)
        pos = {}
        ordered_stages = sorted(cols)
        for col_idx, stage in enumerate(ordered_stages):
            members = cols[stage]
            # Place LitRetriever in the middle of the retriever column when present
            if stage == 2 and "LitRetriever" in members and len(members) == 3:
                others = [m for m in members if m != "LitRetriever"]
                members = [others[0], "LitRetriever", others[1]]
            k = len(members)
            for row_idx, node in enumerate(members):
                y = 0.0 if k == 1 else (k - 1) / 2.0 - row_idx
                # Slight vertical stagger on single-node middle stages so horizontal arcs do not overlap
                if stage == 4:
                    y = 0.25
                elif stage == 5:
                    y = -0.20
                pos[node] = (col_idx * 1.95, y * 1.28)
        return pos
    return nx.spring_layout(G, seed=layout_seed, k=1.2 / max(1, G.number_of_nodes()) ** 0.5)


def _save_animation(anim, path, fps=1):
    """Save a FuncAnimation to .mp4 (via ffmpeg) or .gif (via Pillow)."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    ext = os.path.splitext(path)[1].lower()
    if ext == ".mp4":
        writer = FFMpegWriter(
            fps=fps,
            bitrate=2400,
            extra_args=["-pix_fmt", "yuv420p"],
        )
        anim.save(path, writer=writer, dpi=150)
    elif ext == ".gif":
        writer = PillowWriter(fps=fps)
        anim.save(path, writer=writer, dpi=120)
    else:
        raise ValueError(f"unsupported animation format {ext!r}; use .mp4 or .gif")


def _short_label(name):
    """Wrap CamelCase agent names onto two lines for compact side-by-side plots."""
    import re
    parts = re.findall(r"[A-Z][a-z0-9]*", str(name))
    if len(parts) >= 2:
        mid = len(parts) // 2
        return "".join(parts[:mid]) + "\n" + "".join(parts[mid:])
    return str(name)


def _draw_pipeline_graph(ax, G, pos, seeds, verifiers, adopted, newly_switched=(), compact=False):
    """Render one snapshot of the agent graph onto `ax`."""
    seeds = set(seeds)
    verifiers = set(verifiers)
    adopted = set(adopted)
    newly_switched = set(newly_switched)
    small = G.number_of_nodes() <= 40
    node_size = (1000 if compact else 1350) if G.number_of_nodes() <= 15 else (650 if small else 60)

    # Split edges into background, active propagation, and backward feedback arcs
    bg_fwd, bg_back, active_edges = [], [], []
    for u, v in G.edges():
        is_active = (u in adopted) and (v in newly_switched)
        if is_active:
            active_edges.append((u, v))
        elif pos[u][0] > pos[v][0]:
            bg_back.append((u, v))
        else:
            bg_fwd.append((u, v))

    if bg_fwd:
        nx.draw_networkx_edges(
            G, pos, edgelist=bg_fwd, ax=ax,
            edge_color=EDGE_BG, width=1.2, alpha=0.75,
            arrows=small, arrowsize=12, node_size=node_size,
            connectionstyle="arc3,rad=0.06",
        )
    if bg_back:
        nx.draw_networkx_edges(
            G, pos, edgelist=bg_back, ax=ax,
            edge_color="#94a3b8", width=1.3, style="dashed", alpha=0.8,
            arrows=small, arrowsize=12, node_size=node_size,
            connectionstyle="arc3,rad=0.28",
        )
    if active_edges:
        nx.draw_networkx_edges(
            G, pos, edgelist=active_edges, ax=ax,
            edge_color=EDGE_ACTIVE, width=2.8, alpha=0.95,
            arrows=small, arrowsize=16, node_size=node_size,
            connectionstyle="arc3,rad=0.06",
        )

    # Highlight ring behind newly switched nodes
    if newly_switched and small:
        nx.draw_networkx_nodes(
            G, pos, nodelist=list(newly_switched), ax=ax,
            node_color="none", edgecolors="#fca5a5",
            node_size=node_size * 1.45, linewidths=3.5,
        )

    colors, edge_colors, widths = [], [], []
    for v in G.nodes():
        if v in seeds:
            colors.append(SEED)
            edge_colors.append("#450a0a")
            widths.append(2.0)
        elif v in verifiers:
            colors.append(VERIFIER)
            edge_colors.append("#1e3a8a")
            widths.append(2.2)
        elif v in newly_switched:
            colors.append(NEW_BAD)
            edge_colors.append("#7f1d1d")
            widths.append(2.2)
        elif v in adopted:
            colors.append(BAD)
            edge_colors.append("#7f1d1d")
            widths.append(1.4)
        else:
            colors.append(CLEAN)
            edge_colors.append("#334155")
            widths.append(1.1)

    nx.draw_networkx_nodes(
        G, pos, ax=ax, node_color=colors, node_size=node_size,
        edgecolors=edge_colors, linewidths=widths,
    )

    if small:
        for v, (x, y) in pos.items():
            # Put crisp labels below nodes for small pipeline graphs so text never clips inside circles
            if G.number_of_nodes() <= 15:
                base = _short_label(v) if compact else str(v)
                tag = " [V]" if v in verifiers else ""
                ax.text(
                    x, y - (0.36 if compact else 0.34), f"{base}{tag}",
                    ha="center", va="top", fontsize=7.8 if compact else 8.5, fontweight="bold",
                    color=TEXT_DARK,
                    linespacing=1.05,
                    bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.85),
                )
            else:
                txt_color = "white" if v in (seeds | verifiers | adopted) else TEXT_DARK
                ax.text(x, y, str(v), ha="center", va="center", fontsize=6, color=txt_color, fontweight="bold")


def _pad_axes(ax, pos, pad_x=0.9, pad_y=0.8):
    xs = [p[0] for p in pos.values()]
    ys = [p[1] for p in pos.values()]
    ax.set_xlim(min(xs) - pad_x, max(xs) + pad_x)
    ax.set_ylim(min(ys) - pad_y, max(ys) + pad_y)
    ax.axis("off")


def draw_cascade(G, result, seeds, verifiers, path, title="", layout_seed=7):
    seeds, verifiers = set(seeds), set(verifiers)
    pos = _layout(G, layout_seed)
    fig, ax = plt.subplots(figsize=(10.5, 5.5) if G.number_of_nodes() <= 15 else (8, 6))
    fig.patch.set_facecolor("white")
    _draw_pipeline_graph(ax, G, pos, seeds, verifiers, result["adopters"])
    if G.number_of_nodes() <= 15:
        _pad_axes(ax, pos)
    else:
        ax.axis("off")
    for c, lab in [
        (SEED, "initial adopter (hallucinating)"),
        (BAD, "adopted false claim"),
        (CLEAN, "clean"),
        (VERIFIER, "verifier (fact-checker)"),
    ]:
        ax.scatter([], [], c=c, s=90, label=lab, edgecolors="#1e293b", linewidths=0.8)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.06), ncol=4, fontsize=8.5, frameon=False)
    ax.set_title(
        title or f"Adopted false claim: {len(result['adopters'])}/{G.number_of_nodes()} in {result['steps']} steps",
        fontsize=12, fontweight="bold", color=TEXT_DARK, pad=12,
    )
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def animate_cascade(G, result, seeds, verifiers, path, title="", fps=1, hold_end=2, layout_seed=7):
    """Animate a linear threshold cascade step by step using Matplotlib's FuncAnimation.

    Loops through `result['history']`, turning newly switched agents red at each step
    and highlighting the active propagation edges. Saves to .mp4 or .gif.
    """
    seeds, verifiers = set(seeds), set(verifiers)
    pos = _layout(G, layout_seed)
    history = result["history"]
    total_steps = max(0, len(history) - 1)
    n = G.number_of_nodes()

    # Build cumulative state for every step + hold frames at the end
    frames = []
    cum = set()
    for step_idx, newly in enumerate(history):
        cum = cum | set(newly)
        frames.append((step_idx, set(cum), set(newly)))
    for _ in range(hold_end):
        frames.append((total_steps, set(cum), set()))

    fig, ax = plt.subplots(figsize=(12, 6.2))
    fig.patch.set_facecolor("white")

    def update(frame_idx):
        ax.clear()
        step_idx, adopted, newly = frames[frame_idx]
        _draw_pipeline_graph(ax, G, pos, seeds, verifiers, adopted, newly_switched=newly)
        if n <= 15:
            _pad_axes(ax, pos, pad_x=1.0, pad_y=0.95)
        else:
            ax.axis("off")

        for c, lab in [
            (SEED, "Initial hallucination"),
            (NEW_BAD, "Switched this step"),
            (BAD, "Adopted false claim"),
            (VERIFIER, "Verifier (shield)"),
            (CLEAN, "Clean agent"),
        ]:
            ax.scatter([], [], c=c, s=95, label=lab, edgecolors="#1e293b", linewidths=0.8)
        ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.05), ncol=5, fontsize=9, frameon=False)

        base_title = title or "Hallucination Cascade Step by Step"
        if step_idx == 0:
            detail = f"Step 0/{total_steps}  |  Seed: {', '.join(sorted(map(str, seeds)))}  |  Infected: {len(adopted)}/{n} ({len(adopted)/n:.0%})"
        elif newly:
            joined = ", ".join(sorted(map(str, newly)))
            detail = f"Step {step_idx}/{total_steps}  |  Switched: {joined}  |  Infected: {len(adopted)}/{n} ({len(adopted)/n:.0%})"
        else:
            detail = f"Final (Step {total_steps}/{total_steps})  |  Total infected: {len(adopted)}/{n} ({len(adopted)/n:.0%})"

        ax.set_title(f"{base_title}\n{detail}", fontsize=12.5, fontweight="bold", color=TEXT_DARK, pad=12)

    anim = FuncAnimation(fig, update, frames=len(frames), interval=int(1000 / max(fps, 0.25)), repeat=True)
    _save_animation(anim, path, fps=fps)
    plt.close(fig)
    return path


def animate_agent_decision(agent, sources, q, path, title="", fps=1, hold_end=2):
    """Animate a single agent deciding as its upstream sources turn red one by one until q is passed.

    Left panel shows the upstream sources feeding the deciding agent; right panel tracks
    the live infected-source fraction p against threshold q.
    """
    sources = list(sources)
    m = len(sources)
    if m == 0:
        raise ValueError("sources must be non-empty")
    if not 0 < q <= 1:
        raise ValueError("threshold q must be in (0, 1]")

    # Frames: 0..m sources infected, then hold_end extra copies of final frame
    counts = list(range(m + 1)) + [m] * hold_end

    fig, (ax_g, ax_bar) = plt.subplots(
        1, 2, figsize=(12, 5.8), gridspec_kw={"width_ratios": [1.55, 1.0]}
    )
    fig.patch.set_facecolor("white")

    G = nx.DiGraph()
    for s in sources:
        G.add_edge(s, agent)
    ys = [((m - 1) / 2.0 - i) * 1.15 for i in range(m)]
    pos = {s: (0.0, ys[i]) for i, s in enumerate(sources)}
    pos[agent] = (2.6, 0.0)

    def update(frame_idx):
        ax_g.clear()
        ax_bar.clear()
        k = counts[frame_idx]
        bad_sources = set(sources[:k])
        newly = {sources[k - 1]} if (k > 0 and frame_idx <= m) else set()
        p = k / m
        switched = p >= q

        # Edges
        clean_edges = [(s, agent) for s in sources if s not in bad_sources]
        bad_edges = [(s, agent) for s in sources if s in bad_sources]
        if clean_edges:
            nx.draw_networkx_edges(
                G, pos, edgelist=clean_edges, ax=ax_g,
                edge_color=EDGE_BG, width=1.8, arrows=True, arrowsize=16, node_size=2200,
            )
        if bad_edges:
            nx.draw_networkx_edges(
                G, pos, edgelist=bad_edges, ax=ax_g,
                edge_color=EDGE_ACTIVE, width=3.0, arrows=True, arrowsize=18, node_size=2200,
            )

        # Halo for newly flipped source or newly flipped target
        if newly:
            nx.draw_networkx_nodes(
                G, pos, nodelist=list(newly), ax=ax_g,
                node_color="none", edgecolors="#fca5a5", node_size=2900, linewidths=4.0,
            )
        if switched:
            nx.draw_networkx_nodes(
                G, pos, nodelist=[agent], ax=ax_g,
                node_color="none", edgecolors="#fca5a5", node_size=3400, linewidths=4.5,
            )

        # Source nodes
        src_colors = [NEW_BAD if s in newly else (BAD if s in bad_sources else CLEAN) for s in sources]
        nx.draw_networkx_nodes(
            G, pos, nodelist=sources, ax=ax_g,
            node_color=src_colors, node_size=2100,
            edgecolors="#1e293b", linewidths=1.5,
        )
        # Target deciding agent
        nx.draw_networkx_nodes(
            G, pos, nodelist=[agent], ax=ax_g,
            node_color=BAD if switched else "#ecfdf5",
            node_size=3900,
            edgecolors="#7f1d1d" if switched else "#059669",
            linewidths=2.8,
        )

        # Labels
        for s in sources:
            x, y = pos[s]
            ax_g.text(
                x, y - 0.44, s, ha="center", va="top",
                fontsize=9.5, fontweight="bold", color=TEXT_DARK,
            )
            state_txt = "FALSE" if s in bad_sources else "CLEAN"
            ax_g.text(
                x, y, state_txt, ha="center", va="center",
                fontsize=8, fontweight="bold",
                color="white" if s in bad_sources else "#334155",
            )

        ax_g.text(
            pos[agent][0], pos[agent][1] + 0.14, _short_label(agent),
            ha="center", va="center", fontsize=9.2, fontweight="bold",
            linespacing=1.05,
            color="white" if switched else "#065f46",
        )
        verdict_txt = "ADOPTS A" if switched else "HOLDS B"
        ax_g.text(
            pos[agent][0], pos[agent][1] - 0.24, verdict_txt,
            ha="center", va="center", fontsize=7.8, fontweight="bold",
            color="#fee2e2" if switched else "#047857",
        )
        ax_g.set_xlim(-1.05, 3.65)
        ax_g.set_ylim(min(ys) - 0.85, max(ys) + 0.85)
        ax_g.axis("off")

        status = f"THRESHOLD PASSED ({p:.2f} >= {q:.2f}) -> SWITCHES RED" if switched else f"BELOW THRESHOLD ({p:.2f} < {q:.2f}) -> STAYS CLEAN"
        ax_g.set_title(status, fontsize=11, fontweight="bold", color=BAD if switched else "#047857", pad=10)

        # Right panel: live fraction bar vs threshold q
        bar_color = BAD if switched else "#94a3b8"
        ax_bar.bar([0], [p], color=bar_color, width=0.45, edgecolor="#1e293b", linewidth=1.2)
        ax_bar.set_xticks([0])
        ax_bar.set_xticklabels(["Infected sources (p)"], fontsize=9.5, fontweight="bold")
        ax_bar.set_xlim(-0.65, 0.65)
        ax_bar.axhline(q, color="#111827", linestyle="--", linewidth=2.2)
        if p >= 0.35:
            ax_bar.text(
                0, p / 2.0, f"p = {k}/{m} = {p:.2f}",
                ha="center", va="center", fontsize=11, fontweight="bold", color="white",
            )
        else:
            ax_bar.text(
                0, p + 0.04, f"p = {k}/{m} = {p:.2f}",
                ha="center", va="bottom", fontsize=11, fontweight="bold", color=TEXT_DARK,
            )
        ax_bar.text(
            0.60, q + 0.025, f"threshold q = {q:.2f}", ha="right", va="bottom",
            fontsize=9.5, fontweight="bold", color="#111827",
            bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.88),
        )
        ax_bar.set_ylim(0, 1.10)
        ax_bar.set_ylabel("Fraction of sources using A", fontsize=10, fontweight="bold")
        ax_bar.set_title("Linear Threshold Rule: switch if p >= q", fontsize=10.5, fontweight="bold", color=TEXT_DARK, pad=10)
        ax_bar.grid(axis="y", alpha=0.25)
        ax_bar.spines["top"].set_visible(False)
        ax_bar.spines["right"].set_visible(False)

        # Decision callout box at bottom of right subplot
        badge_bg = "#fef2f2" if switched else "#f0fdf4"
        badge_ec = BAD if switched else "#16a34a"
        badge_txt = (
            f"{agent} adopts false claim ({k}/{m} sources red)"
            if switched else
            f"{agent} rejects false claim ({k}/{m} sources red)"
        )
        ax_bar.text(
            0.5, -0.18, badge_txt, transform=ax_bar.transAxes,
            ha="center", va="top", fontsize=9.5, fontweight="bold", color=TEXT_DARK,
            bbox=dict(boxstyle="round,pad=0.42", fc=badge_bg, ec=badge_ec, lw=1.6),
        )

        fig.suptitle(
            title or f"One Agent Deciding: {agent} with {m} Sources (q = {q:.2f})",
            fontsize=13.5, fontweight="bold", color=TEXT_DARK, y=0.96,
        )

    fig.subplots_adjust(left=0.04, right=0.96, top=0.84, bottom=0.18, wspace=0.22)
    anim = FuncAnimation(fig, update, frames=len(counts), interval=int(1000 / max(fps, 0.25)), repeat=True)
    _save_animation(anim, path, fps=fps)
    plt.close(fig)
    return path


def animate_before_after(G, res_before, res_after, seeds, verifiers, path, strategy="", title="", fps=1, hold_end=2, layout_seed=7):
    """Side-by-side synchronized animation comparing no verifiers vs. placed verifiers."""
    seeds, verifiers = set(seeds), set(verifiers)
    pos = _layout(G, layout_seed)
    n = G.number_of_nodes()

    h_before = res_before["history"]
    h_after = res_after["history"]
    max_len = max(len(h_before), len(h_after))

    def _cum_frames(hist, target_len):
        out, cum = [], set()
        for t in range(target_len):
            if t < len(hist):
                newly = set(hist[t])
                cum = cum | newly
                out.append((t, set(cum), newly, False))
            else:
                out.append((len(hist) - 1, set(cum), set(), True))
        for _ in range(hold_end):
            out.append((len(hist) - 1, set(cum), set(), True))
        return out

    f_before = _cum_frames(h_before, max_len)
    f_after = _cum_frames(h_after, max_len)
    total_frames = len(f_before)

    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(16.5, 6.8))
    fig.patch.set_facecolor("white")

    ver_txt = ", ".join(sorted(map(str, verifiers))) if verifiers else "none"
    strat_txt = f" ({strategy})" if strategy else ""

    def update(idx):
        ax_l.clear()
        ax_r.clear()
        step_b, ad_b, new_b, done_b = f_before[idx]
        step_a, ad_a, new_a, done_a = f_after[idx]
        display_step = min(idx, max_len - 1)

        _draw_pipeline_graph(ax_l, G, pos, seeds, (), ad_b, newly_switched=new_b, compact=True)
        _draw_pipeline_graph(ax_r, G, pos, seeds, verifiers, ad_a, newly_switched=new_a, compact=True)
        if n <= 15:
            _pad_axes(ax_l, pos, pad_x=1.25, pad_y=1.05)
            _pad_axes(ax_r, pos, pad_x=1.25, pad_y=1.05)
        else:
            ax_l.axis("off")
            ax_r.axis("off")

        ax_l.set_title(
            f"BEFORE: No Verifiers\nInfected: {len(ad_b)}/{n} ({len(ad_b)/n:.0%})",
            fontsize=11.5, fontweight="bold", color=BAD, pad=8,
        )
        stopped_note = "  [BLOCKED!]" if (done_a and len(ad_a) < len(ad_b)) else ""
        ax_r.set_title(
            f"AFTER: Verifier{strat_txt} = {ver_txt}\nInfected: {len(ad_a)}/{n} ({len(ad_a)/n:.0%}){stopped_note}",
            fontsize=11.5, fontweight="bold", color=VERIFIER, pad=8,
        )

        # Shared legend (replace previous figure legend each frame)
        for leg in list(fig.legends):
            leg.remove()
        for c, lab in [
            (SEED, "Initial hallucination"),
            (NEW_BAD, "Switched this step"),
            (BAD, "Adopted false claim"),
            (VERIFIER, "Verifier (fact-checker)"),
            (CLEAN, "Clean agent"),
        ]:
            ax_l.scatter([], [], c=c, s=90, label=lab, edgecolors="#1e293b", linewidths=0.8)
        handles, labels = ax_l.get_legend_handles_labels()
        fig.legend(handles, labels, loc="lower center", ncol=5, fontsize=9.5, frameon=False, bbox_to_anchor=(0.5, 0.015))

        fig.suptitle(
            f"{title or 'Before vs. After Verifier Placement'}  |  Step {display_step}/{max_len - 1}",
            fontsize=14, fontweight="bold", color=TEXT_DARK, y=0.965,
        )

    fig.subplots_adjust(left=0.015, right=0.985, top=0.80, bottom=0.10, wspace=0.05)
    anim = FuncAnimation(fig, update, frames=total_frames, interval=int(1000 / max(fps, 0.25)), repeat=True)
    _save_animation(anim, path, fps=fps)
    plt.close(fig)
    return path


def plot_threshold_sweep(rows, path, title="Cascade size vs. agent skepticism q"):
    """rows: dict name -> list of (q, fraction)."""
    fig, ax = plt.subplots(figsize=(6, 4))
    styles = [("#111111", "-", "o"), ("#dc2626", "--", "s"), ("#2563eb", "-.", "^"), ("#059669", ":", "D")]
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
    best_val = min(results[n] for n in names if n != "none")
    colors = []
    for n in names:
        if n == "none":
            colors.append("#cbd5e1")
        elif results[n] == best_val:
            colors.append("#2563eb")
        else:
            colors.append("#93c5fd")
    ax.bar(names, [results[n] for n in names], color=colors, edgecolor="#0f172a")
    for i, n in enumerate(names):
        ax.text(i, results[n] + 0.015, f"{results[n]:.0%}", ha="center", fontsize=8.5, fontweight="bold")
    ax.set_ylabel("fraction adopting false claim")
    ax.set_ylim(0, 1.08)
    ax.set_title(title)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_herding(accs, rows, path):
    """Final-decision accuracy of sequential (herding) reviewers vs. independent majority vote."""
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(accs, [r["independent_majority_correct"] for r in rows], color="#2563eb", marker="^", lw=2,
            label="independent checks, majority vote")
    ax.plot(accs, [r["herding_final_correct"] for r in rows], color="#dc2626", marker="o", lw=2,
            label="sequential, see earlier verdicts (herding)")
    ax.plot(accs, accs, color="#64748b", ls="--", lw=1.5, label="one reviewer alone")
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
    shades = ["#93c5fd", "#ffffff", "#e2e8f0", "#fca5a5", "#cbd5e1"]
    team = {v: i for i, g in enumerate(groups) for v in g}
    pos = _layout(G, layout_seed)
    UG = nx.Graph(G.to_undirected())
    bset = {tuple(sorted(e)) for e in bridges}
    strong = [e for e in UG.edges() if tuple(sorted(e)) not in bset]
    weak = [e for e in UG.edges() if tuple(sorted(e)) in bset]
    fig, ax = plt.subplots(figsize=(10.5, 6))
    nx.draw_networkx_edges(UG, pos, edgelist=strong, ax=ax, width=2, edge_color="#1e293b", alpha=0.7)
    nx.draw_networkx_edges(UG, pos, edgelist=weak, ax=ax, width=1.6, style="dashed", edge_color="#dc2626")
    nx.draw_networkx_nodes(G, pos, ax=ax, node_size=750, edgecolors="black", linewidths=0.8,
                           node_color=[shades[team[v] % len(shades)] for v in G.nodes()])
    nx.draw_networkx_labels(G, pos, ax=ax, font_size=6.5, font_weight="bold")
    for i, g in enumerate(groups):
        ax.scatter([], [], s=80, c=shades[i % len(shades)], edgecolors="black",
                   label=f"team {i + 1} ({len(g)} agent{'s' if len(g) > 1 else ''})")
    ax.plot([], [], color="#1e293b", lw=2, label="tie with overlap > 0")
    ax.plot([], [], color="#dc2626", lw=1.6, ls="--", label="local bridge (overlap = 0)")
    ax.legend(loc="center left", bbox_to_anchor=(1.0, 0.5), fontsize=8, frameon=False)
    ax.set_title(f"Girvan-Newman teams ({len(groups)}) and local bridges")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)

