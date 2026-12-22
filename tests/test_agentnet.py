"""Unit tests. Several reproduce worked examples from the CECS 427 lecture slides."""
from fractions import Fraction

import networkx as nx
import pytest

from agentnet import herding, network
from agentnet.cascade import blocking_cluster, q_from_payoffs, run_cascade
from agentnet.defense import STRATEGIES, place_verifiers
from agentnet.linkanalysis import hits, pagerank
from agentnet.visualize import animate_agent_decision, animate_before_after, animate_cascade

DATA = "data/research_team.csv"
AURASCAN = "data/aurascan_workflow.csv"


def two_way(edges):
    G = nx.DiGraph()
    for u, v in edges:
        G.add_edge(u, v)
        G.add_edge(v, u)
    return G


def chain(n):
    G = nx.DiGraph()
    nx.add_path(G, range(n))
    return G


# ---------------- Games / Cascading Behavior lectures
def test_threshold_formula_lecture_example():
    # lecture: a = 3, b = 2  ->  q = b/(a+b) = 2/5
    assert q_from_payoffs(3, 2) == pytest.approx(0.4)


def test_lecture_cascade_example_v_w():
    # graph matching the lecture's example: initial adopters v, w; q = 2/5.
    # step 1: r and t switch (p = 2/3); step 2: s and u switch -> complete cascade
    G = two_way([("v", "r"), ("w", "r"), ("r", "s"), ("v", "t"), ("w", "t"),
                 ("t", "u"), ("v", "s"), ("w", "u"), ("s", "u")])
    res = run_cascade(G, ["v", "w"], q_from_payoffs(3, 2))
    assert res["history"][1] == {"r", "t"}
    assert res["history"][2] == {"s", "u"}
    assert res["complete"] and res["steps"] == 2


def test_exact_threshold_boundary():
    G = nx.DiGraph([("a", "c"), ("b", "c")])
    assert "c" in run_cascade(G, ["a"], 0.5)["adopters"]        # 1/2 >= 0.5
    assert "c" not in run_cascade(G, ["a"], 0.51)["adopters"]   # 1/2 < 0.51


def test_verifier_cuts_chain():
    assert run_cascade(chain(6), [0], 0.5, verifiers=[3])["adopters"] == {0, 1, 2}


def test_heterogeneous_thresholds():
    G = nx.DiGraph([("a", "c"), ("b", "c"), ("a", "d"), ("b", "d")])
    res = run_cascade(G, ["a"], {"a": 0.5, "b": 0.5, "c": 0.5, "d": 0.9})
    assert "c" in res["adopters"] and "d" not in res["adopters"]


def test_clusters_are_the_only_obstacles():
    # Claim part II: if the cascade is not complete, the holdouts form a cluster of density > 1 - q
    for kind in ("er", "ba", "ws"):
        G = network.generate(kind, n=150, seed=1)
        for q in (0.2, 0.35, 0.5):
            res = run_cascade(G, ["A0"], q)
            clean, dens = blocking_cluster(G, res)
            if clean:
                assert dens > 1 - q


def test_monotone_in_q():
    G = network.generate("ws", n=120, seed=3)
    sizes = [len(run_cascade(G, ["A0", "A1"], q)["adopters"]) for q in (0.1, 0.3, 0.5, 0.7)]
    assert sizes == sorted(sizes, reverse=True)


# ---------------- Link Analysis lecture
LECTURE_8_PAGES = [("A", "B"), ("A", "C"), ("B", "D"), ("B", "E"), ("C", "F"), ("C", "G"),
                   ("D", "H"), ("D", "A"), ("E", "H"), ("E", "A"), ("F", "A"), ("G", "A"), ("H", "A")]


def test_pagerank_lecture_first_two_updates():
    G = nx.DiGraph(LECTURE_8_PAGES)
    one = pagerank(G, s=1.0, k=1)
    two = pagerank(G, s=1.0, k=2)
    assert one["A"] == pytest.approx(1 / 2) and one["H"] == pytest.approx(1 / 8) and one["B"] == pytest.approx(1 / 16)
    assert two["A"] == pytest.approx(5 / 16) and two["B"] == pytest.approx(1 / 4) and two["D"] == pytest.approx(1 / 32)


def test_pagerank_lecture_equilibrium():
    pr = pagerank(nx.DiGraph(LECTURE_8_PAGES), s=1.0, k=500)
    assert pr["A"] == pytest.approx(4 / 13, abs=1e-6)
    assert pr["B"] == pytest.approx(2 / 13, abs=1e-6)
    assert pr["H"] == pytest.approx(1 / 13, abs=1e-6)


def test_scaled_pagerank_conserved_and_hits_normalized():
    G = network.load_edge_list(DATA)
    assert sum(pagerank(G).values()) == pytest.approx(1.0)
    hub, auth = hits(G)
    assert sum(hub.values()) == pytest.approx(1.0) and sum(auth.values()) == pytest.approx(1.0)


def test_bow_tie():
    G = nx.DiGraph([("in", "a"), ("a", "b"), ("b", "a"), ("b", "out"), ("x", "y")])
    bt = network.bow_tie(G)
    assert bt["scc"] == {"a", "b"} and bt["in"] == {"in"} and bt["out"] == {"out"}
    assert bt["other"] == {"x", "y"}


# ---------------- Graphs / Strong & Weak Ties lectures
def test_bfs_layers():
    G = nx.DiGraph([("s", "a"), ("s", "b"), ("a", "c"), ("b", "c"), ("c", "d")])
    assert [sorted(layer) for layer in network.bfs_layers(G, "s")] == [["s"], ["a", "b"], ["c"], ["d"]]


