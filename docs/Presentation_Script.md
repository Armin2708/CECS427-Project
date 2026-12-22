# AgentNet — Video Presentation Script (Veritasium Style)

**Title:** Why Guarding Your Most Connected AI Agent Fails Completely  
**Presenter:** Armin Rad  
**Course:** CECS 427: Dynamic Networks  
**Target Runtime:** 15–17 minutes  
**Style Notes:** Plain, conversational English first. Every technical term is earned through a simple visual or analogy first, followed by an explicit **`[CLASS CONNECTION]`** beat naming the exact CECS 427 concept.

---

## Story Architecture (1 Big Hook → 6 Linked Questions)

| Section | Time | Question Being Answered | Main Visual / Asset |
|---|---:|---|---|
| **Hook** | 0:00 – 1:15 | **The Big Question:** If one AI agent makes something up, why does guarding the most connected node save *nobody*—and where should your one fact-checker actually go? | Talking head + bold graphic |
| **Ch. 1** | 1:15 – 3:15 | Why is an AI hallucination a *network* problem instead of a single-prompt problem? | AuraScan 12-agent map (`results/aurascan_noverif.png`) |
| **Ch. 2** | 3:15 – 5:15 | How does one single agent actually decide whether to believe a lie? | **Animation 2:** `results/anim_agent_decision.mp4` |
| **Ch. 3** | 5:15 – 7:45 | Once one agent lies, how far—and how fast—does it spread through the whole product? | **Animation 1:** `results/anim_aurascan_cascade.mp4` |
| **Ch. 4** | 7:45 – 11:30 | You only get ONE fact-checker. Where do you put it—and why was my own prediction dead wrong? | **Live Terminal Demo** + **Animation 3:** `results/anim_before_after.mp4` + `results/aurascan_compare_k1.png` |
| **Ch. 5** | 11:30 – 13:45 | Is this just a quirk of my app—or a universal rule of networks? | `results/s4_sweep.png`, `results/s5_compare_ba.png`, `results/s6_herding.png` |
| **Ch. 6** | 13:45 – 16:00 | So how do you build AI systems that don't collapse—and where does this model fall short? | 3 simple rules + limitations + Hook callback |

---

## OPENING HOOK (0:00 – 1:15)

**[VISUAL: Talking head, clean energy. Quick graphic: a network where the biggest hub lights up with a shield.]**

> "Imagine you're trying to stop a rumor—or a virus, or a bad piece of data—from spreading through a network. And you only have enough budget to put a security guard on **one single node.**
>
> Which one do you pick?
>
> Almost everyone instantly says: **guard the biggest hub.** Protect the node with the most connections. It feels completely obvious.
>
> Except today, I'm going to show you a real multi-agent AI pipeline where guarding the single most connected node in the entire network saves... **zero agents.** Literally not one. The error still hits every single user-facing screen.
>
> And that's the big question this whole video is trying to answer:
>
> **When one AI agent hallucinates a false fact inside a real software product, why does protecting the biggest hub completely fail—and where should you actually put your fact-checker instead?**
>
> To figure this out, we're going to ask six smaller questions, one by one—and each answer is going to unlock the next piece of the puzzle."

---

## CHAPTER 1 (1:15 – 3:15)
### Question 1: *"Why is an AI hallucination a network problem, not just a chatbot problem?"*

**[VISUAL: Cut from a simple "1 user ↔ 1 chatbot" icon to a connected web of 12 boxes.]**

> "When most people hear 'AI hallucination,' they picture one chatbot confidently inventing a fake fact in a chat window. Annoying—but contained to one message.
>
> Modern AI products don't look like that anymore. I know because I've been building one called **AuraScan**—an app where you scan a product barcode or ingredient label, and behind the scenes, a chain of automated modules turns that raw label into cited ingredient safety cards, organ-impact breakdowns, and personalized diet checks.
>
> Notice what just happened: it's no longer one brain. It's a **relay race of agents**, where each agent reads the output of earlier agents and hands its answer to the next one. If an early runner drops the baton—invents a false claim—the rest of the team can pass that false claim all the way to the user.
>
> That's why I built **AgentNet**: a Python tool that turns any multi-agent workflow into a **network** we can measure, simulate, and animate."

**[VISUAL: Show the 12-agent AuraScan graph layout left-to-right.]**

