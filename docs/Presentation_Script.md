# AgentNet Presentation Script (15–17 Minutes + Q&A)

**Title:** AgentNet: Why Protecting Your Most Connected Agent Fails — Hallucination Cascades in Multi-Agent AI Networks  
**Presenter:** Armin Rad  
**Course:** CECS 427: Dynamic Networks  
**Target Time:** ~16 minutes (within the 15–18 minute requirement), structured as **1 Central Hook Question** answered through **6 Linked Question-Chapters**.

---

## Visual & Demo Cue Map

| Chapter | Question | Target Time | Visual / Live Asset |
|---|---|---:|---|
| **Hook** | The Big Question | 0:00 – 1:15 | Title slide + bold hook question |
| **Ch. 1** | Why is an AI hallucination a *network* problem, not a prompt problem? | 1:15 – 3:15 | AuraScan 12-agent pipeline (`results/aurascan_noverif.png` or diagram) |
| **Ch. 2** | How does one agent decide whether to believe a false claim? | 3:15 – 5:15 | **Animation 2:** `results/anim_agent_decision.mp4` |
| **Ch. 3** | Once one retriever hallucinates, how far—and how fast—does it spread? | 5:15 – 7:45 | **Animation 1:** `results/anim_aurascan_cascade.mp4` |
| **Ch. 4** | You only get ONE fact-checker. Where do you put it—and why was my prediction wrong? | 7:45 – 11:30 | **Live CLI Demo** + **Animation 3:** `results/anim_before_after.mp4` + `results/aurascan_compare_k1.png` |
| **Ch. 5** | Is this just AuraScan, or a universal law of multi-agent networks? | 11:30 – 13:45 | `results/s4_sweep.png`, `results/s5_compare_ba.png`, `results/s6_herding.png` |
| **Ch. 6** | How do we engineer cascade-proof AI systems—and what's still missing? | 13:45 – 16:00 | 3 takeaways + limitations/improvements + Hook callback |

---

## OPENING HOOK (0:00 – 1:15)

**[SLIDE 1: Title + The Big Question]**

> "Quick show of hands—if you had to stop a virus, a rumor, or a bad piece of data from spreading through a network, and you could only guard **one** node, which node would you pick?
>
> Most people—including me, after everything we learned about hubs in this class—would immediately say: **pick the most connected node.** Guard the biggest hub.
>
> Today I'm going to show you a real multi-agent AI workflow where guarding the most connected hub in the entire network reduces error spread by **zero percent.** Literally not a single agent is saved.
>
> That's our big question for the next sixteen minutes:
>
> **When one AI agent hallucinates a false claim inside a real product pipeline, why does guarding the biggest hub completely fail—and where should you actually put your fact-checker instead?**
>
> To answer that, we're going to walk through six smaller questions, step by step—starting with why this is even a network problem in the first place, watching a single agent make up its mind, watching a real cascade rip through a 12-agent system, running my live experiment where my own prediction blew up in my face, and zooming out to 200-agent networks and sequential review chains."

---

## CHAPTER 1 (1:15 – 3:15)
### Question 1: *"Why is an AI hallucination a network problem, not just a prompt problem?"*

**[SLIDE 2: AuraScan high-level pipeline — 12 agents, 29 directed edges]**

