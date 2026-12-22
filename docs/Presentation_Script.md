# AgentNet — Video Presentation Script (Veritasium Style)

**Title:** Why Guarding Your Most Connected AI Agent Fails Completely  
**Presenter:** Armin Rad  
**Course:** CECS 427: Dynamic Networks  
**Target Runtime:** 15–17 minutes  
**Narrative Spine:** Puts the viewer directly in Armin's shoes building **AuraScan**, breaking the **1 Big Hook Question** into **6 Chapters**—each split into **3 short, punchy sub-chapters** (zero walls of text).

---

## OPENING HOOK (0:00 – 1:20) — *Put Yourself in My Shoes*

### 0.1 The 2 AM AuraScan Bug
**[VISUAL — SLIDE 1: Talking head + quick mock-up of a phone scanning a barcode, then a red warning flag rippling across 4 screens.]**
> "Put yourself in my shoes for thirty seconds.
>
> For the past few months I've been building **AuraScan**—an app where you scan a product barcode or ingredient label, and behind the scenes a team of automated AI modules reads scientific sources, grades each ingredient, maps body-organ impacts, and gives you a personalized verdict.
>
> One night I caught a single wrong claim slip into one upstream research step. Within seconds, that one mistake showed up on the ingredient card, the organ map, the personalized health verdict, *and* our public comparison pages."

### 0.2 The Real Engineering Constraint
**[VISUAL: Budget icon — 1 blue Verifier Shield hovering over a 12-node network.]**
> "My first instinct was: *just fact-check every single step!*
>
> Except in a real product, deep fact-checking costs real latency and real money. You can't stall a barcode scan for thirty seconds checking all twelve modules. Suppose you only have budget to put **one** strict fact-checking verifier into the pipeline.
>
> Which module do you guard?"

### 0.3 The Big Hook Question
**[VISUAL: Bold dark card — biggest hub gets a shield while a red wave flows straight past it.]**
> "Almost everyone—including me—immediately says: **guard the biggest hub.** Protect the single most connected module in the system.
>
> Except when I actually tested that on AuraScan's workflow... guarding the biggest hub saved **zero agents.** Literally not one.
>
> So here is the big question we're going to solve together:
> **When one AI agent hallucinates inside a real product like AuraScan, why does protecting the biggest hub completely fail—and where should you actually put your one fact-checker instead?**"

---

## CHAPTER 1 (1:20 – 3:20)
### Question 1: *"Why is an AuraScan hallucination a network problem, not a prompt problem?"*

