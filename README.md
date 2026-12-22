# AgentNet: Hallucination Cascades in Multi-Agent Systems

**CECS 427: Dynamic Networks**: Individual Project by **Armin Rad**

**Video presentation (16 min):** https://youtu.be/49tECjwCdB4

Modern software workflows increasingly chain specialized automated agents together: scanners ingest raw inputs, parsers extract structure, retrievers pull external sources, synthesizers write into a shared cache, and downstream graders and UI surfaces consume those outputs. When one upstream agent produces a false or over-confident claim (a hallucination), downstream agents that rely on it can adopt the error and pass it all the way to the user.

**AgentNet** models these multi-agent workflows as **directed networks** and analyzes error propagation using core CECS 427 Dynamic Networks models: directed paths and BFS, strong and weak ties, local bridges, Girvan–Newman community partitioning, bow-tie SCC decomposition, HITS and PageRank link analysis, networked coordination games, linear threshold cascades, sequential information cascades (herding), and **step-by-step Matplotlib `FuncAnimation` cascade visualizations**.

---

## Primary Case Study: AuraScan's 12-Agent Evidence Workflow

To test AgentNet on a real architecture I know firsthand, I modeled the high-level conceptual pipeline of **AuraScan** (a consumer product barcode and ingredient-label scanner that produces cited ingredient risk cards, organ-impact views, personalized fit checks, and category summaries) as a 12-agent, 29-edge directed network in [data/aurascan_workflow.csv](data/aurascan_workflow.csv). Each edge `u -> v` means **agent `v` reads agent `u`'s output**.

### Who Reads Whom, and Why

| Agent | Role | Reads From (Upstream Sources) | Why |
|---|---|---|---|
| `LabelScanner` | `ingestion` | *(entry point)* | Scans barcode or label photo and resolves product metadata |
| `IngredientParser` | `parser` | `LabelScanner` | Extracts normalized ingredient names, label order, and exposure route |
| `RegRetriever` | `retriever` | `IngredientParser` | Pulls official regulatory opinions and toxicology lists for parsed ingredients |
| `LitRetriever` | `retriever` | `IngredientParser` | Queries peer-reviewed literature and systematic reviews |
| `InstRetriever` | `retriever` | `IngredientParser` | Pulls public-health and medical institution monographs |
| `EvidenceSynth` | `synthesizer` | `IngredientParser`, `RegRetriever`, `LitRetriever`, `InstRetriever` | Synthesizes all four upstream inputs into structured findings and citations |
| `ResearchCache` | `cache` | `EvidenceSynth`, `GradeEngine`, `OrganMapper` | Stores structured ingredient cards, graded snapshots, and organ tags for reuse |
| `GradeEngine` | `grader` | `LabelScanner`, `IngredientParser`, `RegRetriever`, `ResearchCache` | Combines cached findings, regulatory floors, and label exposure context into risk grades |
| `OrganMapper` | `analyzer` | `IngredientParser`, `RegRetriever`, `GradeEngine` | Maps graded risk signals onto body-system / organ-impact views |
| `Personalizer` | `personalizer` | `LabelScanner`, `GradeEngine`, `OrganMapper` | Evaluates graded findings and organ alerts against user dietary/health rules |
| `ProductCard` | `surface` | `LabelScanner`, `GradeEngine`, `OrganMapper`, `Personalizer` | Renders the live user-facing Scan–Read–Decide product view |
| `ContentHub` | `publisher` | `RegRetriever`, `OrganMapper`, `Personalizer`, `ProductCard` | Publishes category rankings, comparisons, and educational summaries |

Structurally, AuraScan's workflow forms a classic **bow-tie** (`IN = 6`, `SCC core = 3` [`ResearchCache`, `GradeEngine`, `OrganMapper`], `OUT = 3` [`Personalizer`, `ProductCard`, `ContentHub`]) with **one local bridge** (neighborhood overlap `0`): **`EvidenceSynth -- ResearchCache`**, which joins the upstream retrieval/synthesis side to the core caching and grading loop.

---

## Own Experiment: Hypothesis vs. Result

### Question and Hypothesis
Suppose `LitRetriever` hallucinates a false claim at threshold `q = 0.25` (payoffs `a = 3, b = 1`, meaning an agent adopts the claim if at least 1 of 4 sources reports it). With a budget of **1 fact-checking verifier**, which network centrality heuristic will contain the cascade best?

- **Hypothesis:** On the 19-agent `research_team.csv` baseline and 200-agent Barabási–Albert networks, **out-degree** and **HITS hub** consistently beat betweenness and PageRank because hubs feed the most readers. The hypothesis was that **out-degree / HITS hub** would again be the top heuristic on AuraScan's workflow, while **betweenness** would trail behind.

