#!/usr/bin/env bash
# Reproduces every result and figure used in the project report.
set -e
mkdir -p results
D=data/research_team.csv

echo "### Scenario 1: one hallucinating search agent, gullible team (q=0.3)"
python -m agentnet simulate --data $D --seeds SearchB --q 0.3 --out results/s1_team_noverif.png
echo "### Scenario 1b: same, skeptical team (q=0.5)"
python -m agentnet simulate --data $D --seeds SearchB --q 0.5
echo "### Scenario 2: two verifiers, greedy vs. out-degree placement"
python -m agentnet simulate --data $D --seeds SearchB --q 0.3 --verifiers 2 --strategy greedy --out results/s2_team_greedy.png
python -m agentnet simulate --data $D --seeds SearchB --q 0.3 --verifiers 2 --strategy out_degree
echo "### Scenario 3: the shared Memory agent hallucinates"
python -m agentnet simulate --data $D --seeds Memory --q 0.3
echo "### BFS: shortest contamination path"
python -m agentnet path --data $D --source SearchB --target Publisher
echo "### Scenario 4: threshold sweep on three 200-agent random networks"
python sweep_topologies.py
echo "### Scenario 5: verifier strategies, 10 verifiers, 2 random seeds, 20 trials"
python -m agentnet compare --gen ba --n 200 --q 0.25 --verifiers 10 --num-seeds 2 --trials 20 --out results/s5_compare_ba.png
python -m agentnet compare --gen ws --n 200 --q 0.25 --verifiers 10 --num-seeds 2 --trials 20 --out results/s5_compare_ws.png