> "When people think about AI hallucinations, they usually picture one chatbot giving one bad answer to one user. You tweak the prompt, problem solved.
>
> Real AI products don't work like that anymore. I know this firsthand because I've been building **AuraScan**—a barcode and ingredient-label scanner that reads food, drink, and personal-care labels and turns them into cited ingredient risk cards, organ-impact summaries, and personalized health checks.
>
> Behind one scan isn't one model—it's a **team of specialized modules reading each other's outputs.** And that turns a hallucination into a **Dynamic Networks** problem.
>
> Here is AuraScan's high-level conceptual workflow modeled as a directed graph in **AgentNet**, the Python application I built for this project. Every **node** is an agent—12 agents total. Every **directed edge `u → v`** means **agent `v` reads agent `u`'s output**—29 reading links total:
>
> - On the left, `LabelScanner` reads the barcode or label photo and hands it to `IngredientParser`.
> - `IngredientParser` fans out to three independent retrievers: `RegRetriever` for regulatory lists, `LitRetriever` for peer-reviewed studies, and `InstRetriever` for public-health monographs.
> - All four feed `EvidenceSynth`, which turns retrieved sources into structured ingredient cards and writes them into `ResearchCache`.
> - In the middle, `GradeEngine` combines cached cards, regulatory floors, and label context—forming a feedback core with `ResearchCache` and `OrganMapper`.
> - Finally, on the right, those outputs drive the user-facing surfaces: `Personalizer`, `ProductCard`, and `ContentHub` for rankings and articles.
>
> Notice what just happened structurally. Without trying to force it, this real workflow formed a classic **CECS 427 bow-tie** from Broder et al.:
> - **6 nodes in IN** (ingestion, retrieval, synthesis),
> - **3 nodes in the SCC core** (`ResearchCache`, `GradeEngine`, `OrganMapper`), and
> - **3 nodes in OUT** (`Personalizer`, `ProductCard`, `ContentHub`).
>
> And there is **exactly one local bridge**—neighborhood overlap zero—holding the whole graph together between retrieval and the core: the link from **`EvidenceSynth` to `ResearchCache`.**
>
> That brings us to Question 2: if one retriever makes something up, why would the next agent believe it?"

---

## CHAPTER 2 (3:15 – 5:15)
### Question 2: *"How does a single agent decide whether to believe a false claim?"*

**[SLIDE 3: Payoff matrix (`a` for both A, `b` for both B) → `q = b / (a + b)`]**

> "In CECS 427, we modeled adoption on a network using a **coordination game** on every edge. Here, behavior **A** means adopting the false claim, and behavior **B** means rejecting it.
>
> On each reading link, agreeing on A gives payoff **`a`**, agreeing on B gives payoff **`b`**, and disagreeing gives `0`. Do the math from lecture, and an agent switches from B to A if and only if the fraction **`p`** of its upstream sources using A reaches the threshold:
>
> **`q = b / (a + b)`**
>
> Think of `q` as **agent skepticism**:
> - High `q` means an agent demands strong consensus across its sources before adopting a claim.
> - Low `q` means the agent is trusting—if even a small fraction of its sources report a claim, it accepts it. For example, if `a = 3` and `b = 1`, then `q = 1/4 = 0.25`.
>
> Let's actually watch **one agent** from AuraScan—`EvidenceSynth`—make this decision in real time."

**[PLAY ANIMATION 2: `results/anim_agent_decision.mp4`]**

> *(Narrate live as the animation steps through 0/4 → 4/4)*:
>
> "I wrote a Matplotlib `FuncAnimation` renderer right inside AgentNet so we can see the threshold rule frame by frame.
> - Here is `EvidenceSynth` on the right, reading its four real upstream sources on the left: `LitRetriever`, `RegRetriever`, `InstRetriever`, and `IngredientParser`. Here we've set skepticism to **`q = 0.50`**.
> - At **0 of 4** sources infected, `p = 0.00`—stays green.
> - First source, `LitRetriever`, hallucinates and turns red. Now `p = 1/4 = 0.25`. Since `0.25 < 0.50`, `EvidenceSynth` holds firm and rejects it.
> - The instant a **second** source turns red, `p = 2/4 = 0.50`, crossing the dashed line at `q`—and `EvidenceSynth` flips **RED**. Once it flips, it adopts A and passes it downstream.
>
> Now flip that around: what if `EvidenceSynth` isn't skeptical at `0.50`, but trusting at **`q = 0.25`**? Then **just that first red node—`LitRetriever` alone—is already enough (`1/4 = 0.25 >= q`) to flip it.**
>
> Which leads directly to Question 3: once `LitRetriever` flips `EvidenceSynth`, what happens to the rest of AuraScan?"

---

## CHAPTER 3 (5:15 – 7:45)
### Question 3: *"Once one retriever hallucinates, how far—and how fast—does it travel through AuraScan?"*

**[SLIDE 4: Linear threshold algorithm (`run_cascade`) + BFS contamination distance]**

