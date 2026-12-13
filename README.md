# AgentNet: Hallucination Cascades in Multi-Agent AI Networks

**CECS 427 Group Project, Dynamic Networks.** Author: Armin Rad

Modern AI systems are increasingly built as *teams of agents*: a planner hands tasks to search
agents, summarizers condense what they find, a shared memory stores it, and writers, coders and
reviewers build on each other's outputs. If one agent hallucinates (states something false with
confidence), every agent that reads its output may repeat it, and the error can cascade through the
whole system.

AgentNet models this as a **directed network** and simulates the spread with the **threshold
cascade model** from CECS 427 (Easley & Kleinberg, Ch. 19). It then asks a design question:
*with a budget of k fact-checking "verifier" agents, where should they go to contain a cascade?*

## Network model

| Element | Meaning |
|---|---|
| Node | An AI agent (planner, retriever, summarizer, memory, coder, writer, ...) |
| Directed edge `u -> v` | Agent `v` reads / consumes agent `u`'s output |
| State | Each agent is *clean* or *corrupted* (has accepted the false claim) |
| Threshold `q` | An agent becomes corrupted once at least a fraction `q` of its sources are corrupted (low `q` = gullible, high `q` = skeptical) |
| Verifier | An agent that fact-checks everything and never becomes corrupted |

## Features

- Load a real agent workflow from CSV, or generate random networks: Erdos-Renyi (`er`),
  Barabasi-Albert hubs (`ba`), Watts-Strogatz clustered teams (`ws`)
- Round-by-round threshold cascade simulation with chosen seed (hallucinating) agents
- Checks the **cascade/cluster theorem**: when a cascade stops, the clean agents form a cluster of density > 1 - q
- Verifier placement strategies: `random`, `out_degree` (most-read agents), `betweenness` (brokers), `greedy` (simulation-based)
- BFS shortest **contamination path** between two agents
- Network summary (density, clustering, connected components)
- Figures: colored cascade map, threshold sweep curves, strategy comparison bar chart

## Installation

Requires Python 3.9+.

```bash
git clone https://github.com/Armin2708/CECS427-Project.git
cd CECS427-Project
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Running

All commands are run from the repository's top folder.

```bash
# Network summary
python -m agentnet info --data data/research_team.csv

# Simulate: SearchB hallucinates, agents believe a claim if 30% of their sources say it
python -m agentnet simulate --data data/research_team.csv --seeds SearchB --q 0.3 --out results/cascade.png

# Same with 2 verifiers placed greedily
python -m agentnet simulate --data data/research_team.csv --seeds SearchB --q 0.3 --verifiers 2 --strategy greedy

# Random 200-agent hub network
python -m agentnet simulate --gen ba --n 200 --seeds A0 A5 --q 0.25 --verifiers 10 --strategy out_degree --out results/ba.png

# Cascade size for q = 0.05 ... 1.0
python -m agentnet sweep --gen ws --n 200 --seeds A0 --out results/sweep.png

# Compare all verifier strategies over 20 random seed sets
python -m agentnet compare --gen ba --n 200 --q 0.25 --verifiers 10 --num-seeds 2 --trials 20 --out results/compare.png

# BFS: fastest route for an error from one agent to another
python -m agentnet path --data data/research_team.csv --source SearchB --target Publisher
```

Use `python -m agentnet <command> -h` to see every option (network size, `--p`, `--m`, `--k`,
`--beta`, `--seed`, etc.).

### Using your own data

Make a CSV with header `source,target` (optionally `source_role,target_role`); each row means
*target reads source's output*. Pass it with `--data yourfile.csv`.

## Testing

```bash
python -m pytest -q          # 8 unit tests
bash run_experiments.sh      # reproduces every scenario and figure in the report (into results/)
```

The unit tests check hand-calculable cases (chains, the exact threshold boundary, verifiers cutting
a chain), that cascades shrink as `q` grows, the cascade/cluster theorem on ER, BA and WS graphs,
input validation, CSV loading, and that greedy placement never makes things worse.

## Project structure

```
CECS427-Project/
  agentnet/network.py    build/load networks, summary stats, BFS path
  agentnet/cascade.py    threshold cascade + cluster density / theorem check
  agentnet/defense.py    verifier placement strategies
  agentnet/visualize.py  matplotlib figures
  agentnet/cli.py        command-line interface
  data/research_team.csv sample 19-agent research-assistant workflow (simulated, student-created)
  tests/test_agentnet.py unit tests
  sweep_topologies.py    scenario 4 script
  run_experiments.sh     reproduces all report results
  results/               generated figures
  docs/AgentNet_Report.pdf  project report
```

## Dependencies

- [NetworkX](https://networkx.org/) 3.x: graph data structures, random graph generators, BFS, betweenness centrality
- [Matplotlib](https://matplotlib.org/) 3.x: figures
- [pytest](https://pytest.org/): tests

## Sample data

`data/research_team.csv` is a **simulated, student-created** dataset describing a 19-agent
"AI research assistant" workflow (orchestrator, planner, 3 search agents, 3 summarizers, shared
memory, analyst, 2 coders, tester, chart maker, writer, critic, editor, translator, publisher).
Random networks are generated by NetworkX at run time.

## Citations

- D. Easley and J. Kleinberg, *Networks, Crowds, and Markets*, Cambridge University Press, 2010, Ch. 19 (threshold cascade model, cluster density theorem).
- M. Granovetter, "Threshold Models of Collective Behavior," *American Journal of Sociology*, 83(6), 1978.
- D. Kempe, J. Kleinberg, E. Tardos, "Maximizing the Spread of Influence through a Social Network," KDD 2003 (greedy node selection).
- A. Hagberg, D. Schult, P. Swart, "Exploring Network Structure, Dynamics, and Function using NetworkX," SciPy 2008.
- J. D. Hunter, "Matplotlib: A 2D Graphics Environment," *Computing in Science & Engineering*, 9(3), 2007.
- Generative AI (Claude, Anthropic) was used to help draft code and documentation; all code was reviewed and is explained by the team.

## Team contributions

- **Armin Rad**: problem definition, network model, all code (simulation, defenses, CLI, visualization), tests, experiments, README and report.
