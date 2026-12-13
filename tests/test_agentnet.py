import networkx as nx
import pytest

from agentnet import network
from agentnet.cascade import blocking_cluster, run_cascade
from agentnet.defense import place_verifiers

DATA = "data/research_team.csv"


def chain(n):
    G = nx.DiGraph()
    nx.add_path(G, range(n))
    return G


def test_chain_full_cascade():
    # each agent has one source, so any q <= 1 spreads the error down the whole chain
    res = run_cascade(chain(6), [0], q=1.0)
    assert res["corrupted"] == set(range(6))
    assert res["rounds"] == 5 and res["complete"]


def test_verifier_cuts_chain():
    res = run_cascade(chain(6), [0], q=0.5, verifiers=[3])
    assert res["corrupted"] == {0, 1, 2}


def test_threshold_blocks_when_one_of_two_sources_bad():
    G = nx.DiGraph([("a", "c"), ("b", "c")])
    assert "c" in run_cascade(G, ["a"], q=0.5)["corrupted"]      # 1/2 >= 0.5
    assert "c" not in run_cascade(G, ["a"], q=0.51)["corrupted"]  # 1/2 < 0.51


def test_monotone_in_q():
    G = network.generate("ws", n=120, seed=3)
    sizes = [len(run_cascade(G, ["A0", "A1"], q)["corrupted"]) for q in (0.1, 0.3, 0.5, 0.7)]
    assert sizes == sorted(sizes, reverse=True)


def test_cascade_theorem_blocking_cluster():
    # if the cascade stops, the remaining clean agents form a cluster of density > 1 - q
    for kind in ("er", "ba", "ws"):
        G = network.generate(kind, n=150, seed=1)
        for q in (0.2, 0.35, 0.5):
            res = run_cascade(G, ["A0"], q)
            clean, dens = blocking_cluster(G, res)
            if clean:
                assert dens > 1 - q


def test_bad_inputs():
    with pytest.raises(ValueError):
        run_cascade(chain(3), [0], q=0)
    with pytest.raises(KeyError):
        run_cascade(chain(3), ["missing"], q=0.5)


def test_sample_data_loads():
    G = network.load_edge_list(DATA)
    assert G.number_of_nodes() == 19
    assert G.nodes["Memory"]["role"] == "memory"
    assert network.shortest_contamination_path(G, "SearchB", "Publisher")[-1] == "Publisher"


def test_greedy_no_worse_than_none():
    G = network.load_edge_list(DATA)
    base = len(run_cascade(G, ["SearchB"], 0.3)["corrupted"])
    ver = place_verifiers(G, 2, "greedy", ["SearchB"], 0.3)
    assert len(ver) <= 2 and "SearchB" not in ver
    assert len(run_cascade(G, ["SearchB"], 0.3, ver)["corrupted"]) <= base