### Actual Results

| Scenario (12 agents, `q = 0.25`) | Verifier Chosen | Final Infected | Steps | Outcome |
|---|---|---|---|---|
| `LitRetriever` seed, no verifiers | - | **8/12 (66.7%)** | 5 | Reaches `ProductCard` and `ContentHub` |
| `LitRetriever` seed, `q = 0.30` (or `synthesizer=0.50`) | - | **1/12 (8.3%)** | 0 | Blocked by cluster of density `0.75 > 1 - q` |
| `LitRetriever` seed, 1 verifier by **degree** or **HITS hub** | `IngredientParser` | **8/12 (66.7%)** | 5 | **Failed completely**: zero reduction |
| `LitRetriever` seed, 1 verifier by **PageRank** | `ContentHub` | **7/12 (58.3%)** | 4 | Too late: downstream sink |
| `LitRetriever` seed, 1 verifier by **HITS authority** | `ProductCard` | **7/12 (58.3%)** | 5 | Too late: still hits `ContentHub` |
| `LitRetriever` seed, 1 verifier by **betweenness** | `GradeEngine` | **3/12 (25.0%)** | 2 | **Best heuristic**: keeps all 3 `OUT` agents clean |
| `LitRetriever` seed, 1 verifier by **greedy** | `EvidenceSynth` | **1/12 (8.3%)** | 0 | Upper bound: guards the sole local bridge |
| `RegRetriever` seed, 1 verifier by **betweenness** | `GradeEngine` | **7/12 (58.3%)** | 2 | **Bypassed** through `OrganMapper` and `ContentHub` |
| `RegRetriever` seed, 2 verifiers chosen by hand | `GradeEngine`, `OrganMapper` | **4/12 (33.3%)** | 2 | `ContentHub` still infected |
| `ResearchCache` seed (stale cache), no verifiers | - | **6/12 (50.0%)** | 3 | Reaches all 3 `OUT` agents |
| `ResearchCache` seed, 1 verifier by **degree / hub** | `IngredientParser` | **6/12 (50.0%)** | 3 | **Failed completely** |
| `ResearchCache` seed, 1 verifier by **betweenness** | `GradeEngine` | **1/12 (8.3%)** | 0 | **Matches greedy**: stops cache poisoning cold |

### Why the Hypothesis Was Wrong
The hypothesis failed because **network topology matters as much as node degree**:
1. On `research_team.csv`, every node belongs to a single giant strongly connected component (`SCC = 19, IN = 0, OUT = 0`), so verifying a high out-degree hub cuts feedback loops everywhere.
2. AuraScan is a **directed bow-tie pipeline** (`IN -> SCC -> OUT`). Its top out-degree and HITS hub node is `IngredientParser` (out-degree `6`, hub score `0.155`), which sits **upstream** of `LitRetriever` and `ResearchCache`. Verifying it intercepts nothing once retrieval or cache contamination begins.
3. PageRank (`ContentHub`, `0.595`) and HITS authority (`ProductCard`, `0.144`) fail for the opposite reason: they concentrate in the `OUT` component, *after* the false claim has already corrupted grading and organ mapping.
4. **Betweenness centrality** targets the true directed chokepoint: `GradeEngine` inside the `SCC` core: cutting the `LitRetriever` cascade from `8/12` down to `3/12` (keeping all 3 `OUT` agents clean) and cutting stale-cache poisoning from `6/12` to `1/12`. Across 24 random-seed trials with `k = 1` verifier, betweenness remained the #1 heuristic (`43.4%` mean adopters vs. `49.3%` for degree/hub and `57.6%` with no defense). Only at `k = 2` verifiers does HITS hub overtake betweenness (`32.6%` vs. `38.9%`), because the second-ranked hub is `GradeEngine` itself.

### The Best Guard Depends on the Seed
If `RegRetriever` is the agent that errs, `GradeEngine` no longer protects the output: `OrganMapper` and `ContentHub` read `RegRetriever` directly. No single verifier gets below `7/12`. These results come from one 12-agent model, so they are not a general rule for every pipeline.

---

## CECS 427 Concepts Implemented

