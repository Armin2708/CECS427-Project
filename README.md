# AgentNet: Hallucination Cascades in Multi-Agent AI Networks

**CECS 427 Dynamic Networks project.** Author: Armin Rad

**Presentation video:** https://youtu.be/Awt139_LKLc

AI systems are increasingly built as *teams of agents*: a planner hands out tasks, search agents
retrieve information, summarizers condense it into a shared memory, and writers, coders and
reviewers build on each other's outputs. When one agent hallucinates (states something false with
confidence), every agent that reads its output may adopt the false claim, and the error can cascade
through the whole system.

AgentNet models an agent team as a **directed network** and studies that spread with the models
from CECS 427: the networked coordination game and linear threshold model, clusters, BFS,
strong and weak ties, link analysis (HITS, PageRank) and information cascades. It answers:
*how far does one hallucination spread, and where should a few fact-checking "verifier" agents go
to stop it?*

## Course topics used

| Lecture | What AgentNet implements | Where |
|---|---|---|
| Graphs | Directed graph of agents; BFS layers and shortest contamination path; connected components and giant component; Erdős–Rényi G(n, p) networks | `network.py` |
| Strong and Weak Ties | Local clustering coefficient; neighborhood overlap; local bridges; Girvan–Newman partitioning by edge betweenness into agent teams | `network.py` |
| The Web, Link Analysis | Strongly connected components and bow-tie structure; HITS hubs/authorities and scaled PageRank, written as the lecture's update rules; used as verifier strategies | `network.py`, `linkanalysis.py`, `defense.py` |
| Games | Coordination game on each reading link: payoff a for both accepting, b for both rejecting | `cascade.py` |
| Cascading Behavior in Networks | Threshold q = b/(a+b); linear threshold model from initial adopters; complete cascades; cluster density and the claim that clusters are the only obstacles to cascades; heterogeneous thresholds | `cascade.py` |
| Information Cascades | Sequential reviewer agents with private signals; Bayes' rule; a cascade starts when inferred accepts and rejects differ by 2; cascades can be wrong | `herding.py` |

## Network model

| Element | Meaning |
|---|---|
| Node | An AI agent (planner, search, summarizer, memory, coder, writer, ...) |
| Directed edge `u -> v` | Agent `v` reads agent `u`'s output (`u` is one of `v`'s sources) |
| Behavior A / B | A = has accepted the false claim, B = rejects it |
| Initial adopters | The hallucinating agent(s) |
| Threshold `q` | An agent switches to A once at least a fraction `q` of its sources use A; `q = b/(a+b)` from the coordination payoffs |
| Verifier | A fact-checking agent that never switches to A |

## Installation

Requires Python 3.9+.

```bash
git clone https://github.com/Armin2708/CECS427-Project.git
cd CECS427-Project
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Running

All commands run from the repository's top folder. `python -m agentnet <command> -h` lists every option.

```bash
D=data/research_team.csv     # on Windows type the path in full

# Network summary: components, clustering, bow-tie, local bridges
python -m agentnet info --data $D

# BFS layers from an agent, bow-tie, clustering, local bridges, Girvan-Newman teams (+ team map)
python -m agentnet structure --data $D --source SearchB --groups 5 --out results/teams.png

# Scaled PageRank and HITS hub/authority scores
python -m agentnet rank --data $D

# Linear threshold cascade; q from coordination payoffs: q = b/(a+b) = 3/10
python -m agentnet simulate --data $D --seeds SearchB --a 7 --b 3 --out results/cascade.png

# Heterogeneous thresholds: only the summarizers are skeptical
python -m agentnet simulate --data $D --seeds SearchB --q 0.3 --role-q summarizer=0.6

# Two verifiers placed by a strategy: random, degree, betweenness, pagerank, hub, authority, greedy
python -m agentnet simulate --data $D --seeds SearchB --q 0.3 --verifiers 2 --strategy hub

# BFS shortest contamination path
python -m agentnet path --data $D --source SearchB --target Publisher

# Random 200-agent networks: cascade size vs q, and strategy comparison
python -m agentnet sweep --gen ws --n 200 --seeds A0 --out results/sweep.png
python -m agentnet compare --gen ba --n 200 --q 0.25 --verifiers 10 --num-seeds 2 --trials 20 --out results/compare.png