### 1.1 From One Chatbot to a 12-Agent Relay Race
**[VISUAL — SLIDE 2: Cut from 1 chatbot icon to AuraScan's 12-agent map (`results/aurascan_noverif.png`).]**
> "When most people hear 'AI hallucination,' they think of one chatbot giving one bad reply. You tweak one prompt and move on.
>
> In AuraScan, one barcode scan isn't one prompt—it's a **12-module relay race**. Each module reads the outputs of earlier modules and passes its result downstream.
>
> That means a single bad claim can cascade across the whole product. To study it, I built **AgentNet**, a Python tool that models any multi-agent workflow as a network."

### 1.2 Mapping Who Reads Whom (and Why)
**[VISUAL: Highlight left → middle → right across the 12 nodes.]**
> **`[CLASS CONNECTION — Directed Graphs]`**  
> *"In CECS 427 terms, this is a **directed graph**: 12 nodes (agents) and 29 directed edges, where `u → v` means agent `v` reads agent `u`'s output."*
>
> Trace it left to right in plain English:
> - **Left (`IN`, 6 nodes):** `LabelScanner` reads the barcode → `IngredientParser` splits the ingredients → three separate retrievers (`RegRetriever`, `LitRetriever`, `InstRetriever`) pull regulator lists, papers, and medical monographs → all four feed `EvidenceSynth`.
> - **Middle (`Core`, 3 nodes):** `EvidenceSynth` writes to `ResearchCache`, which loops back and forth with `GradeEngine` and `OrganMapper`.
> - **Right (`OUT`, 3 nodes):** Those graded outputs feed the screens users actually see: `Personalizer`, `ProductCard`, and `ContentHub`.

### 1.3 The Hidden Shape Inside AuraScan
**[VISUAL: Circle the 3 bow-tie zones and pulse the single dashed arrow `EvidenceSynth → ResearchCache`.]**
> **`[CLASS CONNECTION — Bow-Tie & Local Bridge]`**  
> *"Without trying to force it, my real app formed Broder's **bow-tie** from our Link Analysis lecture: **IN (6) → SCC Core (3) → OUT (3).**"*
>
> "And look right here between `EvidenceSynth` and `ResearchCache`: those two nodes share zero neighbors in common.
>
> **`[CLASS CONNECTION — Strong & Weak Ties]`**  
> *"That makes **neighborhood overlap = 0**—our graph's **only local bridge**."*
>
> Keep your eyes on that bridge. Next question: if one retriever makes something up, why would `EvidenceSynth` even believe it?"

---

## CHAPTER 2 (3:20 – 5:20)
### Question 2: *"How does one AuraScan agent decide whether to believe a false claim?"*

### 2.1 The Group-Chat Rumor Intuition
**[VISUAL — SLIDE 3: Simple 4-friend rumor icon.]**
> "Think about a group chat with four friends. If one friend sends a wild claim and the other three don't back it up, you probably ignore it.
>
> Once two of your four friends say the exact same thing, you start thinking: *wait, maybe this is real.*
>
> An aggregator agent like AuraScan's `EvidenceSynth` reading four upstream sources behaves the exact same way."

### 2.2 The Threshold Formula from Class
**[VISUAL: Clean payoff formula card: `q = b / (a + b)`.]**
> **`[CLASS CONNECTION — Coordination Game & Linear Threshold]`**  
> *"In CECS 427, we model each reading link as a **coordination game**: payoff **`a`** if both agents accept the false claim (A), payoff **`b`** if both reject it (B), and `0` on a mismatch. An agent flips from B to A the moment its fraction of infected sources **`p`** reaches **`q = b / (a + b)`**."*
>
> "In everyday words, **`q` is skepticism**:
> - `q = 0.50` means an agent demands at least half its sources to agree.
> - `q = 0.25` (`a = 3, b = 1`) means it's trusting—just **1 out of 4** bad sources is enough to flip it."

### 2.3 Watching `EvidenceSynth` Decide Live
**[PLAY ANIMATION — SLIDE 3: `results/anim_agent_decision.mp4`]**
> "I wrote a Matplotlib `FuncAnimation` visualizer in AgentNet (`python3 -m agentnet decide`) so you can watch `EvidenceSynth` decide frame by frame at `q = 0.50`:
> - **0 of 4 red:** `p = 0.00` — stays green.
> - **1 of 4 red (`LitRetriever`):** `p = 0.25 < 0.50` — holds firm!
> - **2 of 4 red (`RegRetriever`):** `p = 0.50 >= q` — bar hits the dashed line, and `EvidenceSynth` flips **RED**.
>
> Now imagine what happens in AuraScan when `EvidenceSynth` isn't skeptical at `0.50`, but trusting at `q = 0.25`: **that very first bad paper from `LitRetriever` already flips it.**"

---

## CHAPTER 3 (5:20 – 7:45)
### Question 3: *"Once one retriever hallucinates, how far—and how fast—does it wreck AuraScan?"*

### 3.1 Stepping Through the Wave
**[PLAY HERO ANIMATION — SLIDE 4: `results/anim_aurascan_cascade.mp4`]**
> "AgentNet's `run_cascade` runs this linear threshold rule step by step and stores every newly flipped wave in `history`. My `animate` command loops straight through `history` and turns each wave bright red. Watch `LitRetriever` hallucinate at `q = 0.25`:
> - **Step 0:** `LitRetriever` starts dark red (1/12).
> - **Step 1:** `EvidenceSynth` flips (1/4 = 0.25).
> - **Step 2:** The error crosses our **sole local bridge** into `ResearchCache`.
> - **Step 3:** `GradeEngine` reads the poisoned cache and flips red.
> - **Step 4:** Huge fan-out—`OrganMapper`, `Personalizer`, and `ProductCard` ALL flip at once.
> - **Step 5:** `ContentHub` flips—**8 out of 12 agents (66.7%) infected!**"

### 3.2 Why Five Steps—and Why Four Nodes Survived
**[VISUAL: Point to the 4 clean white nodes on the left of Slide 4.]**
> **`[CLASS CONNECTION — BFS & Blocking Cluster Theorem]`**  
> *"Two CECS 427 results show up immediately: those 5 waves match the exact **BFS shortest contamination path** (5 hops from `LitRetriever` to `ContentHub`). And by our **Clusters Are the Only Obstacles** theorem, the 4 clean nodes on the left survive because their holdout source density is **`1.00 > 1 − q = 0.75`**."*

### 3.3 The Razor-Thin Tipping Point
**[VISUAL: Callout stat — `q = 0.25 → 8/12` vs. `q = 0.30 → 1/12`.]**
> "Here's what stunned me for AuraScan: nudge `q` up by just `0.05` (to `0.30`)—or keep 11 agents at `0.25` and raise **only** `EvidenceSynth` to `0.50`—and the whole cascade collapses from **8/12 down to 1/12** in zero steps (blocking cluster density `0.75 > 0.70`).
>
> One skeptical gate changes everything. Which brings us back to my 2 AM engineering constraint: if I only get **one fact-checker**, where do I put it?"

---

## CHAPTER 4 (7:45 – 11:30)
### Question 4: *"I only get ONE fact-checker for AuraScan—why was my first instinct completely wrong?"*

### 4.1 My Prediction (Before Running the Code)
**[VISUAL — SLIDE 5: Red Prediction Banner.]**
> "Before testing AuraScan, I had already run AgentNet on a 19-agent cyclical team (`research_team.csv`) and 200-agent hub networks. On both, **out-degree** and **HITS hub** beat betweenness and PageRank.
>
> So I wrote down my prediction first: *guarding AuraScan's biggest hub (`out-degree` / `HITS hub`) will win again, and betweenness will lag behind.*"

### 4.2 The Live Terminal Test (and Plot Twist!)
**[VISUAL — SLIDE 5: Switch to Live Terminal with large font, run 5 commands (~75 sec).]**
```bash
A=data/aurascan_workflow.csv
python3 -m agentnet rank --data $A
python3 -m agentnet simulate --data $A --seeds LitRetriever --q 0.25 --verifiers 1 --strategy hub
python3 -m agentnet simulate --data $A --seeds LitRetriever --q 0.25 --verifiers 1 --strategy pagerank
python3 -m agentnet simulate --data $A --seeds LitRetriever --q 0.25 --verifiers 1 --strategy betweenness
python3 -m agentnet simulate --data $A --seeds LitRetriever --q 0.25 --verifiers 1 --strategy greedy
```
> "Look at that output. **My prediction completely blew up.**
> - **Out-degree & HITS hub** picked **`IngredientParser`** (out-degree 6, #1 hub `0.155`) → **8/12 still infected. 0% saved!** Think of a highway: putting a tollbooth *behind* the on-ramp catches zero cars. `IngredientParser` sits **upstream** of `LitRetriever`.
> - **PageRank** (`ContentHub`) and **HITS authority** (`ProductCard`) → **7/12 still infected.** That's putting a guard at the exit door *after* the building burned down.
> - **Betweenness** picked **`GradeEngine`** inside the `SCC` core → **3/12 infected**, saving **all 4 user-facing screens!** And if a stale bug starts directly inside `ResearchCache`, hub still loses **6/12**, while betweenness on `GradeEngine` drops it to **1/12**, tying greedy!
> - **Greedy** (the cheating upper bound that knows the seed) picked **`EvidenceSynth`**—our **sole local bridge**—stopping `LitRetriever` at **1/12**."

### 4.3 Watching the Verifier Shield Block the Wave
**[PLAY ANIMATION — SLIDE 6: `results/anim_before_after.mp4` + bottom chart `results/aurascan_compare_k1.png`.]**
> "Watch them race side by side:
> - Steps 0, 1, 2 look identical on both sides as the wave enters `ResearchCache`.
> - Step 3: left side floods every user screen; right side **slams into the blue `GradeEngine` shield and freezes at `3/12 [BLOCKED!]`**.
>
> Across **24 random seeds**, betweenness is #1 for 1 verifier (`43.4%` vs. `49.3%` for hub). Only when I pay for a **2nd** verifier (`k = 2`) does hub catch up (`32.6%` vs. `38.9%`)—because `GradeEngine` is the #2 HITS hub!"

---

## CHAPTER 5 (11:30 – 13:45)
### Question 5: *"Is this just a quirk of AuraScan—or a universal law of multi-agent networks?"*

### 5.1 Zooming Out to 200-Agent Networks
**[VISUAL — SLIDE 7: `results/s4_sweep.png` (left) + `results/s5_compare_ba.png` (right).]**
> **`[CLASS CONNECTION — Random Networks: ER, BA, WS]`**  
> *"To test if this generalizes, I ran 200-agent **Erdős–Rényi** (random), **Barabási–Albert** (hub-heavy), and **Watts–Strogatz** (clustered teams) networks."*
>
> "All three hit a cliff near **`q ≈ 0.30`**. Clustered Watts–Strogatz teams stay **94% infected** up to `0.25`, then plummet to **2%** at `0.35`. Clusters amplify lies below `q`, and act as firebreaks above `q`."

### 5.2 Why My Prediction Worked on BA, But Failed on AuraScan
**[VISUAL: Point to `results/s5_compare_ba.png` on Slide 7.]**
> "Look at the right chart: on 200-agent hub-heavy BA networks (`k = 10` verifiers), **HITS hub (`25.5%`) beats betweenness (`30.1%`).**
>
> That resolves the entire mystery: **symmetrical, looping networks reward hub defense; directed bow-tie pipelines like AuraScan reward bottleneck defense.**"

### 5.3 The 20-Reviewer Trap (Why More AI Agents Can Make Things Worse)
**[VISUAL — SLIDE 8: `results/s6_herding.png`.]**
> "One last trap I ran into thinking about AuraScan: *what if I just line up 20 AI reviewer agents in a row to double-check every card?*
>
> **`[CLASS CONNECTION — Information Cascades & Bayes' Rule]`**  
> *"If each reviewer sees earlier verdicts (the **urn model** from lecture, 60% private accuracy), Bayes' rule proves that once 'accepts' lead 'rejects' by **2**, every later reviewer rationally ignores its own check and copies the line."*
>
> "Across 10,000 trials, sequential reviewers lock into a **wrong cascade 30% of the time** (only **70%** accurate). Simply hiding earlier verdicts and taking an **independent majority vote** jumps accuracy to **81%**—for free."

---

## CHAPTER 6 (13:45 – 16:00)
### Question 6: *"So what did I actually learn for AuraScan—and what's still missing?"*

### 6.1 Three Engineering Rules I'm Taking Back to AuraScan
**[VISUAL — SLIDE 9 (Left): 3 numbered color-coded rule cards.]**
> "Every question we asked comes down to **three concrete rules** I can actually apply to AuraScan:
> 1. **Guard your bow-tie bottleneck, not your highest-degree hub.** Put strict deterministic verification on `GradeEngine` (core chokepoint) and `EvidenceSynth → ResearchCache` (local bridge).
> 2. **Push key aggregators past `q > 1/d`.** Requiring at least 2 of 4 sources to agree at `EvidenceSynth` stops single-source hallucinations before they ever hit cache.
> 3. **Keep reviewers blind until vote time.** Independent checks beat sequential herding (`81%` vs. `70%`) at zero extra compute."

### 6.2 Honest Limitations & What I'd Build Next
**[VISUAL — SLIDE 9 (Right): Limitations & 22/22 test verification card.]**
> "This prototype still has real limits:
> - Adoption is **binary** (clean vs. infected) with no confidence decay or recovery across hops.
> - `greedy` cheats by knowing the seed, so it's a theoretical ceiling, not a runtime strategy.
> - Next steps: **weighted trust edges** (official regulators outweighing a single study), **recovery dynamics**, and calibrating `q` on real audit logs.
>
> Every algorithm is verified by **22 pytest unit tests** matching CECS 427 lecture examples, and `bash run_experiments.sh` reproduces every chart and animation."

### 6.3 Closing Callback to the Hook
**[VISUAL — SLIDE 10: Dark closing quote + GitHub link.]**
> "So the next time you're building an AI pipeline—or anyone tells you to guard the biggest hub in a network...
>
> **ask which way the arrows point first.**
>
> Thank you—I'd love to take your questions!"