> "Under the **linear threshold model**, AgentNet starts from a seed set of hallucinating agents and runs in synchronous steps: every step, any clean non-verifier node whose infected-source fraction meets `q` flips red, and `run_cascade` records each wave in `history`.
>
> I added a step-by-step cascade animation command (`python3 -m agentnet animate`) that loops directly through `history`, turns newly switched agents bright red, and highlights the exact active propagation edges. Let's watch what happens when `LitRetriever` hallucinates at `q = 0.25` with no verifiers."

**[PLAY ANIMATION 1: `results/anim_aurascan_cascade.mp4`]**

> *(Narrate live step-by-step)*:
>
> - "**Step 0:** Only `LitRetriever` is dark red—1 out of 12 agents.
> - **Step 1:** `EvidenceSynth` reads 4 sources; 1 of 4 is red (`0.25 >= 0.25`), so it flips red.
> - **Step 2:** The error crosses the **sole local bridge** into `ResearchCache`. Now a false claim is sitting in shared cache.
> - **Step 3:** `GradeEngine` reads `ResearchCache` (1 of 4 sources)—and flips red. The core risk grade is now wrong.
> - **Step 4:** Huge fan-out! `OrganMapper`, `Personalizer`, and `ProductCard` ALL flip red at once—the live user scan screen is now showing a false risk grade and organ flag.
> - **Step 5:** `ContentHub` flips red—now rankings and published articles carry the false claim too.
>
> In **5 steps**—which matches the exact **BFS shortest contamination path** of 5 hops from `LitRetriever` to `ContentHub`—**8 out of 12 agents (66.7%)** are infected.
>
> Notice the 4 clean nodes left on the left (`LabelScanner`, `IngredientParser`, `RegRetriever`, `InstRetriever`). By CECS 427's **blocking-cluster theorem**, a cascade stops *only* at a holdout cluster of density strictly greater than `1 − q`. Here those 4 clean agents have holdout density **`1.00 > 0.75`**.
>
> And watch how sharp the tipping point is: if we nudge `q` from `0.25` to **`0.30`**—or keep everyone at `0.25` and raise **only** `EvidenceSynth`'s role threshold to `0.50`—the cascade collapses from **8/12 down to 1/12** in zero steps, because the remaining 11 agents form a blocking cluster of density `0.75 > 0.70`.
>
> Now we're ready for the core mystery from the opening hook—Question 4."

---

## CHAPTER 4 (7:45 – 11:30)
### Question 4: *"You only get ONE fact-checker. Where do you put it—and why was my own prediction completely wrong?"*

**[SLIDE 5: The Experiment Setup & My Prediction]**

> "Fact-checking costs real latency and money—running a verifier check on every agent isn't free. Suppose you have budget for **exactly one verifier agent**—a node that fact-checks its inputs and never switches to A.
>
> AgentNet implements seven placement strategies straight from our lectures:
> - `random` (baseline),
> - `degree` (out-degree hubs),
> - `betweenness` (shortest-path bottlenecks),
> - `pagerank` (scaled PageRank, `s = 0.85`),
> - `hub` and `authority` (HITS update rules), and
> - `greedy` (Kempe–Kleinberg–Tardos simulation, which knows the seed so it acts as a best-case upper bound).
>
> **Here was my prediction before I ran the experiment:**
> On our 19-agent cyclical baseline (`research_team.csv`) and on 200-agent Barabási–Albert networks, **HITS hub** and **out-degree** consistently beat betweenness and PageRank. So before running AuraScan, I wrote down my prediction: *out-degree / HITS hub will win again on AuraScan, and betweenness will lag behind.*
>
> Let's run it live in the terminal right now and see what actually happens."

**[LIVE TERMINAL DEMO — ~90 seconds]**
*(Run these 4 pre-tested commands cleanly in terminal, font size large!)*
```bash
# 1. Inspect rankings (hub vs authority vs PageRank)
python3 -m agentnet rank --data data/aurascan_workflow.csv

# 2. Test my prediction: 1 verifier by HITS hub (same as out-degree)
python3 -m agentnet simulate --data data/aurascan_workflow.csv --seeds LitRetriever --q 0.25 --verifiers 1 --strategy hub

# 3. Test PageRank and betweenness
python3 -m agentnet simulate --data data/aurascan_workflow.csv --seeds LitRetriever --q 0.25 --verifiers 1 --strategy pagerank
python3 -m agentnet simulate --data data/aurascan_workflow.csv --seeds LitRetriever --q 0.25 --verifiers 1 --strategy betweenness

# 4. Compare against greedy upper bound
python3 -m agentnet simulate --data data/aurascan_workflow.csv --seeds LitRetriever --q 0.25 --verifiers 1 --strategy greedy
```