| Course Topic | Implementation in AgentNet | Module |
|---|---|---|
| Graphs & Connectivity | Directed edge-list loader, BFS contamination layers, shortest contamination paths, weakly connected components, Erdős–Rényi `G(n, p)` | `agentnet/network.py` |
| Strong & Weak Ties | Local clustering coefficient, neighborhood overlap, local bridges, Girvan–Newman divisive partitioning by edge betweenness | `agentnet/network.py` |
| The Web & Link Analysis | Bow-tie decomposition (`IN`, `SCC`, `OUT`, `other`), HITS hub/authority update rules, scaled PageRank (`s = 0.85`) | `agentnet/network.py`, `agentnet/linkanalysis.py` |
| Networked Coordination Games & Cascades | Payoff threshold `q = b / (a + b)`, synchronous linear threshold model, heterogeneous per-role thresholds, blocking cluster density `> 1 - q` | `agentnet/cascade.py` |
| Defense & Influence Blocking | Verifier placement via random, out-degree, betweenness, PageRank, HITS hub, HITS authority, and Kempe–Kleinberg–Tardos greedy | `agentnet/defense.py` |
| Information Cascades (Herding) | Sequential reviewer agents with private checks and Bayes' rule; cascade onset when inferred accepts and rejects differ by 2 | `agentnet/herding.py` |
| Dynamic Visualization | Step-by-step cascade animation, single-agent threshold decision animation, and synchronized before/after verifier comparison (`FuncAnimation`) | `agentnet/visualize.py` |

---

## Installation

Requires **Python 3.9+** and `ffmpeg` (optional, for `.mp4` export; `.gif` works out of the box with Pillow).

```bash
git clone https://github.com/Armin2708/CECS427-Project.git
cd CECS427-Project
python3 -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

---

## Running AgentNet

Run all commands from the repository root (`python3 -m agentnet <command> -h` lists all flags).

### Core Analysis & Simulation (AuraScan Workflow)
```bash
A=data/aurascan_workflow.csv

# Network summary: bow-tie, clustering, local bridges, top out-degree agents
python3 -m agentnet info --data $A

# BFS layers from LitRetriever, local bridges, Girvan-Newman groups
python3 -m agentnet structure --data $A --source LitRetriever --groups 3 --out results/aurascan_teams.png

# Scaled PageRank and HITS hub/authority rankings
python3 -m agentnet rank --data $A

# Linear threshold cascade from payoffs a=3, b=1 -> q = b/(a+b) = 0.25
python3 -m agentnet simulate --data $A --seeds LitRetriever --a 3 --b 1 --out results/aurascan_noverif.png

# Heterogeneous thresholds: make only the synthesizer skeptical (q = 0.50)
python3 -m agentnet simulate --data $A --seeds LitRetriever --q 0.25 --role-q synthesizer=0.50

# Place 1 verifier using betweenness vs. hub vs. greedy
python3 -m agentnet simulate --data $A --seeds LitRetriever --q 0.25 --verifiers 1 --strategy betweenness --out results/aurascan_betweenness.png
python3 -m agentnet simulate --data $A --seeds LitRetriever --q 0.25 --verifiers 1 --strategy hub
python3 -m agentnet simulate --data $A --seeds LitRetriever --q 0.25 --verifiers 1 --strategy greedy

# Shortest directed contamination path via BFS
python3 -m agentnet path --data $A --source LitRetriever --target ContentHub
```

### Video Animations (Matplotlib `FuncAnimation`)
AgentNet generates `.mp4` (H.264 via `ffmpeg`) or `.gif` (via Pillow) animations directly from `run_cascade`'s step-by-step `history`:

```bash
# 1. AuraScan cascade spreading step by step (nodes turn red wave by wave)
python3 -m agentnet animate --data data/aurascan_workflow.csv --seeds LitRetriever --q 0.25 \
  --fps 0.85 --out results/anim_aurascan_cascade.mp4

# 2. One agent deciding: four upstream sources turn red one at a time until q is passed
python3 -m agentnet decide --agent EvidenceSynth \
  --sources LitRetriever RegRetriever InstRetriever IngredientParser \
  --q 0.50 --fps 0.85 --out results/anim_agent_decision.mp4

# 3. Before vs. After: synchronized side-by-side without vs. with 1 betweenness verifier
python3 -m agentnet animate --data data/aurascan_workflow.csv --seeds LitRetriever --q 0.25 \
  --verifiers 1 --strategy betweenness --before-after --fps 0.85 \
  --out results/anim_before_after.mp4
