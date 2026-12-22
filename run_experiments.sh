#!/usr/bin/env bash
# Reproduces every result, figure, and video animation used in the report and presentation.
set -e
mkdir -p results
PY=${PYTHON:-python3}

A=data/aurascan_workflow.csv
R=data/research_team.csv

echo "==================================================================="
echo "PART 1: AuraScan 12-Agent Workflow Network (Primary Case Study)"
echo "==================================================================="
$PY -m agentnet info --data $A
$PY -m agentnet structure --data $A --source LitRetriever --groups 3 --out results/aurascan_teams.png
$PY -m agentnet rank --data $A

echo "### AuraScan Exp 1: LitRetriever hallucinates; payoffs a=3, b=1 -> q = b/(a+b) = 0.25"
$PY -m agentnet simulate --data $A --seeds LitRetriever --a 3 --b 1 --out results/aurascan_noverif.png

echo "### AuraScan Exp 1b: raise threshold slightly to q = 0.30 (require >1 of 4 sources)"
$PY -m agentnet simulate --data $A --seeds LitRetriever --q 0.30

echo "### AuraScan Exp 1c: heterogeneous thresholds (only EvidenceSynth skeptical, q = 0.50)"
$PY -m agentnet simulate --data $A --seeds LitRetriever --q 0.25 --role-q synthesizer=0.50

echo "### AuraScan Exp 2 (Prediction vs Actual): 1 verifier, every strategy (seed = LitRetriever)"
for s in degree betweenness pagerank hub authority greedy; do
  $PY -m agentnet simulate --data $A --seeds LitRetriever --q 0.25 --verifiers 1 --strategy $s
done
$PY -m agentnet simulate --data $A --seeds LitRetriever --q 0.25 --verifiers 1 --strategy betweenness --out results/aurascan_betweenness.png
$PY -m agentnet simulate --data $A --seeds LitRetriever --q 0.25 --verifiers 1 --strategy greedy --out results/aurascan_greedy.png

echo "### AuraScan Exp 3: stale cache poisoning (seed = ResearchCache, q = 0.25)"
$PY -m agentnet simulate --data $A --seeds ResearchCache --q 0.25
for s in degree betweenness pagerank hub authority greedy; do
  $PY -m agentnet simulate --data $A --seeds ResearchCache --q 0.25 --verifiers 1 --strategy $s
done

echo "### AuraScan Exp 4: 1-verifier vs 2-verifier strategy comparison across random seeds"
$PY -m agentnet compare --data $A --q 0.25 --verifiers 1 --num-seeds 1 --trials 24 --seed 42 --out results/aurascan_compare_k1.png
$PY -m agentnet compare --data $A --q 0.25 --verifiers 2 --num-seeds 1 --trials 24 --seed 42 --out results/aurascan_compare_k2.png

echo "### AuraScan Exp 5: BFS shortest contamination path"
$PY -m agentnet path --data $A --source LitRetriever --target ContentHub

echo "==================================================================="
echo "PART 2: Video Animations (Matplotlib FuncAnimation -> MP4 + GIF)"
echo "==================================================================="
echo "### Animation 1: AuraScan cascade spreading step by step"
$PY -m agentnet animate --data $A --seeds LitRetriever --q 0.25 --fps 0.85 \
  --title "AuraScan Pipeline: Hallucination Cascade (q = 0.25)" \
  --out results/anim_aurascan_cascade.mp4
$PY -m agentnet animate --data $A --seeds LitRetriever --q 0.25 --fps 0.85 \
  --title "AuraScan Pipeline: Hallucination Cascade (q = 0.25)" \
  --out results/anim_aurascan_cascade.gif

echo "### Animation 2: One agent deciding (EvidenceSynth, 4 sources, q = 0.50)"
$PY -m agentnet decide --agent EvidenceSynth \
  --sources LitRetriever RegRetriever InstRetriever IngredientParser \
  --q 0.50 --fps 0.85 \
  --title "One Agent Deciding: EvidenceSynth (q = 0.50)" \
  --out results/anim_agent_decision.mp4
$PY -m agentnet decide --agent EvidenceSynth \
  --sources LitRetriever RegRetriever InstRetriever IngredientParser \
  --q 0.50 --fps 0.85 \
  --title "One Agent Deciding: EvidenceSynth (q = 0.50)" \
  --out results/anim_agent_decision.gif

echo "### Animation 3: Before vs. After (no verifiers vs. 1 betweenness verifier on GradeEngine)"
$PY -m agentnet animate --data $A --seeds LitRetriever --q 0.25 \
  --verifiers 1 --strategy betweenness --before-after --fps 0.85 \
  --title "AuraScan Pipeline: No Verifier vs. Betweenness Verifier (q = 0.25)" \
  --out results/anim_before_after.mp4
$PY -m agentnet animate --data $A --seeds LitRetriever --q 0.25 \
  --verifiers 1 --strategy betweenness --before-after --fps 0.85 \
  --title "AuraScan Pipeline: No Verifier vs. Betweenness Verifier (q = 0.25)" \
  --out results/anim_before_after.gif

echo "==================================================================="
echo "PART 3: Baseline 19-Agent Team, 200-Agent Random Networks & Herding"
echo "==================================================================="
$PY -m agentnet info --data $R
$PY -m agentnet structure --data $R --source SearchB --groups 5 --out results/teams.png
$PY -m agentnet simulate --data $R --seeds SearchB --a 7 --b 3 --out results/s1_team_noverif.png
$PY -m agentnet simulate --data $R --seeds SearchB --q 0.3 --verifiers 2 --strategy greedy --out results/s2_team_greedy.png
$PY sweep_topologies.py
$PY -m agentnet compare --gen ba --n 200 --q 0.25 --verifiers 10 --num-seeds 2 --trials 20 --out results/s5_compare_ba.png
$PY -m agentnet compare --gen ws --n 200 --q 0.25 --verifiers 10 --num-seeds 2 --trials 20 --out results/s5_compare_ws.png
$PY -m agentnet herd --n 20 --acc 0.6 --out results/s6_herding.png

# Slide-deck animations: guarding the hub, and the RegRetriever bypass
$PY -m agentnet animate --data $A --seeds LitRetriever --q 0.25 --verifiers 1 --strategy hub --before-after \
  --fps 0.85 --title "No Guard vs. Guarding the Biggest Hub" --out results/anim_hub_guard.mp4
$PY -m agentnet animate --data $A --seeds RegRetriever --q 0.25 --verifiers 1 --strategy betweenness \
  --fps 0.85 --title "Same guard, different source (RegRetriever)" --out results/anim_bypass.mp4