> "Look at that terminal output. **My prediction was dead wrong.**
> - **Out-degree and HITS hub** both picked `IngredientParser` (out-degree 6, top hub score `0.155`). Result: **8 out of 12 infected. Zero reduction.** Why? Because on a directed bow-tie pipeline, `IngredientParser` sits **upstream** of `LitRetriever`! A guard standing behind the thief never catches anything.
> - **PageRank** picked `ContentHub` (`0.595`), and **HITS authority** picked `ProductCard` (`0.144`). Result: **7 out of 12 infected.** Why? Because PageRank and authority pool at the **OUT** end of the bow-tie—*after* the error has already corrupted the cache, the grader, and organ mapping!
> - **Betweenness centrality** crushed every other heuristic. It picked **`GradeEngine`** right inside the `SCC` bottleneck—slashing spread from **8/12 down to 3/12** and protecting **every single user-facing surface.**
> - And if the hallucination starts directly in **`ResearchCache`** (a stale cached card—a real failure mode in production), `hub` still gets **6/12**, while `betweenness` on `GradeEngine` drops it to **1/12**, matching the omniscient greedy upper bound!
> - Meanwhile, `greedy` on `LitRetriever` picked **`EvidenceSynth`**—the endpoint of our **one local bridge**—stopping it at **1/12** before it ever touches the cache.
>
> Watch what that looks like side by side in our third animation."

**[PLAY ANIMATION 3: `results/anim_before_after.mp4`]**

> *(Narrate live)*:
>
> "Same 12-agent AuraScan graph, same seed `LitRetriever`, same threshold `q = 0.25`.
> - Steps 0, 1, 2 look identical on both sides as the red wave moves into `ResearchCache`.
> - Then at **Step 3**, on the left it hits `GradeEngine` and explodes across `OrganMapper`, `Personalizer`, `ProductCard`, and `ContentHub`. On the right, the wave **slams straight into the blue `GradeEngine` verifier shield and freezes dead.** Every user-facing screen stays completely clean.
>
> **[SLIDE 6: `results/aurascan_compare_k1.png`]**
>
> And this isn't a cherry-picked seed: across 24 random-seed trials at `k = 1`, `betweenness` is still the #1 heuristic (`43.4%` mean adopters vs. `49.3%` for degree/hub and `57.6%` with no defense). Interestingly, once you double your budget to `k = 2`, `hub` overtakes `betweenness` (`32.6%` vs. `38.9%`)—precisely because `GradeEngine` is the *second*-ranked HITS hub (`0.152`), so with two verifiers you finally guard *both* the upstream fan-out and the core bottleneck!"

---

## CHAPTER 5 (11:30 – 13:45)
### Question 5: *"Does this only happen in AuraScan—or is it a universal rule of multi-agent networks?"*

**[SLIDE 7: 200-agent Topology Sweep (`results/s4_sweep.png`) + BA Comparison (`results/s5_compare_ba.png`)]**

> "To make sure our findings aren't an artifact of one 12-node graph, AgentNet also stress-tests 200-agent synthetic networks across all three classic random graph models: **Erdős–Rényi (random)**, **Barabási–Albert (hub-based)**, and **Watts–Strogatz (clustered small-world teams)**.
>
> Two big things jump out:
> 1. **All three topologies hit a sharp phase transition near `q ≈ 0.30`.** Look at the clustered Watts–Strogatz curve: it stays **94% infected** all the way up to `q = 0.25`, drops to 80% at `0.30`, and then falls off a cliff to **2%** at `q = 0.35`. Below the tipping point, tight local teams actually amplify errors; above it, clusters become firewalls.
> 2. **Topology dictates strategy.** On a symmetric hub-heavy BA network (`k = 10` verifiers), HITS hub (`25.5%`) and degree (`28.2%`) beat betweenness (`30.1%`). Put that next to AuraScan's bow-tie pipeline, and we've answered *why* my prediction failed: **cycles reward hubs; directed bow-tie pipelines reward bottlenecks.**
>
> **[SLIDE 8: Sequential Herding (`results/s6_herding.png`)]**
>
> Finally, there's a sneaky second way AI agents fail from CECS 427: **Information Cascades (Herding).**
> Suppose instead of one verifier, you line up **20 sequential AI reviewer agents**, each running a 60%-accurate private check—but each reviewer sees every earlier reviewer's public verdict.
>
> By Bayes' rule (the exact urn model from lecture), as soon as inferred accepts exceed rejects by **2**, every later reviewer rationally ignores its own private check and copies the crowd.
>
> Our Monte Carlo simulation (`10,000` trials) shows that sequential reviewers lock into a **wrong cascade 30% of the time**—leaving final accuracy stuck at **70%**. Simply making those exact same 20 reviewers check **independently** before taking a majority vote jumps accuracy to **81%**—with zero extra model cost."