```

### Random Networks & Sequential Herding
```bash
python3 sweep_topologies.py
python3 -m agentnet compare --gen ba --n 200 --q 0.25 --verifiers 10 --num-seeds 2 --trials 20 --out results/s5_compare_ba.png
python3 -m agentnet herd --n 20 --acc 0.6 --out results/s6_herding.png
```

### Using Your Own Network CSV
Create any CSV with header `source,target[,source_role,target_role]` where each row means `target` reads `source`, and pass `--data path/to/file.csv`.

---

## Testing & Reproducibility

```bash
python3 -m pytest -v         # 22 unit tests (lecture worked examples, AuraScan experiment, animations)
bash run_experiments.sh      # reproduces every table, figure, and MP4/GIF animation in results/
```

The test suite verifies textbook worked examples from CECS 427 (payoff threshold `q = 2/5` and the `v, w` cascade; clustering coefficient `CC(A) = 3/10`; neighborhood overlap and local bridges; Girvan–Newman triangle split; 8-page PageRank updates and equilibrium `4/13, 2/13, 1/13`; bow-tie decomposition; Bayes' rule urn cascade at the third reviewer; blocking cluster density `> 1 - q` across ER/BA/WS graphs) alongside the AuraScan workflow experiment and all three `FuncAnimation` renderers.

---

## Project Structure

```
CECS427-Project/
  agentnet/
    network.py           graph loading, ER/BA/WS generators, BFS, bow-tie, clustering, local bridges, Girvan-Newman
    linkanalysis.py      HITS (hub/authority) and scaled PageRank update rules
    cascade.py           coordination game threshold, linear threshold model, blocking cluster density
    defense.py           verifier placement strategies (random, degree, betweenness, PageRank, HITS, greedy)
    herding.py           sequential information cascade model with Bayes' rule
    visualize.py         static figures and Matplotlib FuncAnimation renderers (MP4/GIF)
    cli.py               command-line interface (info, structure, rank, simulate, animate, decide, sweep, compare, path, herd)
  data/
    aurascan_workflow.csv  12-agent AuraScan evidence-pipeline network (primary case study)
    research_team.csv      19-agent simulated research-assistant network (cyclical SCC baseline)
  tests/test_agentnet.py 22 unit tests
  sweep_topologies.py    threshold sweep across 200-agent ER, BA, and WS networks
  run_experiments.sh     end-to-end reproduction script for all results and animations
  results/               generated figures and MP4/GIF video animations
  docs/Presentation_Slides.pptx  slide deck with embedded demo videos
  docs/slides/           browser version of the deck, its videos, and the build scripts
  docs/Presentation_Script.md  spoken script, one section per slide
  docs/build_report.py   builds the report PDF (needs reportlab)
  docs/AgentNet_Report.pdf  two-page CECS 427 project report (with title page and references)
```

---

## Dependencies & Citations

- **Libraries:** [NetworkX](https://networkx.org/) 3.x (graph structures, random generators, SCCs, betweenness), [Matplotlib](https://matplotlib.org/) 3.x (figures and `FuncAnimation`), [Pillow](https://python-pillow.org/) (GIF rendering), [FFmpeg](https://ffmpeg.org/) (MP4 encoding), [pytest](https://pytest.org/) (testing).
- **Course & Academic References:**
  - K. Nguyen, *CECS 427: Dynamic Networks* lecture notes (Graphs; Strong and Weak Ties; Games; Cascading Behavior in Networks; Information Cascades; The Web, Link Analysis and Web Search), California State University, Long Beach, 2026.
  - D. Easley and J. Kleinberg, *Networks, Crowds, and Markets*, Cambridge University Press, 2010 (Ch. 2, 3, 6, 13, 14, 16, 19).
  - M. Granovetter, "The Strength of Weak Ties," *American Journal of Sociology*, 78(6), 1973.
  - M. Girvan and M. E. J. Newman, "Community structure in social and biological networks," *PNAS*, 99(12), 2002.
  - J. Kleinberg, "Authoritative sources in a hyperlinked environment," *Journal of the ACM*, 46(5), 1999.
  - S. Brin and L. Page, "The anatomy of a large-scale hypertextual Web search engine," *Computer Networks and ISDN Systems*, 30, 1998.
  - A. Broder et al., "Graph structure in the Web," *Computer Networks*, 33(1–6), 2000.
  - S. Bikhchandani, D. Hirshleifer, and I. Welch, "A theory of fads, fashion, custom, and cultural change as informational cascades," *Journal of Political Economy*, 100(5), 1992.
  - D. Kempe, J. Kleinberg, and É. Tardos, "Maximizing the spread of influence through a social network," *Proc. ACM KDD*, 2003.
  - P. Erdős and A. Rényi (1959); A.-L. Barabási and R. Albert (*Science*, 1999); D. J. Watts and S. H. Strogatz (*Nature*, 1998).
  - A. Hagberg, D. Schult, and P. Swart, "Exploring Network Structure, Dynamics, and Function using NetworkX," *SciPy*, 2008; J. D. Hunter, "Matplotlib: A 2D graphics environment," *CiSE*, 2007.

## Author Contributions

- **Armin Rad** (individual project): problem formulation, AuraScan 12-agent workflow design, graph/link-analysis/cascade/herding/defense engine, Matplotlib `FuncAnimation` animations, CLI, 22 unit tests, prediction-vs-result experiments, documentation, report, and presentation.

## AI Assistance

Generative AI tools (Google Antigravity, Claude Code) assisted with the report, README, slides, demo clips, presentation script, and video editing and captions.