> "Here is AuraScan's high-level workflow mapped out as **12 nodes and 29 directed arrows** (`data/aurascan_workflow.csv`):"
>
> **`[CLASS CONNECTION — Graphs]`**  
> *"In CECS 427 terms, this is a **directed graph**: each node is an agent, and an arrow `u → v` means agent `v` reads agent `u`'s output. So the arrows point in the direction information—and mistakes—flow."*
>
> "Let's trace it left to right in plain English:
> 1. **`LabelScanner`** scans the product and sends the raw label to **`IngredientParser`**, which splits out the ingredient list.
> 2. **`IngredientParser`** sends those ingredients to three separate research helpers: **`RegRetriever`** (official regulator lists), **`LitRetriever`** (scientific papers), and **`InstRetriever`** (medical institutions).
> 3. All four feed **`EvidenceSynth`**, which summarizes the evidence into one structured card and saves it into **`ResearchCache`**.
> 4. In the middle sits **`GradeEngine`**, which turns cached evidence, regulator rules, and label context into a risk grade—and shares updates back and forth with **`ResearchCache`** and **`OrganMapper`**.
> 5. On the far right are the things users actually see: **`Personalizer`**, **`ProductCard`**, and **`ContentHub`** (rankings and articles).
>
> Now pause and look at the *shape* of this map."

**[VISUAL: Highlight the 3 zones: left 6 nodes = IN, middle 3 nodes = Core loop, right 3 nodes = OUT, and circle the single dashed bridge between `EvidenceSynth` and `ResearchCache`.]**

> **`[CLASS CONNECTION — Bow-Tie & Strong/Weak Ties]`**  
> *"Without trying to force it, this real pipeline naturally forms the **bow-tie structure** we learned in our Link Analysis lecture (Broder et al.): **6 nodes in IN** feeding **3 tightly looping nodes in the Strongly Connected Component (SCC) core**, feeding **3 nodes in OUT**. And notice the single arrow from `EvidenceSynth` to `ResearchCache`: its endpoints share zero neighbors in common, which makes **neighborhood overlap = 0**—our graph's **only local bridge** from the Strong and Weak Ties lecture."*
>
> "Keep your eyes on that bridge. Because now we need to answer Question 2: if one of those retrievers makes up a false claim, why would the next agent even believe it?"

---

## CHAPTER 2 (3:15 – 5:15)
### Question 2: *"How does a single agent decide whether to believe a false claim?"*

**[VISUAL: Simple metaphor graphic — 4 friends texting you a rumor, you decide whether to repeat it.]**

> "Think about how rumors work in a group chat. If one friend tells you something wild and three other friends say nothing, you might ignore it. If two or three friends all say the same thing, you start thinking, *okay, maybe this is real.*
>
> Agents reading multiple upstream inputs behave the exact same way."

> **`[CLASS CONNECTION — Networked Coordination Games & Linear Threshold]`**  
> *"In CECS 427, we formalize this with a **coordination game** on every link. Accepting the false claim is behavior **A** (payoff **`a`** if both agents agree on A); rejecting it is behavior **B** (payoff **`b`** if both agree on B). Doing the payoff math gives the **threshold formula**:*
>
> **`q = b / (a + b)`**
>
> *An agent switches from B to A the moment at least a fraction **`q`** of its upstream sources have switched to A."*
>
> "In plain English, **`q` is just skepticism**:
> - Low `q` (like `0.25`) means the agent is gullible—if just 1 out of 4 sources says something, it believes it.
> - High `q` (like `0.50`) means it wants at least half its sources to agree.
>
> Let's actually watch **one real agent from AuraScan**—`EvidenceSynth`—make this decision live."

**[PLAY ANIMATION 2: `results/anim_agent_decision.mp4` — pause briefly if needed, narrate over frames]**

> "I built a Matplotlib `FuncAnimation` mode right into AgentNet (`python3 -m agentnet decide`) so you can literally see the math happen.
> - On the left are the **four real sources** feeding `EvidenceSynth`: `LitRetriever`, `RegRetriever`, `InstRetriever`, and `IngredientParser`.
> - On the right is the fraction of bad sources `p`, climbing toward the dashed line at **`q = 0.50`**.
> - **Zero red sources:** `p = 0.00`. `EvidenceSynth` stays green.
> - **One red source** (`LitRetriever` hallucinates): `p = 1/4 = 0.25`. Still below `0.50`—`EvidenceSynth` holds firm and rejects the lie.
> - **Second red source:** `p = 2/4 = 0.50`. The bar hits the dashed line—and boom, `EvidenceSynth` flips **RED**.
>
> Now here's the scary part: what if `EvidenceSynth` isn't skeptical at `0.50`, but trusting at **`q = 0.25`** (`a = 3, b = 1`)? Then **that very first red dot—`LitRetriever` alone—is already enough to flip it.**
>
> Which leads straight to Question 3: once that first domino tips, how far does the wave go?"