def test_clustering_coefficient_lecture_example():
    # lecture: A has 5 friends with 3 edges among them -> CC(A) = 3/10
    G = two_way([("A", f) for f in "BCDEF"] + [("B", "C"), ("C", "D"), ("E", "F")])
    assert network.local_clustering(G, "A") == pytest.approx(0.3)


def test_neighborhood_overlap_and_local_bridge():
    G = two_way([("A", "B"), ("A", "C"), ("B", "C"), ("A", "D"), ("B", "E"), ("D", "X"), ("X", "Y")])
    assert network.neighborhood_overlap(G, "A", "B") == pytest.approx(Fraction(1, 3))  # C shared of {C,D,E}
    assert ("D", "X") in network.local_bridges(G)
    assert ("A", "B") not in network.local_bridges(G)


def test_girvan_newman_splits_two_triangles():
    G = two_way([("a", "b"), ("b", "c"), ("a", "c"), ("x", "y"), ("y", "z"), ("x", "z"), ("c", "x")])
    groups, removed = network.girvan_newman(G, 2)
    assert removed == [("c", "x")]
    assert groups == [["a", "b", "c"], ["x", "y", "z"]]


# ---------------- Information Cascades lecture
def test_herding_two_matching_verdicts_start_cascade():
    # lecture urn experiment: blue, blue, then red -> 3rd still says blue; cascade starts
    verdicts, start = herding.run_sequence([True, True, False, False, False])
    assert verdicts == [True] * 5 and start == 2


def test_herding_tie_follows_own_signal():
    verdicts, start = herding.run_sequence([True, False, False])
    assert verdicts == [True, False, False] and start is None


def test_bayes_urn():
    # Pr[majority-blue | blue] = 2/3 and Pr[majority-blue | blue, blue, red] = 2/3
    assert herding.posterior_good(1, 0) == pytest.approx(2 / 3)
    assert herding.posterior_good(2, 1) == pytest.approx(2 / 3)


# ---------------- application
def test_sample_data_and_strategies():
    G = network.load_edge_list(DATA)
    assert G.number_of_nodes() == 19 and G.nodes["Memory"]["role"] == "memory"
    base = len(run_cascade(G, ["SearchB"], 0.3)["adopters"])
    for strat in STRATEGIES:
        ver = place_verifiers(G, 2, strat, ["SearchB"], 0.3)
        assert "SearchB" not in ver and len(ver) <= 2
    ver = place_verifiers(G, 2, "greedy", ["SearchB"], 0.3)
    assert len(run_cascade(G, ["SearchB"], 0.3, ver)["adopters"]) <= base


def test_bad_inputs():
    with pytest.raises(ValueError):
        run_cascade(chain(3), [0], q=0)
    with pytest.raises(KeyError):
        run_cascade(chain(3), ["missing"], q=0.5)
    with pytest.raises(ValueError):
        q_from_payoffs(0, 1)


# ---------------- AuraScan workflow & animated cascades
def test_aurascan_workflow_structure_and_experiment():
    G = network.load_edge_list(AURASCAN)
    assert G.number_of_nodes() == 12
    assert G.number_of_edges() == 29
    bt = network.bow_tie(G)
    assert len(bt["in"]) == 6 and len(bt["scc"]) == 3 and len(bt["out"]) == 3
    assert ("EvidenceSynth", "ResearchCache") in network.local_bridges(G)

    # Prediction vs actual: betweenness beats hub/degree on LitRetriever seed at q=0.25
    res_none = run_cascade(G, ["LitRetriever"], 0.25)
    assert len(res_none["adopters"]) == 8 and res_none["steps"] == 5

    v_hub = place_verifiers(G, 1, "hub", ["LitRetriever"], 0.25)
    v_btw = place_verifiers(G, 1, "betweenness", ["LitRetriever"], 0.25)
    v_grd = place_verifiers(G, 1, "greedy", ["LitRetriever"], 0.25)
    assert v_hub == ["IngredientParser"]
    assert v_btw == ["GradeEngine"]
    assert v_grd == ["EvidenceSynth"]

    res_hub = run_cascade(G, ["LitRetriever"], 0.25, v_hub)
    res_btw = run_cascade(G, ["LitRetriever"], 0.25, v_btw)
    res_grd = run_cascade(G, ["LitRetriever"], 0.25, v_grd)
    assert len(res_hub["adopters"]) == 8
    assert len(res_btw["adopters"]) == 3
    assert len(res_grd["adopters"]) == 1


def test_animated_cascade_outputs(tmp_path):
    G = network.load_edge_list(AURASCAN)
    res_before = run_cascade(G, ["LitRetriever"], 0.25)
    res_after = run_cascade(G, ["LitRetriever"], 0.25, ["GradeEngine"])

    p1 = tmp_path / "cascade.gif"
    p2 = tmp_path / "decide.gif"
    p3 = tmp_path / "before_after.gif"

    animate_cascade(G, res_before, ["LitRetriever"], [], str(p1), fps=2, hold_end=1)
    animate_agent_decision(
        "EvidenceSynth",
        ["LitRetriever", "RegRetriever", "InstRetriever", "IngredientParser"],
        0.5,
        str(p2),
        fps=2,
        hold_end=1,
    )
    animate_before_after(
        G, res_before, res_after, ["LitRetriever"], ["GradeEngine"], str(p3),
        strategy="betweenness", fps=2, hold_end=1,
    )

    for p in (p1, p2, p3):
        assert p.exists() and p.stat().st_size > 1000

