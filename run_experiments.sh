#!/usr/bin/env bash
# Reproduces every result and figure used in the report and slides.
set -e
mkdir -p results
D=data/research_team.csv

echo "### Network structure (Graphs, Strong & Weak Ties, Link Analysis)"
python -m agentnet info --data $D
python -m agentnet structure --data $D --source SearchB --groups 5 --out results/teams.png
python -m agentnet rank --data $D
echo "### Scenario 1: SearchB hallucinates; payoffs a=7, b=3 give q = b/(a+b) = 0.3"
python -m agentnet simulate --data $D --seeds SearchB --a 7 --b 3 --out results/s1_team_noverif.png
echo "### Scenario 1b: equal payoffs a=b give q = 0.5"
python -m agentnet simulate --data $D --seeds SearchB --a 1 --b 1
echo "### Scenario 1c: heterogeneous thresholds, only summarizers skeptical"
python -m agentnet simulate --data $D --seeds SearchB --q 0.3 --role-q summarizer=0.6
echo "### Scenario 2: two verifiers, every strategy"
for s in degree betweenness pagerank hub authority greedy; do
  python -m agentnet simulate --data $D --seeds SearchB --q 0.3 --verifiers 2 --strategy $s
done
python -m agentnet simulate --data $D --seeds SearchB --q 0.3 --verifiers 2 --strategy greedy --out results/s2_team_greedy.png
echo "### Scenario 3: the shared Memory agent hallucinates"
python -m agentnet simulate --data $D --seeds Memory --q 0.3
echo "### BFS contamination path"
python -m agentnet path --data $D --source SearchB --target Publisher
echo "### Scenario 4: threshold sweep on 200-agent ER, BA and WS networks"
python sweep_topologies.py
echo "### Scenario 5: verifier strategies, 10 verifiers, 2 random initial adopters, 20 trials"
python -m agentnet compare --gen ba --n 200 --q 0.25 --verifiers 10 --num-seeds 2 --trials 20 --out results/s5_compare_ba.png
python -m agentnet compare --gen ws --n 200 --q 0.25 --verifiers 10 --num-seeds 2 --trials 20 --out results/s5_compare_ws.png
echo "### Scenario 6: information cascade among 20 sequential reviewer agents"
python -m agentnet herd --n 20 --acc 0.6 --out results/s6_herding.png