---

## CHAPTER 3 (5:15 – 7:45)
### Question 3: *"Once one retriever hallucinates, how far—and how fast—does it spread?"*

**[VISUAL: Quick beat showing `run_cascade` stepping synchronously through `history`.]**

> "To see the full chain reaction, AgentNet runs the **linear threshold model** in discrete time steps: every step, every clean agent checks its sources, flips red if `p >= q`, and saves that wave into a list called `history`. Then my new `FuncAnimation` feature loops through `history` and turns those exact nodes red step by step.
>
> Let's watch what happens when `LitRetriever` hallucinates at `q = 0.25` with zero fact-checkers."

**[PLAY ANIMATION 1 (THE HERO ANIMATION): `results/anim_aurascan_cascade.mp4`]**

> *(Narrate cleanly as each wave lights up red)*:
>
> - "**Step 0:** Only `LitRetriever` is dark red. One bad paper read.
> - **Step 1:** `EvidenceSynth` reads 4 sources; 1 of 4 is red (`0.25 >= 0.25`), so it flips red.
> - **Step 2:** The lie crosses our **one local bridge** into `ResearchCache`. Now a bad card is stored for reuse.
> - **Step 3:** `GradeEngine` reads `ResearchCache`—and flips red. The ingredient's risk grade is now wrong.
> - **Step 4:** The explosion. `OrganMapper`, `Personalizer`, and `ProductCard` ALL flip red in the same step—the user's live screen is now corrupted.
> - **Step 5:** `ContentHub` flips red—now rankings and public summaries repeat the false claim.
>
> Five steps. **8 out of 12 agents—two-thirds of the entire pipeline—infected by one single bad read.**"

> **`[CLASS CONNECTION — BFS Layers & Blocking Clusters]`**  
> *"Two CECS 427 results show up right on screen. First, those 5 waves match the exact **Breadth-First Search (BFS) shortest contamination path** of 5 hops from `LitRetriever` to `ContentHub`. Second, look at the 4 clean white nodes left behind on the left: our **Clusters Are the Only Obstacles** theorem says a cascade can only stop at a holdout cluster whose internal source density is strictly greater than `1 − q`. Here, those 4 clean agents only read each other, giving density **`1.00 > 0.75`**."*
>
> "And check out how razor-thin the tipping point is: if we nudge skepticism `q` up by just `0.05`—from `0.25` to **`0.30`**—or even keep every other agent at `0.25` and raise **only** `EvidenceSynth` to `0.50`, the entire cascade dies on step zero: **1 out of 12 infected.** Just requiring 2 of 4 sources to agree creates a blocking cluster of density `0.75 > 0.70`.
>
> Okay. But what if you *can't* make every agent skeptical without slowing everything down—what if you only have budget to put **one dedicated fact-checking verifier** into the network?
>
> That brings us to the plot twist—Question 4."

---

## CHAPTER 4 (7:45 – 11:30)
### Question 4: *"You only get ONE fact-checker. Where do you put it—and why was my prediction dead wrong?"*

**[VISUAL: Talking head / split-screen setup of the prediction.]**

> "A **verifier** in AgentNet is a fact-checking agent that never switches to red—it acts like a firewall.
>
> We learned several ways in CECS 427 to rank the 'most important' node in a network:
> - **Out-degree** (who gets read by the most agents),
> - **HITS hub** (who feeds the most important readers),
> - **HITS authority** (who aggregates the most important sources),
> - **Scaled PageRank** (where importance pools as you follow arrows),
> - **Betweenness centrality** (who sits on the most shortest paths between everyone else), and
> - **Greedy** (a simulation upper bound from Kempe, Kleinberg, and Tardos that cheats by knowing the seed).
>
> **Here's the prediction I wrote down *before* running the experiment:**
> Earlier, I tested a 19-agent cyclical research team (`research_team.csv`) and 200-agent hub networks—and **HITS hub and out-degree won.** So I predicted that on AuraScan, putting my one verifier on the highest **out-degree / HITS hub** node would win again, and **betweenness** would fall behind.
>
> Let's run it live in the terminal right now—and watch my prediction completely blow up."

