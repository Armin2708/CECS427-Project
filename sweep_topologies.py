"""Scenario 4: mean cascade size vs. threshold q for three network topologies (200 agents)."""
import random

from agentnet import network
from agentnet.cascade import run_cascade
from agentnet.visualize import plot_threshold_sweep

QS = [round(0.05 * i, 2) for i in range(1, 13)]
NAMES = {"er": "Random (ER)", "ba": "Hub-based (BA)", "ws": "Clustered teams (WS)"}
TRIALS = 20

rows = {}
for kind, name in NAMES.items():
    G = network.generate(kind, n=200, seed=0, p=0.025)
    nodes = list(G)
    pts = []
    for q in QS:
        r = random.Random(1)
        f = sum(run_cascade(G, [r.choice(nodes)], q)["fraction"] for _ in range(TRIALS)) / TRIALS
        pts.append((q, f))
    rows[name] = pts
    print(f"{name:22s}", " ".join(f"{q:.2f}:{f:.0%}" for q, f in pts))

plot_threshold_sweep(rows, "results/s4_sweep.png", "Mean cascade size, 200 agents, 1 random initial adopter")
print("Saved figure: results/s4_sweep.png")
