"""Generate the report's side-by-side Before/After static PNG and build docs/AgentNet_Report.pdf.

Formatting strictly matches CECS 427 rubric:
  - 12-point font (Times-Roman), single-spaced (13.2pt leading), 1-inch margins
  - Title page (Page 1, excluded from 2-page limit)
  - Body text (Pages 2-3, EXACTLY 2 pages)
  - References (Page 4, excluded from 2-page limit)
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from agentnet import network
from agentnet.cascade import run_cascade
from agentnet.visualize import (
    BAD,
    CLEAN,
    SEED,
    VERIFIER,
    _draw_pipeline_graph,
    _layout,
    _pad_axes,
)

FIG_PATH = os.path.join(ROOT, "results", "aurascan_before_after.png")
PDF_PATH = os.path.join(ROOT, "docs", "AgentNet_Report.pdf")


def build_before_after_png():
    G = network.load_edge_list(os.path.join(ROOT, "data", "aurascan_workflow.csv"))
    res_before = run_cascade(G, ["LitRetriever"], 0.25)
    res_after = run_cascade(G, ["LitRetriever"], 0.25, ["GradeEngine"])
    pos = _layout(G)

    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(11.8, 3.3))
    fig.patch.set_facecolor("white")

    _draw_pipeline_graph(ax_l, G, pos, ["LitRetriever"], (), res_before["adopters"], compact=True)
    _draw_pipeline_graph(ax_r, G, pos, ["LitRetriever"], ["GradeEngine"], res_after["adopters"], compact=True)
    _pad_axes(ax_l, pos, pad_x=1.25, pad_y=1.05)
    _pad_axes(ax_r, pos, pad_x=1.25, pad_y=1.05)

    ax_l.set_title("Before: No Verifier (8/12 infected, 5 steps)", fontsize=10.5, fontweight="bold", color=BAD, pad=5)
    ax_r.set_title("After: Betweenness Verifier on GradeEngine (3/12, blocked)", fontsize=10.5, fontweight="bold", color=VERIFIER, pad=5)

    for c, lab in [
        (SEED, "Seed (LitRetriever)"),
        (BAD, "Adopted false claim"),
        (VERIFIER, "Verifier (GradeEngine [V])"),
        (CLEAN, "Clean agent"),
    ]:
        ax_l.scatter([], [], c=c, s=55, label=lab, edgecolors="#1e293b", linewidths=0.7)
    handles, labels = ax_l.get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=4, fontsize=8.5, frameon=False, bbox_to_anchor=(0.5, 0.0))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.88, bottom=0.12, wspace=0.04)
    fig.savefig(FIG_PATH, dpi=220)
    plt.close(fig)


def build_pdf():
    doc = SimpleDocTemplate(
        PDF_PATH,
        pagesize=letter,
        leftMargin=1.0 * inch,
        rightMargin=1.0 * inch,
        topMargin=1.0 * inch,
        bottomMargin=1.0 * inch,
        title="AgentNet: Hallucination Cascades in Multi-Agent Systems",
        author="Armin Rad",
    )

    # Strictly 12pt font, single-spaced (13.2pt leading), 1-inch margins
    body_style = ParagraphStyle(
        "Body12",
        fontName="Times-Roman",
        fontSize=12,
        leading=13.2,
        alignment=TA_JUSTIFY,
        spaceAfter=3.2,
    )
    h1_style = ParagraphStyle(
        "Heading12",
        fontName="Times-Bold",
        fontSize=12,
        leading=13.2,
        alignment=TA_LEFT,
        spaceBefore=4.0,
        spaceAfter=1.2,
    )
    caption_style = ParagraphStyle(
        "Caption",
        fontName="Times-Italic",
        fontSize=9.5,
        leading=11.0,
        alignment=TA_CENTER,
        spaceBefore=1.5,
        spaceAfter=3.0,
    )
    ref_style = ParagraphStyle(
        "Ref12",
        fontName="Times-Roman",
        fontSize=12,
        leading=14.0,
        leftIndent=22,
        firstLineIndent=-22,
        spaceAfter=4.5,
        alignment=TA_JUSTIFY,
    )

    title_style = ParagraphStyle("T", fontName="Times-Bold", fontSize=20, leading=25, alignment=TA_CENTER, spaceAfter=14)
    sub_style = ParagraphStyle("S", fontName="Times-Roman", fontSize=13, leading=18, alignment=TA_CENTER, spaceAfter=8)
    meta_style = ParagraphStyle("M", fontName="Times-Roman", fontSize=12, leading=17, alignment=TA_CENTER, spaceAfter=6)

    story = []

    # ---- PAGE 1: TITLE PAGE (excluded from 2-page limit) ----
    story.append(Spacer(1, 2.2 * inch))
    story.append(Paragraph("AgentNet: Modeling and Animating Hallucination<br/>Cascades in Multi-Agent AI Workflows", title_style))
    story.append(Spacer(1, 0.25 * inch))
    story.append(Paragraph("A Dynamic Networks Case Study on the AuraScan Evidence Pipeline", sub_style))
    story.append(Spacer(1, 0.7 * inch))
    story.append(Paragraph("CECS 427: Dynamic Networks", meta_style))
    story.append(Paragraph("Project Report", meta_style))
    story.append(Spacer(1, 0.35 * inch))
    story.append(Paragraph("<b>Armin Rad</b>", meta_style))
    story.append(Paragraph("Department of Computer Engineering and Computer Science", meta_style))
    story.append(Paragraph("California State University, Long Beach", meta_style))
    story.append(Paragraph("December 2026", meta_style))
    story.append(Spacer(1, 0.5 * inch))
    story.append(Paragraph("Repository: <link href='https://github.com/Armin2708/CECS427-Project' color='#1f5fd6'><u>https://github.com/Armin2708/CECS427-Project</u></link>", meta_style))
    story.append(Paragraph("Video presentation: <link href='https://youtu.be/49tECjwCdB4' color='#1f5fd6'><u>https://youtu.be/49tECjwCdB4</u></link>", meta_style))
    story.append(PageBreak())

    # ---- PAGES 2-3: EXACTLY 2 PAGES OF BODY (12pt, single-spaced, 1-inch margins) ----
    story.append(Paragraph("1. Problem Statement", h1_style))
    story.append(Paragraph(
        "Modern AI products rarely rely on one prompt; they wire specialized agents into a pipeline where "
        "scanners parse inputs, retrievers query sources, synthesizers write to shared caches, and downstream "
        "graders render user verdicts. In AuraScan, a barcode and ingredient-label scanner producing cited risk "
        "cards, organ impacts, and personalized fit checks, one misread study or stale cached card can quietly "
        "ripple into every downstream screen. Whether an error stays local or takes over depends on who reads "
        "whom and how skeptical each consumer is, making hallucination containment a dynamic network problem: "
        "how far does one false claim spread, and where should a limited verifier budget sit to stop it?",
        body_style,
    ))

    story.append(Paragraph("2. Network Perspective", h1_style))
    story.append(Paragraph(
        "AgentNet models a workflow as a directed graph G = (V, E) where nodes are agents and u → v means v "
        "reads u's output. I built a 12-agent, 29-edge model of AuraScan's conceptual pipeline: LabelScanner "
        "feeds IngredientParser, which fans out to RegRetriever, LitRetriever, and InstRetriever; all four feed "
        "EvidenceSynth, which writes to ResearchCache; GradeEngine combines cached cards, regulatory floors, "
        "and label context, forming a feedback core with ResearchCache and OrganMapper, before feeding "
        "Personalizer, ProductCard, and ContentHub. The app applies six CECS 427 topics: Graphs (BFS layers, "
        "shortest paths, Erdös–Rényi G(n, p)), Strong and Weak Ties (clustering, overlap, local bridges, "
        "Girvan–Newman), Link Analysis (bow-tie, HITS, scaled PageRank, s = 0.85), Coordination Games (payoffs "
        "a, b; threshold q = b/(a + b)), Linear Threshold Cascades (blocking-cluster density > 1 − q), and "
        "Information Cascades (Bayesian reviewers herding when inferred accepts and rejects differ by 2).",
        body_style,
    ))

    story.append(Paragraph("3. Application and Algorithm", h1_style))
    story.append(Paragraph(
        "AgentNet is a Python CLI supporting CSV workflows and ER, Barabási–Albert (BA), and Watts–Strogatz "
        "(WS) graphs via info, structure, rank, path, simulate, sweep, compare, herd, animate, and decide. "
        "In run_cascade, each non-verifier switches B → A once at least a fraction q of its sources use A, "
        "recording newly switched sets in history. Verifiers never switch and are placed by random, out-degree, "
        "betweenness, PageRank, HITS hub/authority, or greedy simulation (Kempe et al.). A Matplotlib "
        "FuncAnimation module loops through history to turn switched nodes red, animates one agent deciding "
        "as four sources flip red one by one against q, and renders before-and-after comparisons to MP4/GIF.",
        body_style,
    ))

    story.append(Paragraph("4. Implementation", h1_style))
    story.append(Paragraph(
        "Written in Python 3.12 with NetworkX 3.6 (graphs, SCCs, betweenness, generators), Matplotlib 3.10 "
        "(FuncAnimation), Pillow, FFmpeg, and pytest (22 unit tests). HITS, scaled PageRank, BFS layers, local "
        "clustering, overlap, Girvan–Newman, threshold cascades, cluster density, and Bayesian herding implement "
        "the CECS 427 rules directly. Datasets cover AuraScan (12 agents), a cyclical research-team baseline "
        "(19 agents), and 200-agent ER/BA/WS graphs, all reproducible via run_experiments.sh.",
        body_style,
    ))

    story.append(Paragraph("5. Testing and Results", h1_style))
    story.append(Paragraph(
        "All 22 unit tests pass, verifying lecture worked examples (threshold q = 2/5, "
        "CC(A) = 3/10, 8-page PageRank, the urn cascade at reviewer 3, and blocking-cluster density > 1 − q) alongside the AuraScan experiment and animation renderers.",
        body_style,
    ))
    story.append(Paragraph(
        "<b>AuraScan Hypothesis vs. Result:</b> AuraScan forms a genuine bow-tie (IN = 6, SCC core = 3, OUT = 3) "
        "linked by one local bridge (EvidenceSynth–ResearchCache, overlap 0). With LitRetriever "
        "hallucinating at q = 0.25 (a = 3, b = 1), the hypothesis was that <i>out-degree</i> or <i>HITS hub</i> would beat "
        "betweenness, as on 200-agent BA graphs (hub 25.5%, degree 28.2%, betweenness 30.1%). <b>The hypothesis was wrong.</b> As Table 1 and Figure 1 show, degree "
        "and hub both picked IngredientParser (out-degree 6, hub 0.155), which sits upstream of LitRetriever and "
        "intercepted nothing (8/12). PageRank (ContentHub, 0.595) and authority "
        "(ProductCard, 0.144) sat too late in OUT (7/12). Betweenness selected GradeEngine inside the SCC core, "
        "cutting infection to 3/12 and keeping all three OUT agents clean; for a stale cache (ResearchCache seed) "
        "it cut 6/12 to 1/12. <b>The best guard depends on the seed:</b> if RegRetriever errs instead, the claim "
        "bypasses GradeEngine through OrganMapper and ContentHub, and no single verifier beats 7/12; guarding "
        "GradeEngine and OrganMapper together gives 4/12. Raising q to 0.30, or only EvidenceSynth to 0.50, stopped "
        "LitRetriever at 1/12. Across 24 "
        "random-seed trials at k = 1, betweenness led all heuristics (43.4% vs. 49.3% for hub/degree); at k = 2, "
        "hub won (32.6% vs. 38.9%) because its second pick is GradeEngine. ER/BA/WS graphs tip near q ≈ 0.30; "
        "20 sequential reviewers (accuracy 0.60) reach 70% accuracy vs. 81% for independent majority voting.",
        body_style,
    ))

    # Compact Table 1
    tbl_data = [
        ["AuraScan Scenario (12 agents, q = 0.25)", "Verifier Placed", "Infected", "Steps"],
        ["LitRetriever seed, no verifiers (a = 3, b = 1)", "None", "8/12 (66.7%)", "5"],
        ["LitRetriever seed, q = 0.30 (or synthesizer = 0.50)", "None", "1/12 (8.3%)", "0"],
        ["LitRetriever seed, 1 verifier: degree or HITS hub", "IngredientParser", "8/12 (66.7%)", "5"],
        ["LitRetriever seed, 1 verifier: PageRank / authority", "ContentHub / ProductCard", "7/12 (58.3%)", "4 / 5"],
        ["LitRetriever seed, 1 verifier: betweenness", "GradeEngine", "3/12 (25.0%)", "2"],
        ["LitRetriever seed, 1 verifier: greedy (local bridge)", "EvidenceSynth", "1/12 (8.3%)", "0"],
        ["RegRetriever seed, 1 verifier: betweenness", "GradeEngine", "7/12 (58.3%)", "2"],
        ["ResearchCache seed: hub vs. betweenness", "Parser vs. GradeEngine", "6/12 vs. 1/12", "3 vs. 0"],
    ]
    tbl = Table(tbl_data, colWidths=[2.95 * inch, 1.65 * inch, 1.25 * inch, 0.65 * inch])
    tbl.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), "Times-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Times-Roman"),
        ("FONTSIZE", (0, 0), (-1, -1), 9.2),
        ("LEADING", (0, 0), (-1, -1), 10.6),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eef2f6")),
        ("LINEABOVE", (0, 0), (-1, 0), 0.8, colors.black),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black),
        ("LINEBELOW", (0, -1), (-1, -1), 0.8, colors.black),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f9fafb")]),
        ("ALIGN", (2, 0), (-1, -1), "CENTER"),
        ("TOPPADDING", (0, 0), (-1, -1), 1.8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.8),
    ]))
    story.append(Spacer(1, 2))
    story.append(tbl)
    story.append(Paragraph("Table 1. Linear threshold cascade outcomes on the 12-agent AuraScan workflow.", caption_style))

    img = Image(FIG_PATH, width=6.15 * inch, height=1.72 * inch)
    story.append(img)
    story.append(Paragraph(
        "Figure 1. AuraScan without verifiers (left, 8/12) vs. one betweenness verifier on GradeEngine (right, blocked at 3/12).",
        caption_style,
    ))

    story.append(Paragraph("6. Evaluation", h1_style))
    story.append(Paragraph(
        "<b>Strengths:</b> The modules implement CECS 427 theory and pass lecture-verified tests; the "
        "AuraScan experiment shows that in this directed pipeline a bottleneck can beat the biggest hub, depending on "
        "where the error starts; and FuncAnimation makes "
        "multi-step spread intuitive. <b>Limitations:</b> Binary states omit confidence decay or self-correction; "
        "greedy knows the seed (upper bound); and the AuraScan graph is a conceptual abstraction. "
        "<b>Improvements:</b> Weighted trust edges, recovery dynamics, seed-agnostic defense, and real audit logs.",
        body_style,
    ))

    story.append(Paragraph("7. Team Contributions", h1_style))
    story.append(Paragraph(
        "Individual project by <b>Armin Rad</b>: problem formulation, AuraScan 12-agent workflow design, all Python "
        "modules (network/link analysis, cascades, herding, defenses, CLI, FuncAnimation visuals), tests, "
        "experiments, and documentation. Generative AI tools (Google Antigravity, Claude Code) assisted with the "
        "report, README, slides, demo clips, script, and video editing.",
        body_style,
    ))

    # ---- PAGE 4: REFERENCES (excluded from 2-page limit) ----
    story.append(PageBreak())
    story.append(Paragraph("References", ParagraphStyle("RefH", fontName="Times-Bold", fontSize=14, leading=18, spaceAfter=10)))
    refs = [
        "[1] K. Nguyen, CECS 427: Dynamic Networks lecture slides (Graphs; Strong and Weak Ties; Games; Cascading Behavior in Networks; Information Cascades; The Web, Link Analysis and Web Search). California State University, Long Beach, 2026.",
        "[2] D. Easley and J. Kleinberg, <i>Networks, Crowds, and Markets: Reasoning about a Highly Connected World</i>. Cambridge University Press, 2010, Ch. 2, 3, 6, 13, 14, 16, 19.",
        "[3] M. Granovetter, “The strength of weak ties,” <i>American Journal of Sociology</i>, vol. 78, no. 6, pp. 1360–1380, 1973.",
        "[4] M. Girvan and M. E. J. Newman, “Community structure in social and biological networks,” <i>Proceedings of the National Academy of Sciences</i>, vol. 99, no. 12, pp. 7821–7826, 2002.",
        "[5] A. Broder, R. Kumar, F. Maghoul, P. Raghavan, S. Rajagopalan, R. Stata, A. Tomkins, and J. Wiener, “Graph structure in the Web,” <i>Computer Networks</i>, vol. 33, no. 1–6, pp. 309–320, 2000.",
        "[6] J. Kleinberg, “Authoritative sources in a hyperlinked environment,” <i>Journal of the ACM</i>, vol. 46, no. 5, pp. 604–632, 1999.",
        "[7] S. Brin and L. Page, “The anatomy of a large-scale hypertextual Web search engine,” <i>Computer Networks and ISDN Systems</i>, vol. 30, pp. 107–117, 1998.",
        "[8] S. Bikhchandani, D. Hirshleifer, and I. Welch, “A theory of fads, fashion, custom, and cultural change as informational cascades,” <i>Journal of Political Economy</i>, vol. 100, no. 5, pp. 992–1026, 1992.",
        "[9] D. Kempe, J. Kleinberg, and É. Tardos, “Maximizing the spread of influence through a social network,” in <i>Proc. ACM SIGKDD</i>, 2003, pp. 137–146.",
        "[10] P. Erdös and A. Rényi, “On random graphs I,” <i>Publicationes Mathematicae</i>, vol. 6, pp. 290–297, 1959; A.-L. Barabási and R. Albert, <i>Science</i>, vol. 286, pp. 509–512, 1999; D. J. Watts and S. H. Strogatz, <i>Nature</i>, vol. 393, pp. 440–442, 1998.",
        "[11] A. Hagberg, D. Schult, and P. Swart, “Exploring Network Structure, Dynamics, and Function using NetworkX,” <i>SciPy</i>, 2008; J. D. Hunter, “Matplotlib: A 2D graphics environment,” <i>Computing in Science & Engineering</i>, vol. 9, no. 3, pp. 90–95, 2007; Pillow, FFmpeg, ReportLab, and pytest documentation.",
    ]
    for r in refs:
        story.append(Paragraph(r, ref_style))

    doc.build(story)
    print("Built:", FIG_PATH)
    print("Built:", PDF_PATH)


if __name__ == "__main__":
    build_pdf()