**[VISUAL: Screen-recording / Live Terminal — large crisp font]**
```bash
python3 -m agentnet rank --data data/aurascan_workflow.csv
python3 -m agentnet simulate --data data/aurascan_workflow.csv --seeds LitRetriever --q 0.25 --verifiers 1 --strategy hub
python3 -m agentnet simulate --data data/aurascan_workflow.csv --seeds LitRetriever --q 0.25 --verifiers 1 --strategy pagerank
python3 -m agentnet simulate --data data/aurascan_workflow.csv --seeds LitRetriever --q 0.25 --verifiers 1 --strategy betweenness
python3 -m agentnet simulate --data data/aurascan_workflow.csv --seeds LitRetriever --q 0.25 --verifiers 1 --strategy greedy
```

> "Look at those numbers. **I was completely wrong.**
>
> 1. **Out-degree and HITS hub** both picked **`IngredientParser`**—it has out-degree 6 and the #1 hub score (`0.155`). And how many agents got infected? **8 out of 12.** It didn't stop a single node! Why? Think of a highway: putting a tollbooth *behind* the on-ramp where traffic enters catches zero cars. `IngredientParser` sits **upstream** of `LitRetriever`!
> 2. **PageRank** picked **`ContentHub`** (`0.595`), and **HITS authority** picked **`ProductCard`** (`0.144`). Result: **7 out of 12** still infected. Why? Because PageRank and authority pool at the very end of the bow-tie (`OUT`)—that's putting a guard at the exit door *after* the building is already on fire.
> 3. **Betweenness centrality** crushed every other heuristic. It picked **`GradeEngine`** right inside the middle `SCC` chokepoint—slashing the spread from **8/12 down to 3/12**, and saving **every single user-facing screen.**
> 4. Even crazier: what if the error starts inside **`ResearchCache`** itself—a stale cached card from an older version? Hub still loses **6 out of 12**; betweenness on `GradeEngine` drops it straight to **1 out of 12**, tying the cheating greedy algorithm!
> 5. And what did **greedy** pick for `LitRetriever`? **`EvidenceSynth`**—the exact node guarding our **sole local bridge**—stopping the error at **1/12** before it ever enters the cache.
>
> Watch this happen side by side."

**[PLAY ANIMATION 3: `results/anim_before_after.mp4`]**

> *(Narrate live)*:
>
> "Left side: no verifier. Right side: one betweenness verifier on `GradeEngine`.
> - Steps 0, 1, 2—both sides look identical as the red wave hits `ResearchCache`.
> - Step 3—the left side explodes across `OrganMapper`, `Personalizer`, `ProductCard`, and `ContentHub`. The right side **slams right into the blue `GradeEngine` shield and freezes dead.** Every screen the user ever sees stays spotless."

**[VISUAL: Show `results/aurascan_compare_k1.png` briefly]**

> "And this wasn't a lucky seed: across 24 random-seed trials with 1 verifier, **betweenness** is #1 (`43.4%` mean adopters vs. `49.3%` for hub/degree). Only when you pay for a **second** verifier (`k = 2`) does HITS hub pull ahead (`32.6%` vs. `38.9%`)—and *why*? Because `GradeEngine` is the #2 HITS hub! With two guards, you finally protect both the upstream fan-out *and* the core bottleneck.
>
> Which raises Question 5: is this just a weird quirk of my 12-agent app, or does this connect to bigger network laws?"

---

## CHAPTER 5 (11:30 – 13:45)
### Question 5: *"Is this just AuraScan—or a universal rule of multi-agent networks?"*

**[VISUAL: Show `results/s4_sweep.png` (200-agent ER, BA, WS sweep) alongside `results/s5_compare_ba.png`.]**

> "To check whether these patterns hold at scale, I ran AgentNet on **200-agent random networks** across the three classic models from class:"