# Information cascade among 20 sequential reviewer agents with 60%-accurate checks
python -m agentnet herd --n 20 --acc 0.6 --out results/herding.png
```

### Using your own data

Make a CSV with header `source,target` (optionally `source_role,target_role`); each row means
*target reads source's output*. Pass it with `--data yourfile.csv`.

## Testing

```bash
python -m pytest -q          # 20 unit tests
bash run_experiments.sh      # reproduces every result and figure in the report and slides
```

Several tests reproduce worked examples from the lecture slides: the threshold formula
(a = 3, b = 2 gives q = 2/5) and the cascade from initial adopters v and w; the clustering
coefficient example CC(A) = 3/10; the 8-page PageRank example (1/2, 1/8 after one update;
5/16 after two; equilibrium 4/13, 2/13, 1/13); and the urn experiment (Pr = 2/3, cascade after
two matching guesses). Others check local bridges, Girvan–Newman, the bow-tie, BFS layers,
heterogeneous thresholds, the cluster claim on ER/BA/WS networks, and input validation.

## Project structure

```
CECS427-Project/
  agentnet/network.py      graph building, BFS, bow-tie, clustering, overlap, local bridges, Girvan-Newman
  agentnet/linkanalysis.py HITS and scaled PageRank (lecture update rules)
  agentnet/cascade.py      coordination game threshold, linear threshold model, cluster density
  agentnet/defense.py      verifier placement strategies
  agentnet/herding.py      sequential information cascade model
  agentnet/visualize.py    matplotlib figures
  agentnet/cli.py          command-line interface
  data/research_team.csv   sample 19-agent research-assistant workflow (simulated, student-created)
  tests/test_agentnet.py   unit tests
  sweep_topologies.py      threshold sweep on ER, BA, WS networks
  run_experiments.sh       reproduces all results
  results/                 generated figures
  docs/AgentNet_Report.pdf project report
```

## Dependencies

- [NetworkX](https://networkx.org/) 3.x: graph data structures, random graph generators, SCCs, edge/node betweenness
- [Matplotlib](https://matplotlib.org/) 3.x: figures
- [pytest](https://pytest.org/): tests

## Sample data

`data/research_team.csv` is a **simulated, student-created** 19-agent "AI research assistant"
workflow (orchestrator, planner, 3 search agents, 3 summarizers, shared memory, analyst,
2 coders, tester, chart maker, writer, critic, editor, translator, publisher; 47 reading links).
Random networks are generated by NetworkX at run time.

## Citations

- K. Nguyen, CECS 427 Dynamic Networks lecture slides (Graphs; Strong and Weak Ties; Games; Cascading Behavior in Networks; Information Cascades; The Web, Link Analysis and Web Search), CSULB.
- D. Easley and J. Kleinberg, *Networks, Crowds, and Markets*, Cambridge University Press, 2010 (Ch. 2, 3, 6, 13, 14, 16, 19).
- M. Granovetter, "The Strength of Weak Ties," *American Journal of Sociology*, 78(6), 1973.
- M. Girvan and M. E. J. Newman, "Community structure in social and biological networks," *PNAS*, 99(12), 2002.
- J. Kleinberg, "Authoritative sources in a hyperlinked environment," *Journal of the ACM*, 46(5), 1999 (HITS).
- S. Brin and L. Page, "The anatomy of a large-scale hypertextual Web search engine," WWW 1998 (PageRank).
- S. Bikhchandani, D. Hirshleifer, I. Welch, "A theory of fads, fashion, custom, and cultural change as informational cascades," *Journal of Political Economy*, 100(5), 1992.
- D. Kempe, J. Kleinberg, É. Tardos, "Maximizing the spread of influence through a social network," KDD 2003 (greedy selection).
- P. Erdős and A. Rényi, 1959; A.-L. Barabási and R. Albert, *Science* 1999; D. J. Watts and S. H. Strogatz, *Nature* 1998 (random network models).
- A. Hagberg, D. Schult, P. Swart, "Exploring Network Structure, Dynamics, and Function using NetworkX," SciPy 2008. J. D. Hunter, "Matplotlib," *CiSE* 2007.
- Generative AI (Claude, Anthropic) was used to help draft code and documentation; all code was reviewed and is explained by the author.

## Contributions

- **Armin Rad**: problem definition, network model, all code (simulation, structure analysis, link analysis, herding, defenses, CLI, visualization), tests, experiments, README, report and presentation.