---

## CHAPTER 6 (13:45 – 16:00)
### Question 6: *"So how do we build cascade-proof AI workflows—and what are the limits of our model?"*

**[SLIDE 9: Three Concrete Design Rules + Limitations & Future Work]**

> "Let's come full circle back to our opening hook: *Why did guarding the biggest hub fail, and where should your fact-checker go?*
>
> Everything we saw collapses into **three concrete engineering lessons** backed directly by CECS 427 theory:
> 1. **Match your verifier to your graph's bow-tie, not just degree.** On a directed pipeline like AuraScan (`IN → SCC → OUT`), out-degree hubs sit too early and PageRank/authority sit too late. Guard the **betweenness bottleneck** (`GradeEngine`) and **local bridges** (`EvidenceSynth → ResearchCache`).
> 2. **Push key aggregators past the tipping point.** Raising `q` above `1/d` on a single fan-in node like `EvidenceSynth` (`q = 0.50`, requiring at least 2 of 4 sources to agree) creates a blocking cluster that stops single-source hallucinations cold.
> 3. **Never let reviewers read each other's verdicts before checking.** Independent majority voting eliminates Bayesian herding and boosts review accuracy from 70% to 81% for free.
>
> **Honest Limitations & Next Steps:**
> - Right now states are **binary** (clean vs. adopted) with no recovery or confidence decay; real agents sometimes soften or hedge claims across hops.
> - Our `greedy` strategy knows the seed in advance, so it serves as an analytical upper bound rather than a deployed runtime heuristic.
> - Our 12-agent AuraScan graph is a conceptual architectural model rather than live production telemetry.
> - Next steps: **weighted trust edges** (giving regulatory sources higher weight than a single paper), **probabilistic recovery dynamics**, **seed-agnostic submodular placement**, and calibrating `q` directly against real multi-agent audit logs.
>
> All 22 unit tests—including textbook lecture checks for PageRank, HITS, clustering, Girvan–Newman, threshold cascades, and Bayes' urn—pass, and every figure and animation you saw today reproduces from one script (`bash run_experiments.sh`).
>
> Thank you—I'd love to take your questions!"

---

## Live Demo Command Cheat Sheet

Keep one terminal window open in `CECS427-Project/` with large font before starting:

```bash
# Quick sanity check before class
python3 -m pytest -q

# During Chapter 4 live demo:
python3 -m agentnet rank --data data/aurascan_workflow.csv
python3 -m agentnet simulate --data data/aurascan_workflow.csv --seeds LitRetriever --q 0.25 --verifiers 1 --strategy hub
python3 -m agentnet simulate --data data/aurascan_workflow.csv --seeds LitRetriever --q 0.25 --verifiers 1 --strategy pagerank
python3 -m agentnet simulate --data data/aurascan_workflow.csv --seeds LitRetriever --q 0.25 --verifiers 1 --strategy betweenness
python3 -m agentnet simulate --data data/aurascan_workflow.csv --seeds LitRetriever --q 0.25 --verifiers 1 --strategy greedy
```

---

## Q&A Prep Bank (Likely Professor & Class Questions)

1. **Q: How does your animated cascade actually work in code?**
   - *A:* `run_cascade` returns a `history` list where `history[t]` is the set of agents that switched from `B` to `A` at step `t`. In `agentnet/visualize.py`, `animate_cascade` precomputes cumulative infected sets from `history`, passes an `update(frame_idx)` callback to Matplotlib's `FuncAnimation` that turns newly switched nodes bright red and highlights active incoming edges, and exports via `FFMpegWriter` (`.mp4`) or `PillowWriter` (`.gif`).