> **`[CLASS CONNECTION — Random Networks: ER, BA, WS]`**  
> *"**Erdős–Rényi** (pure random links), **Barabási–Albert** (hub-heavy networks), and **Watts–Strogatz** (tightly clustered local teams with a few shortcuts)."*
>
> "Look at that cliff in `s4_sweep.png`: all three networks tip around **`q ≈ 0.30`**. On clustered Watts–Strogatz teams, infection stays flat at **94%** up to `q = 0.25`, then plummets straight to **2%** at `q = 0.35`. Tight clusters act like amplifiers below the threshold, and like firebreaks above it.
>
> And on hub-heavy Barabási–Albert networks (`k = 10` verifiers), **HITS hub (25.5%) beats betweenness (30.1%).** That completes the puzzle of why my prediction failed earlier: **symmetrical, looping hub networks reward hub defense; directed bow-tie pipelines reward bottleneck defense.**
>
> Now there's one more trap from CECS 427 that almost everyone falls into when trying to fix AI errors."

**[VISUAL: Show `results/s6_herding.png` + quick metaphor of 20 people picking a restaurant in a line.]**

> "People often say: *'Easy—just add 20 AI reviewer agents in a row and let each one check the claim!'*
>
> Sounds smart, right? Except what if each reviewer sees the earlier reviewers' verdicts before giving its own?"

> **`[CLASS CONNECTION — Information Cascades / Herding & Bayes' Rule]`**  
> *"This is the exact **Information Cascades** urn model from lecture. Each of 20 reviewers runs a private check that's 60% accurate. Using **Bayes' rule**, the moment inferred 'accepts' beat 'rejects' by **2**, it becomes mathematically rational for every later reviewer to ignore its own check and copy the line."*
>
> "Across 10,000 simulated trials in AgentNet, sequential reviewers lock into a **wrong cascade 30% of the time**—capping final accuracy at **70%**. If you hide earlier verdicts and let those exact same 20 reviewers vote **independently**, accuracy jumps to **81%**—for free."

---

## CHAPTER 6 (13:45 – 16:00)
### Question 6: *"So how do we actually engineer AI systems that don't hallucinate in cascades—and what's still missing?"*

**[VISUAL: Clean 3-rule takeaway slide, then a quick Limitations & Next Steps slide.]**

> "Let's come all the way back to the question we started with: *why did guarding the most connected node fail completely, and where should your fact-checker actually go?*
>
> Everything we saw boils down to **three practical rules** for anyone building multi-agent AI systems:
>
> 1. **Match your fact-checker to your graph's bow-tie, not just degree.** On a directed pipeline (`IN → SCC → OUT`), out-degree hubs sit too early and PageRank sits too late. Put your guard on the **betweenness bottleneck** (`GradeEngine`) and the **local bridge** (`EvidenceSynth → ResearchCache`).
> 2. **Push key aggregators past the tipping point.** Raising `q` above `1/d` on just one fan-in node (`EvidenceSynth` at `q = 0.50`) turns the rest of the graph into a blocking cluster and stops single-source errors cold.
> 3. **Keep reviewers blind to each other.** Independent majority voting prevents Bayesian herding and lifts accuracy from 70% to 81% with zero extra compute.
>
> **Where this prototype falls short—and what I'd build next:**
> - States are currently **binary** (clean vs. infected) with no confidence decay or self-correction across hops.
> - `greedy` knows where the hallucination starts, so it's a theoretical ceiling rather than a live runtime picker.
> - AuraScan's 12-agent graph is a clean conceptual model rather than raw production logs.
> - Next, I'd add **weighted trust edges** (so an official regulator outweighs a single study), **recovery dynamics**, and calibration on real agent traces.
>
> Every algorithm—from PageRank and HITS to Girvan–Newman, threshold cascades, and Bayesian herding—is verified by **22 automated tests** against lecture examples, and all figures and animations regenerate from one script (`bash run_experiments.sh`).
>
> So the next time someone tells you to guard the biggest hub in a network... ask them which direction the arrows point first. Thanks for watching—happy to take any questions!"

---

## Quick Live-Demo Checklist

Before recording or presenting, open a terminal in `CECS427-Project/` with big text:
1. Run `python3 -m pytest -q` (confirm `22 passed`).
2. Have the three MP4s cued in order:
   - Chapter 2: `results/anim_agent_decision.mp4`
   - Chapter 3: `results/anim_aurascan_cascade.mp4`
   - Chapter 4: `results/anim_before_after.mp4`
3. Copy-paste the 5 Chapter 4 terminal commands (`rank`, then `simulate` with `hub`, `pagerank`, `betweenness`, `greedy`).