2. **Q: Why did HITS hub and PageRank give such different answers on AuraScan?**
   - *A:* Because edges point in the direction of information flow (`source → reader`). HITS **hub** scores reward nodes that feed many high-authority readers (`IngredientParser` at the top of the pipeline), whereas **PageRank** flows forward along out-links and pools at downstream sinks with few or no out-links (`ContentHub` in `OUT`). Neither captures a middle bottleneck the way **betweenness centrality** does.

3. **Q: Why did `EvidenceSynth → ResearchCache` show up as the only local bridge?**
   - *A:* Two endpoints form a local bridge when their neighborhood overlap is `0`—meaning they share no common undirected neighbors. `EvidenceSynth` only connects to the upstream parsing/retrieval group (`IngredientParser` and the 3 retrievers), while `ResearchCache` only connects downstream to the core (`GradeEngine`, `OrganMapper`). Removing that single edge disconnects the synthesis layer from the cache core.

4. **Q: How do you know your PageRank, HITS, clustering, and herding math are implemented correctly?**
   - *A:* `tests/test_agentnet.py` has 22 automated unit tests that reproduce the exact worked examples from CECS 427 lectures: `q = 2/5` and the `v, w` cascade, `CC(A) = 3/10`, the 8-page PageRank updates (`1/2, 1/8` after 1 step; `5/16` after 2; `4/13, 2/13, 1/13` equilibrium), Girvan–Newman splitting two triangles on the bridge edge, the blocking-cluster inequality `density > 1 - q` across ER/BA/WS graphs, and the urn posterior `2/3` with cascade onset at reviewer 3.

5. **Q: Wait—if `greedy` picked `EvidenceSynth` and stopped the `LitRetriever` cascade at 1/12, why not always put the verifier on `EvidenceSynth` instead of `GradeEngine`?**
   - *A:* Great catch! Putting the verifier on `EvidenceSynth` stops *retrieval* hallucinations (`LitRetriever` → 1/12), because it guards the local bridge before caching. **However**, if a bad claim already lives inside `ResearchCache` (like a stale cached card from an older version), `EvidenceSynth` is *upstream* of the cache and misses it completely—whereas `GradeEngine` sits downstream of `ResearchCache` and catches *both* live retrieval errors (cutting to 3/12) and stale-cache errors (cutting to 1/12). That's why `betweenness` wins across random seeds at `k = 1`.

6. **Q: Why does a clustered Watts–Strogatz network stay 94% infected at `q = 0.25` and suddenly drop to 2% at `q = 0.35`?**
   - *A:* In our WS generator (`k = 4` undirected neighbors, half reciprocal), nodes have small in-degrees (mostly 2–4). At `q = 0.25`, a single infected neighbor (`1/4 = 0.25`) triggers switching, so local triangles rapidly propagate the cascade across the ring and shortcuts. Once `q` crosses `0.33`, a node with 3 sources needs at least 2 infected sources—so the dense local clusters immediately turn into blocking clusters with density `> 1 − q`.

7. **Q: In the herding simulation, why does the cascade start specifically when the difference hits 2?**
   - *A:* With equal priors (`p = 0.5`) and symmetric signal accuracy (`acc > 0.5`), Bayes' rule reduces to comparing counts of inferred high vs. low signals. When the lead is `+1`, a disagreeing private signal ties it at `0`, so the reviewer still follows its own signal (revealing it). When the lead hits `+2`, even a disagreeing private signal leaves a net `+1` in favor of Accept—so the reviewer ignores its private check, stops revealing new information, and every subsequent reviewer faces the exact same locked state.

8. **Q: What happens if you scale `q` heterogeneously instead of uniformly?**
   - *A:* `run_cascade` accepts a dict `{agent: q_v}` via `--role-q`. On AuraScan, keeping 11 agents at `q = 0.25` and raising only `synthesizer` (`EvidenceSynth`) to `q = 0.50` stops the `LitRetriever` cascade at `1/12`—showing you don't need to slow down every agent with strict consensus, just the fan-in aggregation points.
