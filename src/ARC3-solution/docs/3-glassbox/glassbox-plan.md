# Glassbox: a modular, inspectable world-model pipeline for Goose

*Plan written 15 Oct 2026 for CMPE 295B (StochasticGoose track). It **replaces Rulebook v2** (`docs/2-llm-history/rulebook-v2.md`) after CP1's gate failed on 15 Oct. v1's and v2's results and verdicts stand unchanged; they are reported as the history that motivates this plan. Every Glassbox gate is pre-registered in a new file, `docs/3-glassbox/glassbox-prereg.md`, before the run it judges. Lives at `docs/3-glassbox/glassbox-plan.md`; where it sits in the project's story: `docs/README.md`. Revised 16 Oct after the repo refactor: file paths, numbered stage files, a one-line "problem it fixes" on every module card, and the two-tier calendar (§7).*

---

## How to read this document

| If you want… | Read |
|---|---|
| What is different between the new overview and our current plan | **Part 1, §1** |
| The new plan on one page | **§2** |
| The problem each stage fixes, in one line | §2.3, the first line of every module card in §5, and `custom_agents/gb/README.md` |
| Why each design choice was made, with evidence | §3 (principles), and the "Why" row of every module card |
| How the pieces stay separate so one can be tuned without touching the others | §4 (the artifact contract) |
| Each module in detail (what, files in/out, how, knobs, test alone, what it shows, pros/cons, risks, cut line) | §5 |
| How we'll know whether it worked | §6 (metrics, arms, pre-registered gates) |
| Dates | §7 (calendar, slip rules, tomorrow's checklist) |
| Compute, risks, open decisions, report outline | §8–§11 |
| Sources | §13 |
| Where this plan sits after the Goose upgrades and the earlier LLM attempts | `docs/README.md` |

**Names used throughout.**

- **Stages:** S1 SEE, S2 WRITE, S3 CHECK, S4 CARRY, S5 ACT, S6 SHOW. **Helpers:** H1 VOCAB (primitive library), H2 SCHEDULER, H3 TEMPLATES (the learned cross-game add-on).
- **Trust tiers:** *hypothesis*, *trusted*, *axiom* (§5.3).
- **Arms:** A0 = `mb_gated_att` (112 levels on 25 games × 3 seeds × 100k actions); GB = Glassbox; GB-free = Glassbox with the LLM switched off.
- **Gates:** G0 (a diagnostic, not a gate), G1–G4 (§6.3).
- A **case** is a distinct (screen with decorations blanked, action), exactly as in `custom_agents/gb/core/evidence.py`. A **move** is one recorded transition.

---

# Part 1 — What's different: the new overview vs our current plan

## 1. The new overview against Rulebook v2 and the code

### 1.1 The short answer

The overview is mostly a re-description of Rulebook v2 plus about six genuinely new ideas. Roughly half of what it lists as options already exists in Rulebook v2's code (now `legacy/rulebook/wm/`, copied to `custom_agents/gb/core/`) (composable claimed-cell rules, PARAMS re-binding, counterexample refinement, change-based grading, event triggers), and several things it says the project has "proven" or "implemented" are not in the repo.

What is genuinely new, and worth adopting:

1. explicit **relational facts** computed in Python before the LLM sees a move;
2. a tested **primitive library now**, rather than in CP3;
3. rules split **by mechanic**, with a priority between them (blocking overrides movement);
4. **trust tiers tied to what a rule is allowed to do** (reorder → soft prune → hard prune);
5. a **lookahead** that scores imagined futures by novelty;
6. a **per-stage diagnostic report**, and the principle that every stage writes a small artifact you can inspect and re-test offline.

What it drops are the things that made v2's results believable: pre-registered gates, held-out game tiers, the "nothing changes" and "memory" baselines, the LLM-free ablation, the off-path isolation check, multiple seeds, and a calendar.

The most important thing the overview doesn't know is **CP1's result (15 Oct)**. Re-binding fixed the transfer problem: 0.0% wrong at T1 on all 8 dev games, against v1's 58.8% on ft09. But the 27B wrote no trusted rule at all on tu93, tr87 and m0r0, and only partial rules on g50t and cd82. **The bottleneck has moved from "rules don't transfer" to "the model doesn't write enough exact rules".** Ideas 1–3 attack exactly that, which is the main reason to adopt them now.

### 1.2 Side by side, area by area

Legend for the middle column: ✅ built and run; 📋 planned in v2 but not built; ✖ in neither.

| Area | The new overview proposes | What we have now | The difference that matters |
|---|---|---|---|
| **Objective** | Optimise RHAE, which "heavily penalizes brute-force trial and error" | Levels completed at 100k actions against A0 (112 levels on 25 × 3); RHAE is computed but secondary (`analyze_curves.py`) | Official scoring gives a level min(1.15, h/a)² and budgets AI runs at 5× the human median per level [R1][R2]. At 100k actions every arm we run scores ~0 RHAE, so **levels stay primary**. It also removes the overview's main objection to probing ("experiments cost RHAE"): 30 probe moves are noise in 100,000. |
| **Grid → text** (its Problem 1) | 1A run-length / coordinate lists; 1B object diffs + relational tags; 1C motion-grouped sprites + a VLM | ✅ before/after **images** (Qwen3.8-27B reads them; up to 10 per prompt); ✅ every changed area as text with bounding box and colour flows; ✅ rigid shape-move detection and a description of the clicked region (`legacy/rulebook/wm/rules.py`: `move_text`, `detect_moves`); ✅ `api.layout` (single-colour regions). ✖ relations; ✖ object correspondence beyond rigid moves; ✖ multi-colour objects | We are already past 1A and between 1B and 1C. What's missing is **relations** (touching, blocked-ahead, aligned, distance-to-nearest) and a check of whether the object description explains the *whole* change. |
| **Rule synthesis** (Problem 2) | 2A two-turn split + counterexample retry; 2B micro-rules per mechanic + a coordinator; 2C invent hidden-state variables | ✅ per action group, up to 4 composable rules that each claim cells (`gb/core/book.py`; a cell claimed two ways is UNKNOWN); ✅ REx-style bandit refinement showing up to 6 failing moves (`legacy/rulebook/tools/wm_refine.py`); ✅ residual and two-level prompts (`legacy/rulebook/wm/rules2.py`); ✅ a code-only retry after an overrun; 📋 `api.t` (planned, cut); conflicts are excluded from trust | **2B already exists**, cut differently: by action group and claimed cells, with no priority between rules. **2A was measured and declined** on 14 Oct (§1.3). 2C isn't built. |
| **Transfer** (Problem 3) | 3A PARAMS + "Schema Fitters"; 3B a core-knowledge DSL; 3C wake-sleep library learning across games | ✅ PARAMS contract, literal lint, re-binding by successive halving (`gb/core/contract.py`, `gb/core/lint.py`, `gb/core/bind.py`); 📋 CP3: helper library (≤ 30 helpers), 12 mechanic schemas, playbook, Goose prior; 📋 CP5: a fine-tuned rule writer | 3A exists as **re-binding**, not schema fitting. 3B was CP3's and was deliberately *not* moved into CP1 on 14 Oct "with no evidence yet"; **CP1's result is now that evidence**. 3C ≈ CP3 + CP5. |
| **Verification** (Problem 4) | 4A change-mask gating; 4B tiers at 1–4 / 5+ / 15+ clean passes; 4C active falsification | ✅ claimed-cell exactness, cell coverage, case coverage, gain, ≥ 20 moves, ≥ 20 changed cells, conflicts excluded; ✅ "nothing" and "memory" baselines with attempt-resampled 95% intervals (`gb/core/metrics.py`); 📋 CP2: soft suppression ×0.1 (never zero), suspend on the first contradiction, the map counts trusted no-ops as tried, disagreement probes (≤ 5% of moves, ≤ 30 probe moves) | We are **already stricter than 4A**. The overview's thresholds are **much looser than ours**: after 5 clean passes the error rate can still be as high as 45% at 95% confidence (§5.3); our "trusted" needs ≥ 20 moves and 100% on every level seen. |
| **Goals** (Problem 5) | 5A novelty score in a lookahead; 5B an LLM-written goal heuristic; 5C hierarchical sub-goal planning | ✅ Goose's novelty label and the map's frontier routing (no simulation); 📋 CP2: LLM-free goal hints; 📋 CP4: completion test, `progress()`, planner, executor | **No lookahead exists anywhere in the repo.** A lookahead needs whole-screen predictions, and CP1 shows those are rare (g50t's and cd82's rules each claim only part of a change). |
| **Compute** (Problem 6) | 6A synchronous, surprise-triggered calls capped at ~4 s; 6B async System 1 / System 2; 6C a 7B + 27B cascade | 📋 CP2: warm-up, level-up, counterexample and stall triggers; per run 16 requests / 48 completions / 400k tokens; 12,288-token answers; synchronous; one Goose run beside the server; vLLM sleep mode as a fallback | **6A is already CP2's design** (planned, not built). "4 seconds" is off by about 30×: a typical answer is ~10,000 tokens at 80–150 tokens/s. |
| **Diagnostics** | one `run_diagnostics.md` per episode with 4 numbers | ✅ per-run `report.md`, per-game JSON holding every candidate, answer caches, `metrics.json`, curves, `paired_compare` verdicts. ✖ a per-stage funnel; ✖ a per-move viewer | **A real gap.** Our numbers are rigorous but spread over many files, and nothing shows one move's prediction next to what really happened. |
| **Evaluation discipline** | not addressed | ✅ pre-registration; tiers (8 dev / 2 seen / 8 A/B-offline / 7 untouched); sealed results; artifact registry; `tools/cpu_check.py` isolation; `paired_compare --expect`; the LLM-free arm (C2-free) | Without these there is no way to tell a real gain from seed noise (the 9.6× spread from semester 1) or from tuning on the test games. |
| **Calendar** | not addressed | v2 ladder CP0–CP5 with dates; 30 Oct draft, 2 Nov idea lock, 7 Dec final | Any replacement has to fit those three dates. |

### 1.3 Claims in the overview that don't match the repo or the sources

| The overview says | What is actually true | Where to check |
|---|---|---|
| "As implemented in our project's Schema Fitters" | Re-binding (`gb/core/bind.py`) fits a rule's PARAMS by search. Mechanic schemas were CP3 and were never built. | `rulebook-v2.md` §6.3; `legacy/rulebook/wm/` |
| "Keep our project's proven Two-Turn Split (which completely solved token truncation)" | The split was *proposed* by the 14 Oct review and *declined* after measurement: cutting thinking at 6,144 tokens lost 5 of 8 admitted rules on 208 recorded answers; 12,288 tokens plus the code-only retry lost none. CP1 still had 193 of 439 answers (44%) run out of room; the retry rescues most of them. | `rulebook-v2.md` §10.5; `rulebook-v2-cp1-results.md` §5 |
| "Virtual Lookahead (return_map.py)" | `return_map.py` remembers seen screens and walks the shortest known route back to untried actions. It never simulates a move. | `custom_agents/return_map.py` |
| "As discovered in our wm/metrics.py work … a rule that predicts 'nothing ever moves' is still 99.8% pixel-accurate" | No metric in the repo scores pixel accuracy. v1 graded whole-board exactness per case; v2 grades claimed cells; both are compared against an explicit "nothing changes" baseline. The trap it describes was never in our code. | `gb/core/metrics.py`, `gb/core/check.py` |
| "Counterexample debugging fixes 50%+ of simple … errors" | No source is given. Our own measurement: near-miss refinement made 2 of 7 groups exact within 12 calls each, and both got there by covering less. | `rulebook-v2-cp0-results.md` |
| Option 1C's source, "Active Abstraction with Programmatic World Models for ARC-AGI-3 (2026)": a hierarchical parser with common-fate motion grouping and a small VLM | That paper is **Tycho**. It deliberately imposes no fixed object decomposition (the model-writing agent chooses its own state: grid, objects, counters, modes), and it describes no motion-grouping parser and no separate VLM. Its findings that matter here are different (§3). | Tycho [R4] |
| "Autumn: Causal Discovery Through Program Synthesis (Das, Solar-Lezama, Tenenbaum), POPL 2023" | The POPL 2023 paper is *Combining Functional and Automata Synthesis to Discover Causal Reactive Programs*, by Das, Tenenbaum, Solar-Lezama and Tavares. | [R11] |
| "Multimodal Reasoning to Solve the ARC-AGI Challenge (2025)" | I could not find a paper with this title. The closest match is *Think Visually, Reason Textually: Vision-Language Synergy in ARC* (Zhang et al., 2025): images help a model *summarise* a rule, text helps it *apply* one. | [R17] |
| "Probing Spatial Reasoning in Large Language Models (2025)" | Real, under the title *Stuck in the Matrix: Probing Spatial Reasoning in Large Language Models* (Bai et al., Oct 2025): an average 42.7% accuracy loss as grids scale up. | [R15] |
| "No LLM call can ever exceed … 4 seconds" | CP1 ran 551 requests in 9 h 4 min with up to 4 groups in parallel. Online answers will take roughly 1–2 minutes each. | `rulebook-v2-cp1-results.md` §5; `rulebook-v2.md` §5.4 |
| "Almost every ARC-AGI-3 game is built from the same ~15 geometric building blocks" | Unsupported. The ARC-AGI-3 report says environments use core-knowledge priors (objectness, basic geometry and topology, basic physics, agentness) and that later levels compose concepts introduced earlier. | [R1] |
| "A local model (Qwen 27B)" | Qwen3.8-27B, AWQ INT4 (`cyankiwi/Qwen3.8-27B-AWQ-INT4`), served by vLLM from `.venv-llm`. | `CLAUDE.md` |
| "Flattened text rows break vertical relationships" | True in general (Xu et al. saw GPT's accuracy fall on vertical objects in text grids [R14]), but our prompts don't send flattened grids. They send images plus change descriptions. | `legacy/rulebook/wm/rules.py` |

### 1.4 What the overview adds that v2 doesn't have

| # | New idea | Status in v2 | Kept in Glassbox as |
|---|---|---|---|
| 1 | Relational facts computed in Python (touching, blocked ahead, aligned, distance) | absent; v2 sends geometry, not relations | S1 SEE (§5.1) |
| 2 | A tested primitive library before the next LLM run | CP3 (19–31 Oct); declined for CP1 on 14 Oct | H1 VOCAB (§5.7), used from G1 on |
| 3 | Micro-rules per mechanic, with a priority rule for conflicts | composition by cells; a clash is UNKNOWN | priorities + exceptions in S3 (§5.3) |
| 4 | Trust tied to what a rule may do (reorder → soft prune → hard prune) | two tiers (admitted, trusted) and one soft multiplier | three tiers with statistical thresholds (§5.3) |
| 5 | A lookahead scored by novelty, w1·(object changed) + w2·(new position) − w3·(already visited) | no search until CP4 | IMAGINE in S5, built on the return map (§5.5) |
| 6 | Per-stage diagnostics (perception coverage, compile rate, rule survival, action savings) | gate tables only | S6 SHOW: funnel, stage panels, case viewer (§5.6) |
| 7 | "Every stage is an inspectable artifact testable offline in under a second" | one 711-line driver (`legacy/rulebook/tools/wm_tier0a_v2.py`) runs everything | the artifact contract (§4) |

### 1.5 What v2 has that the overview doesn't (and Glassbox keeps)

- **Pre-registration**, held-out tiers, the artifact registry and sealed results (v2 §2.4). Glassbox writes a new pre-registration but keeps the rules.
- **The tier draw.** The A/B-offline and untouched tiers have never been run by any v2 checkpoint, so they are still clean. Glassbox keeps them exactly (`tiers.py`).
- **Two baselines for every offline number** ("nothing changes", "memory"), with intervals that resample attempts.
- **The trust bar** that produced 0.0% wrong at T1 on all 8 dev games.
- **The LLM-free ablation**, so "does the LLM help?" gets a direct answer.
- **Off-path isolation**: removable hooks (`# [tag]` lines) and `tools/cpu_check.py`.
- **Measured budgets**: 12,288-token answers with the code-only retry; the KV-cache arithmetic beside Goose (v2 §5.4).
- **The A0 reference**: 75 reusable `mb_gated_att` confirm runs, so the baseline never has to be re-run.
- **Answer caches** that make every offline rerun exact.

### 1.6 Why change now: what CP1 told us, and where each lesson lands

| CP1 lesson (numbers from `rulebook-v2-cp1-results.md` and `rulebook-v2-cp0-results.md`) | What Glassbox does about it |
|---|---|
| **Transfer form is fixed.** T1 wrong 0.0% on every dev game; ft09's rules re-bound from colour 9 to 12, and its tile rule's claimed cells are right on 99.9% of the 1,346 moves it applies to on the next level. | Keep re-binding as S4, unchanged in substance. |
| **Yield is the bottleneck.** tu93: no admitted rule (best 77% claimed-exact). tr87: no rule got more changed cells right than wrong. m0r0: 11 admitted, none exact (best 99.8%). g50t, cd82: rules explain part of each change. | S1 relations, H1 primitives, S3 guard fitter and exceptions. |
| **Near-misses become exact only by narrowing** (CP0: tu93's exact rule covers 41% of its group, dc22's 7%). | S3's guard fitter learns *when* a rule fails from relational features, without the LLM; an exception rule covers the failing moves instead of deleting them. |
| **Overruns grew**: 44% of answers (v1 22%, CP0 34%). | H1 shortens code; S2 asks for one mechanism per rule. |
| **Memory is strong within a level** (per move: tu93 0.85, tr87 0.48, m0r0 0.45), because moves repeat screens. | S5 uses exact memory (the map's edges) first and rules only for actions never tried. |
| **vc33 had too little to re-fit on** (2 changing cases in the first 300 moves). | S4 online waits for enough changing cases, not a fixed number of moves. |
| **Partial rules are useful but invisible to the whole-screen metric** (g50t, cd82). | S5 uses partial rules for no-op and probe decisions; only IMAGINE needs whole-screen predictions. G1's primary metric credits partial rules (cell coverage). |

---

# Part 2 — The new plan: Glassbox

## 2. The plan on one page

### 2.1 The idea, as it will be declared on 2 Nov

> **Glassbox.** An exploring agent (Goose) works with a local LLM that writes small, replay-checked rules about a game from Goose's own transitions. A deterministic perception stage describes every transition as objects, relations and an object-level change. The LLM writes one mechanism per rule using a tested library of grid primitives, and a guard fitter turns near-miss rules into exact ones without the LLM. Rules earn trust in three tiers, each allowed to do more than the last. They carry from level to level by automatic re-binding, and from game to game as a frozen catalog of rule templates, adopted only when exact on the new game. Trusted rules steer Goose: they suppress moves known to do nothing, direct probes at what the rules can't yet explain, and extend Goose's map with predicted moves that a short novelty-and-goal search can use. Every stage is a separate module with its own files, its own tests and its own diagnostic page.

Work after 2 Nov refines the stages named here; it does not add a new idea.

### 2.2 The pipeline

```mermaid
flowchart LR
    REC[("Goose's recordings<br/>(corpus .npz)")] --> S1["S1 SEE<br/>objects · relations · diffs"]
    S1 --> S2["S2 WRITE<br/>LLM writes micro-rules"]
    S2 --> S3["S3 CHECK<br/>replay · guards · tiers"]
    S3 --> S4["S4 CARRY<br/>re-bind on each level"]
    S4 --> S5["S5 ACT<br/>prune · probe · imagine · goals"]
    S5 --> GOOSE(("Goose + return map"))
    GOOSE --> REC
    H1[["H1 VOCAB<br/>tested primitives"]] -.-> S2
    H1 -.-> S3
    H2[["H2 SCHEDULER<br/>when the LLM runs"]] -.-> S2
    H3[["H3 TEMPLATES<br/>rules learned on dev games"]] -.-> S3
    S1 -.-> S6["S6 SHOW<br/>report page + case viewer"]
    S3 -.-> S6
    S4 -.-> S6
    S5 -.-> S6
```

Solid arrows carry data; dotted arrows are helpers and the read-only diagnostic layer. Offline (gates G1 and G3) the loop is cut after S4: recordings in, scored rule books out. Online (G2 and G4) it runs inside Goose's game loop.

### 2.3 In one minute

- **S1 SEE** turns every move into objects, relations and an object-level diff, and checks whether that diff explains the whole change. No LLM.
- **S2 WRITE** asks the local 27B for one small mechanism at a time, written with the H1 primitives, with the facts from S1 beside the pictures it already sees.
- **S3 CHECK** replays every rule on every recorded case, fits guards that make near-misses exact, composes micro-rules with priorities, and assigns each rule a tier. No LLM.
- **S4 CARRY** re-binds rules on each new level (no LLM). **H3 TEMPLATES**, the learned add-on, re-binds rules learned on dev games on a new game before the LLM is asked.
- **S5 ACT** steers Goose: suppress known no-ops, probe what's unexplained, extend the map with predicted moves, lean toward goal hints. Goose still samples every move and still trains exactly as before.
- **S6 SHOW** builds one offline page per run: a funnel per game, a panel per stage, and a case viewer showing prediction against reality move by move.
- **H2 SCHEDULER** decides when the LLM runs, inside a fixed, measured budget.

### 2.4 What changes from Rulebook v2

| Aspect | Rulebook v2 | Glassbox | Why the change |
|---|---|---|---|
| Structure | one ladder (CP0–CP5); one driver runs the whole offline pipeline | six stages and three helpers, each a pure function from files to files, runnable and testable alone | tune one stage without re-running or re-reading the rest (§4) |
| What the LLM sees | images + exact changed areas + rigid moves | the same, plus objects, their correspondence, relations, and whether the object diff explains the change | object-based text nearly doubled GPT-4 on ARC [R14]; spatial reasoning collapses as grids grow [R15] |
| How rules are written | raw numpy against `api` | primitives from H1, one mechanism per rule, an optional `KIND` and `PRIORITY` | shorter programs, fewer overruns; a DSL let a 220M model work on ARC [R18] |
| Near-misses | LLM refinement (bandit) | guard fitter first (no LLM), then an exception prompt, then refinement | CP0: refinement made 2 of 7 exact, both by narrowing |
| Composition | by cells; a cell claimed two ways is UNKNOWN | the same, plus priority: an exception beats its default where it applies | lets "move" and "blocked" be two simple rules instead of one hard one |
| Trust | admitted / trusted | hypothesis / trusted / axiom, each with fixed uses and thresholds from the rule of three | a single lucky rule can never prune; thresholds are explainable |
| Online use | CP2 guide: soft weights, probes, goal hints, map tried-marking | the same, plus exploration-matrix probes and IMAGINE (the map extended by predicted moves) | memory first, rules for the untried; exploration aimed at the unexplained [R5][R12] |
| Planning | CP4 planner (2–22 Nov, 8–12 days) | no separate planner; IMAGINE and contact goals are short searches inside the map | far less to build; every imagined step is checked |
| Across games | CP3 (helpers, 12 hand-designed schemas, playbook, Goose prior) and CP5 (fine-tune) | H1 hand-written vocabulary now; H3 templates learned from dev-game rules in November; both frozen and registered | your call: hand-written first, a learned add-on after |
| Diagnostics | `report.md` per run | S6 report page and case viewer for every run, PNGs for the report | see where each game breaks, and why |
| Gates | CP1–CP5 | G1–G4 under a new pre-registration; v2's honesty rules kept | full replacement, your call |
| Headline test | Confirm 1 (23–27 Oct) + Confirm 2 (23–28 Nov) | one confirm, 16–20 Nov, on the final frozen configuration | your call: the strongest result by 7 Dec; the 30 Oct draft reports dev-game results |

### 2.5 What is reused and what is new

On 16 Oct Rulebook v1/v2's code was frozen in `legacy/rulebook/` (git tag `rulebook-v2` is the code as run), and the modules Glassbox reuses were **copied** to `custom_agents/gb/core/`. `legacy/` is a leaf, so nothing imports it.

| Piece | Where it lives now | In Glassbox |
|---|---|---|
| Evidence index, masks, splits | `gb/core/evidence.py` | copied unchanged: S1's input |
| Sandbox | `gb/core/sandbox.py` | copied; H1's primitives are injected through `compile_functions(..., extra=...)`, the hook v2 already uses for slot types |
| Rule contract, slot types | `gb/core/contract.py` | copied; two optional fields added in Glassbox's own wrapper (`KIND`, `PRIORITY`) |
| Literal lint | `gb/core/lint.py` | copied unchanged |
| Re-binding search | `gb/core/bind.py` | copied unchanged: S4 and H3 |
| Composition worker | `gb/core/book.py` | wrapped; priority composition is a new worker in `gb/s3_check.py` that falls back to `book.compose` when no rule has a priority |
| LLM client and cache | `gb/core/llm.py` | copied unchanged |
| Metrics, intervals, baselines | `gb/core/metrics.py`, `gb/core/check.py` | copied unchanged |
| v1/v2 prompts and pictures | `legacy/rulebook/wm/rules.py`, `rules2.py` | frozen; S2 copies the picture and text helpers it needs into `gb/s2_write.py` |
| Bandit refinement | `legacy/rulebook/tools/wm_refine.py` | its policy copied into `gb/s2_write.py` |
| Tiers, registry | `tiers.py`, `registry.py` (repo root), `tools/artifacts.py`, `artifacts/registry.json` | reused as is (the tier lists are unchanged) |
| Verdicts, isolation | `tools/paired_compare.py`, `tools/cpu_check.py` | reused as is |
| Server | `experiments/llm/serve.sh` (+ `make_env.sh`) | reused; Glassbox's job launcher copies the pattern of `legacy/rulebook/experiments/llm_run.sh` |
| Return map | `custom_agents/return_map.py` | subclassed (`GbMap`), never edited |
| Grid helpers | `custom_agents/gridtools.py` | reused; S1 builds on `label_components` and `connected_components` |
| A0 reference | `results/confirm_upgrade/20260927_221915/` (75 runs) | reused as A0 and as the recordings for G1, G3 and the offline counterfactual |
| **New** | `custom_agents/gb/`: `artifacts.py`, `s1_see.py`, `s2_write.py`, `s3_check.py`, `s3_guards.py`, `s4_carry.py`, `s5_act.py`, `s6_show.py`, `h1_vocab.py`, `h2_schedule.py`, `h3_templates.py` (one file per stage, numbered in the order data flows) | the stages and helpers |
| **New** | `tools/gb_offline.py`: one driver (`--stage see`, `write`, `check`, `carry` or `show`; `--from-cache`; `--import-cp1`) | driver |
| **New** | `experiments/glassbox/` (`glassbox.toml`, `gb.mk`, launchers), `tests/test_gb_*.py`, `docs/3-glassbox/glassbox-prereg.md` | config, tests, registration |

**Two rules that keep v1, v2 and the comparison with CP1 honest.** (1) `legacy/rulebook/` is frozen: its prompts and tools are never edited (their answer caches are keyed on the prompts). (2) `gb/core/` may change only in ways that leave CP1's registered numbers unchanged when CP1 is re-scored with it. That check (`tests/test_gb_regression.py`, built with `--import-cp1`) runs before every commit that touches `gb/core/`. Anything that should change a result goes in a stage file, behind a knob in `glassbox.toml`.

### 2.6 The milestones at a glance

| Milestone | Dates | Ends with | Standalone product if we stop there |
|---|---|---|---|
| **M0** Foundation | Fri 16 – Sun 18 Oct | v2 closed; pre-registration skeleton; artifact contract; S6 v0 on CP1's data | a viewer that explains CP1's results game by game |
| **M1** Offline rule factory | Mon 19 – Fri 23 Oct | G0 (guard rescue, no LLM), **G1** (offline rule test) | an offline rule learner with perception, vocabulary, guards and tiers, measured against CP1 on the same recordings |
| **M2** Online guide | Sat 24 Oct – Sun 1 Nov | **G2** (dev sweep, 8 games × 2 seeds) | the first Glassbox agent; the 30 Oct draft reports M1 and whatever of M2 has finished |
| — | **Mon 2 Nov** | idea statement (§2.1) | |
| **M3** Extensions | Mon 2 – Fri 13 Nov | **G3** (template held-out A/B); IMAGINE built if G1/G2 justify it; dev sweep 2 | cross-game templates and imagined moves, each measured on its own |
| **M4** Freeze and confirm | Sat 14 – Fri 20 Nov | **G4** (25 games × 3 seeds × 100k) | the final agent, adopted or not, with its funnel |
| **M5** Ablations, write-up | Sat 21 Nov – Mon 7 Dec | final report | per-stage ablations; optional frontier showcase |

**Two targets over the milestones (Matt, 16 Oct):** every stage and helper tested at least once on real data by about **Sun 1 Nov** (soft), and every gate run by **Fri 27 Nov** (hard). §7 says what "tested" means for each part.

---

## 3. Design principles

Each principle is used to settle at least one design choice in §5. Evidence numbers [R#] refer to §13.

| # | Principle | What it decides | Why (evidence) |
|---|---|---|---|
| P1 | **Every stage is a pure function from files to files.** | the artifact contract (§4); each stage's test-alone command | You can only tune what you can isolate. Kepler reports that high scores hid faulty components (a broken planner masked by automatic repair), and argues for inspection beyond the score [R6]. Our own history agrees: v1's ft09 rule looked fine until a separate transfer measurement showed it 59% wrong. |
| P2 | **Describe a move as objects and relations before the LLM sees it — and keep the pictures.** | S1; S2's prompt | Object-based text nearly doubled GPT-4's ARC score (13 → 23 of 50) and removed its horizontal/vertical gap [R14]. LLM spatial accuracy falls 42.7% on average as grids grow [R15]; on 7×7 mazes Gemini scored 80% given adjacency lists and 16% given character grids [R16]. Images are better for *summarising* a rule, text for *applying* it [R17]; the Milestone #1 winner credits multimodality [R3]. So relations are added, nothing is taken away. |
| P3 | **Write mechanisms with a small tested vocabulary, and measure whether it gets used.** | H1; S2's contract | A DSL let a 220M model write useful ARC programs [R18]; documentation helps a synthesiser use a library [R31]; learned abstractions cut TheoryCoder-2's tokens to ~28% of WorldCoder's [R13]. Against: the Milestone #1 winner found hand-crafted tools *hurt* its Qwen 27B [R3], and learned libraries are often barely reused [R19]. Hence: small, optional, A/B-tested, usage counted. |
| P4 | **Separate a mechanism from the condition under which it fails, and learn the condition without the LLM.** | S3's guard fitter and exceptions | CP0's near-misses (90–97%) became exact only by shrinking their coverage. Learning preconditions from features is standard in abstraction learning (VisualPredicator's cluster-and-intersect [R20]); PoE-World adds hard constraints beside its experts and lost planning success without them (5/9 → 2/9 on Montezuma) [R9]. |
| P5 | **Trust is statistical and staged by what it allows.** | S3's tiers | With zero failures in n distinct cases, the 95% upper bound on the error rate is 1 − 0.05^(1/n): 45% at n = 5, 14% at 20, 4.9% at 60 [R28]. PoE-World weights and prunes experts by fit [R9]. v1's lesson: trust follows evidence and is suspended at the first contradiction. |
| P6 | **Exact memory first, rules second.** | S5 | Within a level, "repeat what this screen and action did last time" is right on 85% of tu93's moves (CP1). The return map already holds that memory; Go-Explore's lesson is to remember and return [R24]. Rules add value where memory has nothing: untried actions, new screens, new levels. |
| P7 | **Imagine only where the model claims the whole screen, and check every imagined step.** | S5 IMAGINE | Planning with code world models is 4–6 orders of magnitude faster than asking an LLM, but matched the true simulator's return only when the program was fully accurate [R22]. Rodionov's executor compares every predicted frame and stops at the first mismatch [R7]. |
| P8 | **Explore what the model can't explain.** | S5 probes and contact goals | OPINE-World's "ontology error" (mixed outcomes for the same object type, action and context) steers exploration; without its Bayesian layer RHAE fell from 78.4 to 58.2 [R5]. EMPA sets goals to create contacts between object types it hasn't seen interact, and reached human-level efficiency on 79 of 90 games [R12]. |
| P9 | **Call the LLM on events, not on a clock; fewer, better calls.** | H2 | In Tycho's matched study, modelling on request scored 88.5 RHAE and automatic repair after every failure 83.1, even though automatic repair produced more accurate models [R4]. Exactness is not the same as usefulness. |
| P10 | **Carry mechanisms between levels; carry ways of learning between games, adopted only when exact on the new game.** | S4, H1, H3 | Levels compose concepts learned earlier in the same game [R1]; each game is hand-crafted to be novel, and frontier models wasted actions mapping games onto familiar ones [R33]. TheoryCoder-2 reused a learned `move_to` across games [R13]. |
| P11 | **Show every run as a funnel and every failure as a picture; report every seed.** | S6 | With few runs, report interval estimates, all runs and the probability of improvement rather than a single median [R23]. Our semester-1 variance (9.6× across seeds) makes single numbers misleading. |
| P12 | **Keep everything new behind a flag that defaults to off, and prove the off path is unchanged.** | the `# [gb]` hooks; `cpu_check.py` | the repo's standing rule (`CLAUDE.md`), which made every earlier ablation clean. |

---

## 4. The artifact contract: how the stages stay separate

This is the mechanism behind "tweak one part without adjusting the others". Every stage reads files and writes files; nothing passes between stages in memory except inside the online agent, where the same functions are called directly.

### 4.1 One folder per run, one subfolder per stage

```
results/glassbox/<run>/
  manifest.json      git commit, config hash, stage versions, input hashes, timestamps
  config.toml        frozen copy of experiments/glassbox/glassbox.toml as used
  evidence/          <game>_L<k>_{train,fit,score}.npz       gb.core.evidence.LevelEvidence.save (S1's input)
  s1_see/            <game>_L<k>_<split>.facts.npz           per case: objects, diff class, closure, feature bits
                     <game>_L<k>_<split>.facts.jsonl         per case: the facts text (what S2 shows, what S6 displays)
                     <game>_L<k>.roles.json                  role hints: mover, static, click-changers, counter cells
                     <game>_L<k>.matrix.json                 exploration matrix: (object type, action family) -> outcome counts
  s2_write/          <game>/answers.jsonl                    every LLM answer: prompt hash, text, finish, tokens, seconds
                     <game>/candidates.jsonl                 parsed rules: id, group, KIND, PRIORITY, code, lint, parse status
                     llm_cache.jsonl                         gb.core.llm's answer cache (exact offline reruns)
  s3_check/          <game>/rules.jsonl                      per rule: tier, per-level grades, bindings, guard, provenance
                     <game>_L<k>.book.json                   the composed book: members, priorities, exceptions
                     <game>_L<k>.status.npz                  per case: EXACT / PARTIAL / WRONG / UNKNOWN, cells right / wrong
  s4_carry/          <game>_L<k+1>.carry.json                bindings, flags, T0 / T1 / T2 with intervals
  s5_act/ (online)   events.jsonl                            every trigger, LLM call, promotion, demotion, prune, probe, imagined step
                     decisions.npz                           per action: Goose's choice, the guide's multiplier, the move taken
  s6_show/           index.html                              the report page and case viewer, one self-contained file
                     figures/*.png                           the same charts, for the written report
                     cases/<game>.json                       the flagged cases the viewer pages through
```

Online runs keep the existing run folder (`results/runs/<ts>/<game>/`: corpus, `run_config.json`, `run_end.json`, TensorBoard) and add a `glassbox/` folder inside it with the same layout.

### 4.2 Provenance and caching

1. Every artifact starts with a header: `{stage, stage_version, config_hash, inputs: {path: sha256}, created}`.
2. A stage's output key is `hash(stage_version, its own config section, its input hashes)`. If an output with that key exists, the stage is skipped.
3. So changing a guard-fitter knob reuses S1 and S2 from disk and reruns only S3, S4 and S6. Changing S1's text format changes S2's prompts; S2 then hits the LLM cache only for the prompts that didn't change.
4. `stage_version` is bumped by hand when what a stage's output *means* changes (not for refactors). A bump invalidates everything downstream.
5. Cross-game artifacts (H1's vocabulary, H3's catalog) are frozen and registered in `artifacts/registry.json` with hashes before any held-out use, exactly as v2 registers its results.

### 4.3 One command per stage

```bash
make gb-see     RUN=<name> GAMES=tu93,m0r0         # S1 only, CPU, about a minute per game
make gb-write   RUN=<name> GAMES=lp85 DRY=1         # render the prompts and token estimates, no LLM
make gb-write   RUN=<name> GAMES=lp85               # S2 against the server
make gb-check   RUN=<name> GAMES=m0r0               # S3 from cached candidates, CPU
make gb-carry   RUN=<name> GAMES=ft09               # S4, CPU
make gb-offline RUN=<name> TIER=dev                 # S1 -> S4 for a whole tier
make gb-replay  RUN=<an A0 run>                    # S5 against a recorded run (no game, no GPU)
make gb-report  RUN=<name> [COMPARE=<other run>]    # S6
make gb-case    RUN=<name> CASE=<id>                # re-run one case through S1-S4, printing every intermediate
```

All of them wrap `tools/gb_offline.py --stage <s>`; each stage's code is its own file in `custom_agents/gb/`. Each target is added to `experiments/glassbox/gb.mk` when its stage is built.

### 4.4 One config file

`experiments/glassbox/glassbox.toml`, with one section per stage and helper (the full file is Appendix C). Every run copies it into its own folder, and every gate run's config hash goes into the pre-registration, so "which settings produced this number?" always has one answer.

### 4.5 Why this design, and what it costs

| Pros | Cons |
|---|---|
| A change reruns only its own stage and the ones after it | about half a day of plumbing before any new science |
| Every number in a report traces to the exact files and code behind it | a few hundred MB of per-case facts and statuses per offline run (fine on the D: drive) |
| Offline stages re-test in seconds to minutes instead of a 9-hour run | a change of meaning needs a version bump and a rerun downstream |
| The viewer only reads artifacts, so it can never change a result | until S6 exists there are two places to look, which is why S6 v0 is built first (M0) |
| A teammate can consume one stage's output (say, S3's book) without running the rest; v2's interface (`noop_mask`, `probe_scores`, `goal_hints`, `predict`) stays the way out | |

---

## 5. The modules

Every module card has the same rows: **The problem it fixes · What it does · Files · How it works · Knobs · Test it alone · What it shows · Why · Pros and cons · Risks · Cut line · Effort.**

### 5.1 S1 SEE — objects, relations and object-level diffs (no LLM)

**The problem it fixes.** The LLM has to work out from pictures what moved and what blocked it, and when a rule fails we can't tell whether the model couldn't *see* the mechanism or couldn't *write* it. *(Code: `gb/s1_see.py`.)*

**What it does.** Turns each case (before board, action, after board, decoration mask) into: the objects on the board, what happened to each one, the relations around the objects that matter for this move, and whether that object-level description reproduces the after board exactly.

**Files.** In: `evidence/*.npz`. Out: `s1_see/*.facts.npz`, `*.facts.jsonl`, `*.roles.json`, `*.matrix.json`.

**How it works.**

1. **Objects.** 4-connected single-colour components of live, non-background cells (`gridtools.label_components`). Regions over 1,024 cells are kept and flagged `large`: they are walls and floors, and they matter as blockers. Each object has an id, colour, cells, bounding box, size, a shape hash (its cells relative to its box) and a centroid.
2. **Correspondence.** For each changed area (8-connected component of the change mask, the same areas `legacy/rulebook/wm/rules.py` boxes in its pictures), the objects touching it before and after are matched: same colour and shape somewhere else → *moved (dy, dx)*; same cells, new colour → *recoloured (c → c′)*; same colour, overlapping but different cells → *reshaped*; unmatched before → *vanished*; unmatched after → *appeared*. Ties go to the smallest displacement.
3. **Closure.** Apply the diff to the before board (move, recolour, erase to background, paint) and compare with the after board on live cells. *Exact closure* means the object description fully explains the move; otherwise S1 records the share of changed cells it explains. **This is the "perception coverage" number**: if it's low on a game, perception is the bottleneck there, not the LLM.

   *Refined when the skeleton was built (16 Oct), measured on CP1's 8 dev games before any Glassbox run.* As written, closure cannot fail: "appeared" and "reshaped" paint the after-screen's own objects, so every change rebuilds (it measured 100% on every game). S1 therefore reports three numbers (`gb/s1_see.py` has the details):
   - *closure*: the check above, kept as a sanity check on S1 itself;
   - *unit*: the share of changed cells rebuilt without free-form reshapes. Same-colour overlaps are split into grew (old cells kept), shrank (new cells were old) and reshaped (neither); a departing object is erased to the colour it left behind (small objects sit on large ones); and a floor that only changed because something crossed it is dropped;
   - ***explained***: closure, unit = 100%, and at most `compact_items` (8) items. This is perception coverage: the funnel's "explained by S1" and the failure taxonomy's *perception gap*.

   On the training levels: ft09, m0r0, tu93 and vc33 are 100% explained; dc22 89%, g50t 88%, tr87 61% (glyph patterns that cycle), cd82 30% (rotations). So on tu93 and m0r0, which got no trusted rule in CP1, perception is not what failed.

   *Steps 4–8 as built (16 Oct).* Relations are computed for each move's **subject** (the mover for a button, the clicked object for a click) in all four directions, and "ahead" of every object that moved. Feature bits are named by direction (`left_touch`, `right_ray<=4`, `up_colour=4`, ...); S3 maps the direction of a rule's own predicted move to "ahead". The mover is the colour with the most button moves; a tie goes to the colour with the fewest objects on the level's first screen. Movers found: dc22 green, g50t blue, m0r0 light blue, tu93 the dark-grey dot, tr87 white; none in ft09, vc33 (clicks) or cd82 (its shapes rotate rather than move). All 8 games take about 4 minutes, mostly tr87's 40,000 cases.
4. **Relations**, only for the objects involved in the change plus the clicked object, to keep the text short. Per direction (up, down, left, right): touching or not, the colour touched, ray distance to the first non-background cell and its colour, at the screen border or not. Also: aligned (same row or column band) with objects of the same colour, and inside (bounding box within a larger object's, such as a container). For a move with a displacement, the same relations are also given **ahead**, in the direction of the displacement: these are the features that explain blocked moves.
5. **Feature bits.** The relations become a fixed boolean vector per case (roughly 100–300 bits: `touching_ahead`, `ray_ahead<=step`, `border_ahead`, `ahead_colour==c` for each colour on the level, `clicked_colour==c`, `clicked_size<=k`, `inside_large`, …). S3's guard fitter works on these.
6. **Roles**, per level, from all its cases: the *mover* (the colour whose objects move under two or more buttons), *static* colours (never change), *click-changers* (colours whose clicks change something), *counter cells* (the bar in the decoration mask). They are exposed to rules as `api.roles`, a hint that `bind()` may read (S4).
7. **Exploration matrix**, per level: rows are (object type = colour + size bucket + shape hash, action family); cells count outcome classes (nothing, moved, recoloured, vanished, appeared, other). Its normalised entropy per row is OPINE-World's "ontology error" [R5]. S5's probes read it.
8. **Text.** A compact rendering per case, at most about 12 lines:

```
ACTION1: object A (colour 9 blue, 2x2, rows 12-13, cols 20-21) moved (-1, 0).
  Ahead of A (up): nothing touching; first non-background cell 3 rows up (colour 4, dark gray).
  A touches colour 4 on its left. 14 other objects unchanged. The object diff explains the whole change.
click at (row 30, col 40) on object B (colour 12 orange, 3x3): B recoloured 12 -> 9.
  B is inside object C (colour 5 black, 20x20). The object diff explains the whole change.
```

**Knobs.**

| Knob | Default | Changes |
|---|---|---|
| `connectivity` | 4 | how cells group into objects (8 merges diagonal neighbours) |
| `large_cells` | 1,024 | above this a region is a wall or floor, kept as a blocker |
| `relations_scope` | `changed+clicked` | `all` describes every object (debugging only; long) |
| `ray_max` | 64 | how far a ray looks |
| `text_lines` | 12 | cap on the facts text per case |
| `compact_items` | 8 | the most whole-object items a change S1 "explains" may have |
| `mover_min_buttons` / `mover_min_moves` | 2 / 10 | how much evidence makes a role hint |
| `matrix_size_buckets` | 1, 2–4, 5–16, 17–64, 65+ | how object types are binned |

**Test it alone.** `make gb-see TIER=dev` prints closure per game in about a minute on the CPU. Unit tests on synthetic boards cover: a block moves; a block is blocked; a recolour; a push of two blocks; an appear and a vanish; and a two-colour sprite that S1 splits into two objects (a known limit, documented by the test). A golden test pins the text format, because S2's prompt hash depends on it.

**What it shows.** Per game, closure as a stacked bar (exact / partial / none); objects per board; the exploration matrix as a small heatmap (object types × action families, shaded by entropy). In the case viewer, the facts text sits beside every case with matched objects outlined.

**Why.** P2. This is the overview's Option 1B, and our existing change text plus images already cover most of 1A. Option 1C (multi-colour objects by common motion) waits: closure will show whether, and on which games, it's needed.

**Pros and cons.**

| Pros | Cons |
|---|---|
| Deterministic, fast, testable on its own | Single-colour objects split multi-colour sprites (closure shows where it matters) |
| Feeds three consumers: S2 (relations in text), S3 (feature bits), S5 (curiosity targets) | Adds prompt text (capped; facts are added, nothing is removed) |
| Closure measures perception independently of the LLM | A wrong correspondence could mislead the model; the exact changed-area text stays beside it as ground truth |
| A person can read the facts and ask "could I find the rule from this?" — the overview's best test | Relations are hand-chosen; a missing relation means a guard that can't be learned |

**Risks.**

| Risk | Mitigation |
|---|---|
| Hand-made inputs hurt the model, as the Milestone #1 winner found with tools [R3] | G1 reports an ablation without the facts text; if it's worse, facts go to S3 and S5 only |
| Longer prompts raise overruns | the 12-line cap; `rules2.fit` drops examples before the prompt passes 11,500 tokens; tokens are reported per arm |
| Information in animation frames is lost (Goose keeps only the last frame of each action; Kepler found task-relevant information in intermediate frames [R6]) | S1 logs how many frames each action returned; acted on only if closure is low on a game with animations |

**Cut line.** Keep objects, correspondence, closure and the ahead features. Drop first: the entropy column (keep raw counts), role hints, multi-colour grouping.

**Effort.** 1.5 days.

### 5.2 S2 WRITE — the LLM writes micro-rules

**The problem it fixes.** In CP1 one rule often tried to explain several mechanisms at once (a move, a blocked move, a bar), and 44% of answers ran out of room before finishing their code. *(Code: `gb/s2_write.py`.)*

**What it does.** Asks the local 27B for candidate rules, one action group at a time, under a slightly extended v2 contract and with H1's primitives available.

**Files.** In: evidence, S1 facts, the H1 card, and (for refinement and exception prompts) S3's `rules.jsonl`. Out: `answers.jsonl`, `candidates.jsonl`, `llm_cache.jsonl`.

**The rule contract, v3** (backward compatible: a v2 rule is a v3 rule with `KIND = "effect"`, `PRIORITY = 0` and no primitives):

```python
RULE = "ACTION1 moves the mover up by its step"
KIND = "effect"            # optional: "effect" (default), "exception", "noop", "counter"
PRIORITY = 0               # optional: 0 (default); exceptions use 1
PARAMS = {"mover": Colour(), "step": Int(1, 4)}

def bind(board0, api):     # optional; may read api.roles, S1's role hints
    return {"mover": api.roles.get("mover"), "step": 1}

def applies(board, act, api, p):
    return act.action == 1 and (board == p["mover"]).any()

def predict(board, act, api, p):
    a = find_object(board, api, p["mover"])          # H1
    return translate(board, api, a, -p["step"], 0)   # H1: returns (next_board, claimed)
```

**Prompt types** (each for one action group):

| Prompt | Content | When |
|---|---|---|
| First round | v2's content (the level's first board; the ticker line; group statistics; up to 6 moves as before/after pictures with the exact changed-area text) **plus** S1's facts under each move, the H1 card and the v3 contract. Instruction: *one rule for one mechanism, the commonest effect; other effects (bars, blocked moves, side effects) get their own rules.* | first calls for a group |
| **Exception** (new) | a rule that is right on most of its moves, plus up to 6 moves where it is wrong, each with S1's facts (the ahead relations first). Asks for a `KIND = "exception"`, `PRIORITY = 1` rule that applies exactly to moves like these. | only when S3's guard fitter couldn't fix the rule by itself |
| Residual (v2) | the trusted rules' one-liners and moves whose changed cells are still unclaimed, only those boxed | a group has a trusted rule but unexplained cells |
| Two-level (v2) | moves from both levels, the rule, how its re-binding went | after a level-up, when re-binding fails |
| De-literal (v2) | a trusted rule the lint flags | lint warnings on a trusted rule |

**Call policy, offline** (G1 uses CP1's budget so the comparison is fair):

1. 4 first-round candidates per group.
2. Up to 8 more calls, chosen by v2's bandit (REx [R29]) on claimed-cell exactness, with one change: **before a call is spent on a near-miss (≥ 95% claimed-exact), S3's guard fitter runs on it (no LLM).** If the fitter makes it exact, no call is spent. If not, that rule's next call is an exception prompt instead of a rewrite.
3. Once a group has a trusted rule with a clean lint, its remaining calls go to residual prompts while at least 10 of its cases still have unclaimed changed cells (as in CP1).

Online, H2 decides when to call and how much (§5.8).

**Thinking and length.** Offline (G1): thinking on, 20,480-token answers, one code-only retry and one repair, exactly CP1's settings. Online: 12,288-token answers with the code-only retry, the setting v2 measured on 208 answers (§1.3). The overview's two-turn split is kept only as an optional ablation arm.

**Knobs.**

| Knob | Default | Changes |
|---|---|---|
| `k_first` / `calls_per_group` | 4 / 8 | offline budget per group (CP1's) |
| `examples` | 6 | recorded moves shown in a first-round prompt |
| `facts` / `vocab` / `exceptions` | on / on / on | the three new inputs; each can be switched off for an ablation |
| `answer_tokens` | 20,480 offline, 12,288 online | the answer cap |
| `thinking` | on | Qwen's thinking mode |
| sampling | Qwen's defaults, as in `legacy/rulebook/wm/rules.py` | temperature, top_p, top_k |

**Test it alone.** `make gb-write DRY=1` renders every prompt to text and PNG files and prints token estimates, with no server. Mock-LLM tests go through `gb.core.llm.ChatClient(mock=...)`. A golden hash per prompt type makes every prompt change deliberate. `--from-cache` replays a whole run without the GPU.

**What it shows.** Answers; the share that ran, ran out of room, or failed the contract; tokens and seconds per answer; candidates by `KIND`; primitives used per candidate (counted from its syntax tree). In the viewer, a candidate's code sits beside the cases it was graded on.

**Why.** P2, P3, P9; the overview's 2B adapted to our action groups; CP0's and CP1's overruns and narrowing.

**Pros and cons.**

| Pros | Cons |
|---|---|
| Same budget and settings as CP1, so G1 is a clean comparison | More prompt types to maintain |
| One mechanism per rule means shorter answers | The H1 card and facts add roughly 1.5–2.5k prompt tokens (the cap still holds: `rules2.fit` drops examples first) |
| An exception prompt turns "fix your whole rule" into "explain these six moves" | Exception rules can fit the six shown moves and nothing else; the checker grades them on every case |
| Everything is cached, so offline reruns are exact | |

**Risks.**

| Risk | Mitigation |
|---|---|
| The model ignores the primitives | usage is counted; G1's ablation without H1 shows whether they help |
| An exception hides a wrong default | the default, the exception and their composite are each graded on every case |
| Prompts pass the server's limits | `rules2.fit` (≤ 10 pictures, ≤ 11,500 tokens); facts capped at 12 lines per move |

**Cut line.** Keep: first round with facts and H1; residual prompts; the bandit. Drop first: exception prompts (the guard fitter's automatic exceptions remain), then two-level prompts.

**Effort.** 1 day; the prompt builders copy their picture and text helpers from `legacy/rulebook/wm/rules.py` and `rules2.py`.

### 5.3 S3 CHECK — replay, guards, priorities and trust tiers (no LLM)

**The problem it fixes.** Near-miss rules (90–99.8% right) only became exact by covering less, and one trust bar decided everything a rule was allowed to do. *(Code: `gb/s3_check.py`, `gb/s3_guards.py`.)*

**What it does.** Grades every candidate on every recorded case, tries to turn near-misses into exact rules by fitting a guard, composes each group's rules into a book with priorities, and gives every rule a tier that fixes what it is allowed to do.

**Files.** In: evidence, `candidates.jsonl`, S1's feature bits, H1. Out: `rules.jsonl`, `<game>_L<k>.book.json`, `<game>_L<k>.status.npz`.

**How it works.**

1. **Grade (reused).** Each candidate runs in a spawned child process with restricted builtins and H1's primitives injected (`gb.core.sandbox.compile_functions(..., extra=VOCAB)`). Its PARAMS are fitted by `gb/core/bind.search` (every combination up to 4,096, successive halving on 10, then 50, then all cases, under a time budget). Per case: does it apply, are its claimed cells exact, how many changed cells it gets right and how many changes it invents. Per rule: claimed exactness, gain, and v2's admission bar (≥ 20 moves, ≥ 95% claimed-exact, gain > 0, ≥ 20 changed cells right, ≤ 5 ms per move).
2. **Guard fitter (new).** For an admitted rule that isn't exact:
   1. split the cases it applies to into right (R) and wrong (W);
   2. take S1's feature bits for those cases, with the *ahead* features aligned to the rule's own predicted displacement;
   3. search single features, then pairs joined by AND, for a guard *g* that is true on every W case and false on every R case, fitted on 70% of the cases and accepted only if it also holds on the other 30%;
   4. prefer the simplest guard: one feature over two, geometry (touching, ray, border) over colour. A colour in a guard becomes a PARAMS slot, so the guard re-binds on the next level like everything else;
   5. emit two new candidates: the **narrowed rule** (`applies ∧ ¬g`), and, when the W cases' claimed cells did not change at all (the typical blocked move), an **automatic exception** (`applies ∧ g` → "these cells stay as they are", `PRIORITY = 1`);
   6. both go back through step 1 like any candidate. A fitted guard is only a hypothesis until replay says otherwise.

   *Example:* a movement rule right on 96% of its moves, wrong exactly where something sits in front of the mover. The fitter finds `touching_ahead` and produces "ACTION1 moves the mover up unless it's touching something above" plus "if it is, nothing moves". Neither needs an LLM call.

   *As built, 16 Oct* (`gb/s3_guards.py`, `make gb-guards`; where it differs from the text above): (a) directions are the screen's, not re-aligned to the rule's displacement: a rule belongs to one action group, so a button rule's direction is fixed, and re-aligning would need `predict()` inside the guard; (b) the hold-out is drawn from W and R separately (W first, one `random.Random(guard_seed)`, the 30% rounded half up), so it always holds wrong cases; (c) the mover and a guard's colours use the rule's own `Colour()` slot when it is bound to that colour, else a new slot, because a separate mover slot re-bound on a 300-move fit split that never shows the guard firing can bind to any colour; (d) an exception claims no changed cell, so v2's admission bar (gain > 0) never admits it: it is reported against v1's known-no-op bar (exact on ≥ 20 moves, no conflicting case) until the tiers exist; (e) on the training level the new rules are replayed with the original's binding plus the new slots' values (no search); for T1 they are re-bound on the fit split by `bind.search`, as CP1 re-bound its rules. Tested on synthetic games only; its first run on CP1's candidates is G0.
3. **Compose with priorities (new).** Up to 4 rules per action group (v2's cap), offered best first. On each case: a cell claimed by one rule, or by several that agree, takes that value; where a higher-priority rule applies, its claims win over lower-priority rules on the cells it claims; equal-priority disagreement is UNKNOWN and both rules are flagged, as in v2. Each case is EXACT, PARTIAL, WRONG or UNKNOWN as in `gb/core/book.py`. With no priorities in the book this is exactly `book.compose`, which is a regression test.
4. **Trust tiers (new).** Each tier has fixed uses. The thresholds count *distinct* applicable cases, because repeating the same screen and action adds no information; the "95% bound" is the largest per-case error rate consistent with zero failures, 1 − 0.05^(1/n) [R28].

   | Tier | Bar | 95% bound on the error rate | Allowed to | Not allowed to |
   |---|---|---|---|---|
   | **Hypothesis** | admitted (v2's bar) | — | reorder: raise probes, break ties, appear in the case viewer | suppress anything |
   | **Trusted** | 100% claimed-exact on every applicable case of the level, no conflicting cases, ≥ 20 distinct cases | ≤ 14% | soft-suppress (×α) and aim probes | change the map's routing; feed IMAGINE |
   | **Axiom** | trusted on ≥ 2 levels with each level's own binding, or ≥ 60 distinct cases over ≥ 2 attempts of one level | ≤ 4.9% | mark map actions as tried; feed IMAGINE and contact goals | — |

   - **Demotion.** One online contradiction drops a rule to hypothesis at once and logs the case; three contradictions in one group make H2 consider a repair.
   - **Composites.** A default and its exception are each tiered; a case they compose is used at the lower of the two tiers.
   - **For comparison:** the overview's thresholds (5 clean passes before soft pruning, 15 before hard pruning) allow error rates up to 45% and 18% at the same confidence.
5. **Metrics.** v2's (claimed-cell exactness, cell coverage, case coverage, wrong) plus guard rescues, exceptions added, tier counts, and composite coverage per group.

**Knobs.**

| Knob | Default | Changes |
|---|---|---|
| `guard_max_literals` | 2 | 1 = single features only |
| `guard_holdout` | 0.30 | share of cases a guard must also be right on |
| `guard_min_wrong` | 3 | fewer wrong cases than this and no guard is fitted (too easy to fit by chance) |
| `guard_colour_features` | on, as PARAMS slots | off = geometry-only guards |
| `auto_exception` | on | off = the fitter only narrows |
| `priorities` | on | off = v2's composition exactly |
| `trusted_min_cases` / `axiom_min_cases` / `axiom_min_levels` | 20 / 60 / 2 | the tier bars |
| `max_rules_per_group` | 4 | v2's cap |

**Test it alone.** `make gb-check` re-grades cached candidates on the CPU in minutes. Unit tests: a synthetic default with a blocked-move exception; a guard that only fits by chance is rejected by the hold-out; priority composition reduces to `book.compose` with no priorities. **Regression: with H1, guards and priorities switched off, CP1's numbers reproduce exactly from its cache.**

**What it shows.** Tier counts per game (stacked bar); guard rescues (each rescued rule's exactness before and after); composite coverage per group; in the viewer, WRONG and NEAR cases next to the guard that fixed them, and GUARD-FIXED cases.

**Why.** P4 and P5; CP0's narrowing; the overview's 4B (with stricter, explainable thresholds) and its 2B priority idea.

**Pros and cons.**

| Pros | Cons |
|---|---|
| Near-misses are rescued in seconds, without the LLM | Guards can fit by chance when W is small (hold-out, minimum of 3, simplest first) |
| Exceptions keep a rule's coverage instead of narrowing it away | The feature list limits what can be learned: no relation, no guard |
| A lucky rule can never prune: tiers fix what each level of evidence may do | Priority adds one more way to be wrong (graded as a composite; equal-priority clashes stay UNKNOWN) |
| Deterministic, cheap, and regression-tested against CP1 | Distinct cases within a level are correlated, so the bounds are optimistic; the report says so |

**Risks.**

| Risk | Mitigation |
|---|---|
| A guard keys on a coincidental colour | geometry first; colour guards become PARAMS slots and must survive re-binding on the next level |
| Hidden state (g50t's 93 conflict keys, ls20's 71) can't be guarded by what's on the screen | conflicts stay excluded from trust; per-move features (moves since the attempt started, bar fill) are an option behind the cut line |
| Composites multiply the search | at most 4 rules per group and 1 exception per default |

**Cut line.** Keep grading, single-feature guards and tiers. Drop first: two-feature guards, priority composition (automatic exceptions then only narrow), per-move features.

**Effort.** 2 days: guard fitter 1, priority worker 0.5, tiers 0.5.

### 5.4 S4 CARRY — re-binding on each new level (no LLM)

**The problem it fixes.** Rules have to be re-fitted on every new level (v2 solved this: 0.0% wrong at T1), but early in a new level there can be too little evidence to re-fit on (vc33). *(Code: `gb/s4_carry.py`.)*

**What it does.** On a new level, re-fits every carried rule's PARAMS without the LLM, keeps only the rules that stay exact, and carries strict no-ops by colour.

**Files.** In: the previous level's book and rules; the new level's evidence (offline: the fit split; online: the moves so far); S1's role hints. Out: `<game>_L<k+1>.carry.json` (bindings, flags, and offline T0, T1, T2).

**How it works.**

1. **Wait for evidence.** Offline (G1) uses CP1's fit split, the transfer level's first 300 moves, so the two runs are comparable. Online, a rule waits until its action family has ≥ 10 distinct changing cases on the new level, or 1,000 moves, whichever comes first: this is the vc33 fix. Until then it is suspended on the new level (no suppression), except for strict carried no-ops.
2. **Re-bind (reused, `gb/core/bind.search`).** `bind()`'s guess first (which may now read `api.roles`), then the previous level's binding, then everything else; successive halving; only exact bindings survive. Several exact bindings are competing hypotheses, which S5 probes.
3. **Trust across levels (reused, `book.trust`).** A rule stays trusted only if it is exact on every level seen, each with its own binding. Trusted on two levels makes it an axiom.
4. **Strict carried no-ops (LLM-free, v2's C2-free rule).** A clicked colour carries as a no-op only if every click on it on the previous level changed nothing, over at least 20 clicks. It's dropped at its first contradiction. Where colours change between levels, the carry goes through role hints.
5. **Repair.** If a trusted or axiom rule finds no exact binding, H2 may spend one two-level call (S2).
6. **Offline scoring (reused).** T0 (untouched), T1 (re-bound), T2 (after one repair), per move on the score split, beside "nothing" and "memory", with the registered interval (`gb/core/metrics.gate_interval`).

**Knobs.**

| Knob | Default | Changes |
|---|---|---|
| `fit_moves_offline` | 300 | CP1's fit split |
| `online_min_cases` / `online_max_wait` | 10 / 1,000 moves | when a carried rule is re-bound online |
| `noop_min_clicks` | 20 | strictness of carried no-ops |
| `roles_in_bind` | on | off = `api.roles` is an empty dict (so `bind()` code that reads it still runs) |
| `repair_calls` | 1 per group per level | |

**Test it alone.** `make gb-carry` reproduces CP1's T1 exactly with role hints off (regression test). Unit tests cover the online waiting rule and strict no-ops.

**What it shows.** Per game, T0 / T1 / T2 against "nothing" and "memory" with intervals; each binding before and after ("target 9 → 12"); flags (ambiguous, failed, untested).

**Why.** P10; CP1's result; vc33's thin fit window.

**Pros and cons.**

| Pros | Cons |
|---|---|
| No LLM, and already shown safe (0.0% wrong at T1) | Can't fix a mechanism that really changes between levels (a repair call is needed) |
| Role hints shrink the binding search | The online wait delays carried rules on short levels |
| The online wait fixes thin evidence | Ambiguous bindings need probing online |

**Risks.**

| Risk | Mitigation |
|---|---|
| A role hint misleads `bind()` | the hint is only tried first; the search still has to confirm it |
| The wait never ends on a slow level | capped at 1,000 moves |

**Cut line.** Keep re-binding, every-level trust and strict no-ops. Drop first: role hints in `bind()`, the online waiting rule (fall back to 300 moves).

**Effort.** 0.5 day.

### 5.5 S5 ACT — how the rule book steers Goose (online)

**The problem it fixes.** No rule has ever been used online: Goose still spends moves on actions the rules know do nothing, and never aims at what the rules can't yet explain. *(Code: `gb/s5_act.py`.)*

**What it does.** Turns the current book into four bounded, logged changes to what Goose does: **prune**, **probe**, **imagine** and **goals**. Goose still samples every move and still trains exactly as before; the guide reweights Goose's distribution, and replaces the sampled move only on counted, capped probe and walk steps.

**Files.** In (live): the book (S3, S4), S1's functions, Goose's action distribution, the return map. Out: `s5_act/events.jsonl`, `decisions.npz`.

**Interface** (v2 §14, kept so teammates' modules can plug into the same hook): `noop_mask(board)` → per-action multipliers; `probe_scores(board)` → per-action bonuses; `goal_hints()` → colours; `predict(board, act)` → (next board, claimed cells). The hook in `custom_agents/action.py` sits behind `EVAL_GB=1`, every hook line ends in `# [gb]` (removable with `sed -i '/\[gb\]/d'`, like `[return-map]`), and the map extension is a subclass, `GbMap(ReturnMap)`, so `return_map.py` is never edited.

**How it works.**

1. **PRUNE.**
   - A *trusted* no-op on (screen, action): Goose's probability × α (α = 0.1, never zero, so a contradiction can still show up).
   - An *axiom* no-op: also counted as already tried when `GbMap` looks for untried actions and walk targets, so the map never walks across a level to press a button or click a colour the book knows does nothing (v2's 14 Oct addition).
   - The first contradiction demotes the rule (S3) and is logged.
2. **PROBE** (active falsification, bounded).
   - Targets: rows of S1's exploration matrix that were never tried or have mixed outcomes (OPINE-World's ontology error [R5]), and actions on which hypothesis-tier rules or competing bindings disagree.
   - Effect: × (1 + β), β = 2. At the start of a level, up to 30 deliberate probe moves test the carried rules, one applicable case per rule.
   - Caps: once boosted actions make up 5% of a level's moves, probing switches off for that level.
   - Cost: at 100k actions per game, 30 probe moves are 0.03% of the budget, so the overview's objection (experiments cost RHAE) doesn't bite here.
3. **IMAGINE** (built in M3, only if G1/G2 show whole-screen axiom coverage on at least one dev game; §7.3).
   - `GbMap` adds **imagined edges**: for the current screen and each action never tried there, if axiom rules jointly claim the whole live board, predict the next screen and its map key.
   - A key the map has never seen is an **imagined frontier**, scored S = w1·(objects changed or vanished) + w2·(mover at a position new this level) + w3·(goal progress) − w4·(already seen). This is the overview's lookahead score with a goal term added. Defaults: w1 = w2 = w4 = 1, w3 = 2 (w3 counts only when a goal hint or an accepted `progress()` exists).
   - Chains go up to depth 4 on predicted boards, expanding a state only if it makes some object feature true for the first time (IW(1)-style novelty pruning [R25], as EMPA uses [R12]).
   - At a stall, the map's search also accepts imagined frontiers. Every imagined step is checked against the real screen when walked; a mismatch is a counterexample: the rule is demoted, the walk aborts and Goose resumes.
   - Memory comes first (P6): an action already tried on a screen uses the map's real edge, never a prediction.
4. **GOALS.**
   - **Goal hints** (LLM-free; v2's design, after BDR-Pro): at each level-up, compare the board before the winning move with the level's first board; the 2 colours that vanished or shrank most become hints. On the next level, clicks on hint-coloured objects × (1 + γ), γ = 1. A hint is dropped after 2,000 moves with no hint-related change.
   - **Contact goals** (M3, only if some dev game has a trusted mover rule): pick an object type the mover has never touched (EMPA's theory-based curiosity [R12]); search over the mover's predicted positions with the movement rule and its blocking guard (at most 30 steps); walk the path with step checks. This is the overview's 5C sub-goal planning, cut down to what the map can verify step by step.
   - **Progress heuristic** (optional, cut first): an LLM-written `progress(board, p)` is accepted only if it rises on at least 60% of the steps of the won level's winning attempt (v1's hindsight check). It is used only as w3.
5. **Bounds.** Every override (probe move, imagined walk, contact walk) is counted. Caps: 10,000 overridden moves per 100k-action run (v1's executor cap) and a per-level cap; if a level's overrides produce no new screen for 500 moves, overrides switch off for that level.

**Knobs.**

| Knob | Default | Changes |
|---|---|---|
| `alpha` / `beta` / `gamma` | 0.1 / 2 / 1 | strength of prune, probe and hint weights |
| `probe_share` / `probe_moves` | 5% / 30 | probe caps per level |
| `w1`–`w4` | 1 / 1 / 2 / 1 | IMAGINE's scoring |
| `imagine_depth` / `iw_prune` | 4 / on | how far, and how bushy, imagined chains are |
| `contact_max_steps` | 30 | longest contact walk |
| `override_cap_run` / `override_stall` | 10,000 / 500 | safety caps |
| `prune`, `probe`, `imagine`, `contact`, `hints`, `progress` | on, on, off*, off*, on, off | each component separately; *on only after its M3 build and the dev check |

**Test it alone.**

- **Replay mode:** `make gb-replay RUN=<an A0 run>` runs S5 against a recorded run's moves (no game, no GPU) and counts what it *would* have pruned, boosted or imagined. This is the offline counterfactual (§6.2: avoidable waste and masking risk).
- Unit tests for `GbMap`: an imagined edge is added, verified, and rejected on a mismatch.
- `tools/cpu_check.py` with `EVAL_GB` unset must match the pre-change commit move for move, for both `goose` and `mb_gated_att`.

**What it shows.** A timeline per run (level-ups, LLM calls, promotions, demotions, prune and probe rates, imagined walks and how they ended); avoidable waste and masking risk per game; in the viewer, DEMOTED, PRUNED-BUT-CHANGED and IMAGINED-MISMATCH cases.

**Why.** P6, P7, P8; the overview's 4B (soft and hard pruning), 4C (falsification), 5A (novelty lookahead) and 5C (sub-goals), each cut down to something the map can check; v2's CP2 design with its 14 Oct additions.

**Pros and cons.**

| Pros | Cons |
|---|---|
| Uses imperfect rules safely: soft weights; hard pruning only for axioms; every imagined step checked | Expected gains are modest where rules are partial |
| Extends the map, which is already proven, instead of building a planner | IMAGINE and contact goals need whole-screen axioms or trusted mover rules, which may exist on few games |
| Cheap at run time; each component switches off on its own for ablations | Soft weights slow discovery if a new level revives a colour that used to do nothing |
| Probing is nearly free at our budget | More knobs (held at fixed defaults; anything tuned is tuned on dev games and labelled) |

**Risks.**

| Risk | Mitigation |
|---|---|
| A wrongly carried no-op hides a new mechanic | α > 0; demotion at the first contradiction; strict carrying |
| Probes waste moves | the 5% and 30-move caps |
| Imagined walks drift on hidden state (the map already saw drift on dc22 and g50t about 12 steps into long walks) | per-step checks; depth ≤ 4; abort on the first mismatch |
| LLM pauses stretch runs | H2's budget |

**Cut line.** Keep prune, goal hints and disagreement probes. Drop first: the progress heuristic, contact goals, IMAGINE, matrix probes.

**Effort.** 2 days (prune, probe, hints, `GbMap`) in M2; 2 days IMAGINE and 1.5 days contact goals in M3.

### 5.6 S6 SHOW — the report page and the case viewer

**The problem it fixes.** Our numbers are spread over many files, and nothing shows one move's prediction next to what really happened, so it is hard to see where and why a game breaks. *(Code: `gb/s6_show.py`.)*

**What it does.** Builds one self-contained HTML page per run, plus PNG figures for the written report. It only reads artifacts.

**Files.** In: the whole run folder. Out: `s6_show/index.html`, `figures/*.png`, `cases/*.json`.

**The page, top to bottom.**

1. **Header.** Run name, date, git commit, config hash, model, LLM budget used, wall time.
2. **Verdict box** (gate runs only). Each registered criterion, its number, pass or fail.
3. **The funnel**, one row per game: changing cases → explained by S1 (closure) → in prompted groups → covered by an admitted rule → trusted → axiom → right on the next level (T1) → used online (pruned, probed, imagined) → levels against A0. This is the single most useful figure, because it shows where each game breaks.
4. **Stage panels** S1–S5, three or four numbers each per game, with a small bar per game (definitions in §6.1).
5. **Outcome** (online runs). Levels per game and seed against A0, as dots with paired lines and every seed shown; levels against actions on a log axis (from `analyze_curves.py`); actions-to-level-k with "k of n seeds reached".
6. **Timeline** (online runs). Actions on the x axis; rows for level-ups, LLM calls (width = duration), promotions, demotions, prune and probe rates, imagined walks.
7. **Case viewer.** Filters for game, level, group, rule and flag. Each case shows four panels:

   ```
   ┌──────────┐ ┌──────────────┐ ┌──────────┐ ┌──────────────────────────┐
   │  BEFORE  │ │  PREDICTED   │ │  AFTER   │ │  DIFF                    │
   │          │ │ claimed cells│ │ (real)   │ │ ■ claimed, right         │
   │          │ │ outlined;    │ │          │ │ ✕ claimed, wrong         │
   │          │ │ the rest dim │ │          │ │ ▨ changed, unclaimed     │
   └──────────┘ └──────────────┘ └──────────┘ └──────────────────────────┘
   facts (S1) · rule code and binding · tier history · [copy: make gb-case CASE=…]
   ```

   Keyboard ← → pages through cases. Flags: WRONG, NEAR (at most 3 claimed cells wrong), UNCLAIMED, CONFLICT, GUARD-FIXED, DEMOTED, PRUNED-BUT-CHANGED, IMAGINED-MISMATCH, PROBE, LEVEL-UP.
8. **Compare mode.** `make gb-report RUN=a COMPARE=b` puts two runs' funnels and panels side by side with their differences: G1 against CP1, GB against GB-free, or any ablation.

**How it's built.** Boards are drawn on a canvas from the 64×64 arrays, in the game's own palette (`PALETTE_HEX`, copied from `legacy/rulebook/wm/rules.py`), so the viewer looks like the game. No network and no external libraries (inline JavaScript and SVG), so the page opens offline straight from the run folder. With 8 games × up to 50 cases per flag, a page stays under about 20 MB. The PNGs come from matplotlib with the same numbers, following the colour rules already used by `docs/reports/make_options_chart.py` (colour-blind-checked, every bar labelled with its value). Marks in the DIFF panel differ by shape as well as colour.

**Statistics on the page** (rliable's advice for few runs [R23]): every run is shown; intervals use the registered resampling; the probability of improvement over game-seed pairs is reported beside paired wins and losses; a median never appears alone.

**Knobs.** Cases per flag (50); which flags; PNG size and DPI.

**Test it alone.** It builds from any run folder in under a minute, including CP1's registered output (imported by `tools/gb_offline.py --import-cp1`, which re-runs CP1's books on its cases on the CPU). A snapshot test runs on a tiny fixture.

**What it shows.** Everything above; it is the "show" stage.

**Why.** P1 and P11; the overview's diagnostics; your choice of a report page plus a case viewer.

**Pros and cons.**

| Pros | Cons |
|---|---|
| One page answers "where does it break?" for every game | About 2.5 days of work (v0 1.5, v1 1) |
| Failures become pictures you can reason about, and a case id reproduces any of them | Page size grows with flagged cases (capped) |
| The written report's figures come from the same numbers, with no hand copying | One more consumer of the artifact schemas (it reads stage headers and refuses mismatched versions) |
| Compare mode makes ablations readable | |

**Risks.**

| Risk | Mitigation |
|---|---|
| The viewer becomes a time sink | v0 is only the funnel and the case viewer; polish waits until after G1 |
| A chart misleads | every chart carries its n and its run; numbers come only from artifacts |

**Cut line.** Keep the funnel, the case viewer and PNG export. Drop first: the timeline, compare mode, heatmaps.

**Effort.** 1.5 days for v0 (M0), 1 day for v1 with online views (M2).

### 5.7 H1 VOCAB — the tested primitive library (hand-written, frozen)

**The problem it fixes.** Every rule is raw numpy written from scratch, with the same boundary bugs again and again, and long code that runs the model out of room. *(Code: `gb/h1_vocab.py`.)*

**What it does.** Gives rules a small vocabulary of tested grid operations, injected into the sandbox namespace beside `np`. It is also the single implementation of S1's relation features, so the facts the LLM reads and the guards S3 fits are computed by the same code the rules call.

**Contents, version 1** (at most 16 functions and 1,500 tokens of signatures and one-line docs, the cap v2 set for CP3):

| Primitive | Returns | Typical use |
|---|---|---|
| `objects(board, api, colour=None)` | list of objects (colour, cells, mask, box, size) | find movers and targets |
| `find_object(board, api, colour)` | the largest object of that colour, or None | single-agent games |
| `object_at(board, api, rc)` | the object under a click | click rules |
| `ray(board, api, rc, dy, dx)` | (distance, colour) of the first non-background cell | walls, lines of sight |
| `is_blocked(board, api, obj, dy, dx, blockers=None)` | True if the shifted object would land on a non-background cell, a blocker colour, or off the screen | movement guards |
| `touching(board, api, a, b)` | bool | contact rules |
| `features(board, api, obj, dy, dx)` | S1's relation bits as a dict | generated guards (shared with S1) |
| `translate(board, api, obj, dy, dx)` | (next board, claimed) | move by a step |
| `slide(board, api, obj, dy, dx, blockers=None)` | (next board, claimed) | move until blocked |
| `push(board, api, obj, dy, dx, pushable, blockers=None)` | (next board, claimed) | Sokoban-style chains |
| `recolour(board, api, cells, colour)` | (next board, claimed) | click-recolour, toggles (ft09) |
| `cycle(board, api, cells, colours)` | (next board, claimed) | colour or glyph cycles (tr87) |
| `swap(board, api, cells_a, cells_b)` | (next board, claimed) | swaps with a neighbour (dc22) |
| `rotate(board, api, cells, centre, k)` | (next board, claimed) | ring and shape rotations (lp85, cd82) |
| `fill(board, api, rc, colour)` | (next board, claimed) | flood fill, paint |
| `unchanged(board, cells)` | (board, cells) | no-op and exception claims |

**Rules every primitive follows.** Pure numpy, no state, no imports; at most 0.5 ms on a 64×64 board; a docstring with one example; the cells it claims are documented (`translate` claims the old and new cells); it never raises on a missing object (it returns the board unchanged with an empty claim); unit tests on synthetic boards, including the screen border, a blocked move and an empty board.

**Frozen and registered** as `glassbox_vocab_v1` in `artifacts/registry.json` before G1. A change after G1 is version 2 with its own registration, so every result names the vocabulary it used.

**Measured.** The share of candidates and of trusted rules that call at least one primitive, and which ones; tokens per answer and the overrun rate with and without H1 (G1's ablation).

**Why.** P3: a DSL let a small model write useful ARC programs [R18]; documented libraries get used more [R31]; learned abstractions cut tokens [R13]. Against it: the Milestone #1 winner found hand-crafted tools hurt its 27B [R3], and learned libraries are often barely reused [R19]. That is why H1 is small, optional, ablated and counted. The list itself comes from core-knowledge operations (objects, basic geometry, basic physics [R1]) and v2's CP3 candidate list, not from any one game's answer.

**Pros and cons.**

| Pros | Cons |
|---|---|
| Shorter code and less thinking per rule | Up-front time |
| Fewer off-by-one and boundary bugs (each primitive is tested once) | A primitive whose meaning doesn't match a game (push rules differ) can lead the model astray; the checker catches it but yield drops |
| One tested implementation of relations, shared by S1, guards and rules | The model may ignore or misuse the primitives |
| Claimed-cell semantics come built in | It is a human prior, not a learned one, and the report must say so |

**Risks.**

| Risk | Mitigation |
|---|---|
| Tools hurt the model [R3] | optional, documented, ablated in G1 |
| Overfitting to the dev games' mechanics | generic operations only; H3 is where game-derived knowledge goes, under held-out testing |
| Docstrings bloat prompts | the 1,500-token cap, measured with the model's tokenizer |

**Cut line.** Keep 10: `objects`, `find_object`, `object_at`, `ray`, `is_blocked`, `translate`, `slide`, `recolour`, `swap`, `unchanged`. Drop first: `push`, `rotate`, `cycle`, `fill`, `features`.

**Effort.** 1.5 days.

### 5.8 H2 SCHEDULER — when the LLM runs, and how much it may spend (online)

**The problem it fixes.** An LLM answer takes 1–2 minutes; calls must come at useful moments, within a fixed budget, without breaking move-for-move reproducibility. *(Code: `gb/h2_schedule.py`.)*

**What it does.** Decides when the online agent calls the LLM, for what, and within what budget, while keeping runs reproducible.

**Triggers.**

| Trigger | Fires when | What happens | LLM? |
|---|---|---|---|
| Warm-up | a level has ≥ 2,000 moves and a changing group has no rule | first-round calls for the most frequent changing groups | yes |
| Level-up | the level counter rises | goal hints; carry; re-binding after S4's wait; probes for unresolved bindings | no |
| Surprise | a trusted or axiom rule is contradicted | demote at once; on the 3rd contradiction in a group, one repair call (exception first, then refinement) | on the 3rd |
| Stall | the map's stall signal fires and the group's cell coverage is below 80% | one residual call for the least-explained group | yes |
| Re-bind failed | a carried trusted or axiom rule has no exact binding after the wait | one two-level call | yes |

**Budget per run** (v2's measured fit beside Goose, §5.4 of `rulebook-v2.md`): 16 requests; k = 2 answers per request, 48 completions including code-only retries; 400,000 generated tokens; 12,288-token answers. When it runs out, no more calls are made and the book keeps working.

**Reproducibility.** Calls are synchronous (Goose waits). Each request has a fixed seed. Goose's own random stream is untouched. Each run writes its own answer cache, which no other scored run ever reads.

**GPU.** One Goose run at a time beside the server (v1 measured about 6 GB spare beside one run). Close GPU-heavy Windows apps during sweeps. If the KV cache is short, use vLLM's sleep mode between calls (it can free "up to 90%+" of GPU memory; level 1 moves the weights to CPU RAM) [R26], measured first: wake time × 16 calls per run.

**Deliberately not used.**

- *Asynchronous System 1 / System 2* (the overview's 6B; the fast/slow idea is SwiftSage's [R27]): it breaks the move-for-move reproducibility our gates and `cpu_check.py` rely on, and our protocol isn't limited by wall-clock time.
- *A 7B + 27B cascade* (6C): no small model has been cached since 3 Oct, VRAM beside Goose is already the binding constraint, and a second model would be one more factor in every result.

**Knobs.** Warm-up moves (2,000); contradictions before a repair (3); stall coverage threshold (0.8); the four budget numbers; k; the answer cap; sleep mode on or off.

**Test it alone.** A mock-LLM online run on ft09 (20k actions) checks that triggers fire in the expected order and that the budget is never exceeded; `events.jsonl` replays the whole sequence.

**What it shows.** On the timeline: calls by trigger, tokens, seconds, share of budget used, and **useful calls** (calls whose rule later changed the weight of at least one action).

**Why.** P9: Tycho's on-request modelling beat automatic repair [R4]; v2's §5.1 and §5.4 measurements.

**Pros and cons.**

| Pros | Cons |
|---|---|
| Reproducible; bounded cost | Goose pauses during calls (1–2 minutes each, up to ~30–60 minutes per run) |
| Calls go where the book is wrong or silent | A fixed budget can stop learning on a long level |

**Risks.**

| Risk | Mitigation |
|---|---|
| The KV cache is too small beside Goose | k = 2, the 12,288 cap, sleep mode |
| A call hangs | `gb.core.llm` timeouts and retries; after one retry, skip |

**Cut line.** Keep warm-up, surprise and level-up. Drop first: stall residuals, then re-bind repair calls.

**Effort.** 1.5 days.

### 5.9 H3 TEMPLATES — rules learned on dev games, carried to new games (the learned add-on)

**The problem it fixes.** Every new game starts from zero rules, even when a dev game had the same mechanism. *(Code: `gb/h3_templates.py`.)*

**What it does.** Carries rules learned on the dev games to new games as **templates**: before the LLM is asked about an action group on a new game, every template of the same kind is tried by the same re-binding search that carries rules between levels. A template is adopted only if it becomes trusted on the new game.

**How it works.**

1. **Build** (once, by Thu 5 Nov). Collect the trusted and axiom rules from G1 (and from G2's online runs) on the 8 dev and 2 seen games. Keep the lint-clean ones with PARAMS. Deduplicate by behaviour (the same predictions on a fixed bank of 200 synthetic boards from H1's test fixtures) and by code hash. Keep role-based `bind()` guesses, drop game-specific ones. Store each with its code, family (button or click), KIND, source game and the levels it was trusted on. Cap: about 60 templates.
2. **Freeze.** Hash and register the catalog as `glassbox_templates_v1` in `artifacts/registry.json` before any held-out use.
3. **Use on a new game** (offline in G3, online in G4). For each changing action group with enough evidence, run `bind.search` for every template of the same family, within a per-group time budget (default 4 minutes). A template that becomes trusted joins the book like an LLM-written rule. The LLM is called only for groups no template explains, and for residuals.
4. **Measure reuse directly**, because reuse is where library learning usually fails [R19]: the share of trusted rules on held-out games that came from a template; how many distinct templates were reused; LLM calls saved; any template that made a held-out game worse (negative transfer).

**Optional extras**, cut first, in this order: a playbook of short lessons for S2 (at most 25 entries, merged entry by entry; v2's CP3 design); macro extraction (frequent primitive call patterns in trusted rules promoted to new H1 entries [R31]); a fine-tuned rule writer trained on hindsight-relabelled rules on Colab [R32].

**Why.** P10 and your choice (hand-written first, learned add-on after). TheoryCoder-2 reused a learned operator across games [R13]; WorldCoder transferred by reusing and editing old programs [R10]; v2's P7: a prior is a hypothesis, adopted only when exact on the new game.

**Pros and cons.**

| Pros | Cons |
|---|---|
| Uses machinery that already works (`bind.search`), so there is little new code | Dev games' rules may be too game-specific to be reused (a measurable negative result) |
| LLM-free at use time, and it saves calls | Short evidence on a new game could let a template fit by coincidence (same trust bar as any rule: ≥ 20 distinct cases) |
| The cross-game claim becomes "learned from experience, tested on held-out games" | More search time per group on a new game (budgeted) |
| Reuse is measured, not assumed | |

**Risks.**

| Risk | Mitigation |
|---|---|
| Held-out games leak into the catalog | built only from dev and seen games, frozen and hashed first (v2's protocol, unchanged) |
| Search time grows with the catalog | family filter; per-group budget; successive halving |

**Cut line.** Keep the catalog and the held-out A/B. Drop first: the optional extras.

**Effort.** 1.5 days, plus G3's compute.

---

## 6. Evaluation

### 6.1 Metrics

**Headline.** Levels completed on all 25 games × 3 seeds × 100,000 actions, against A0's 112, paired by game and seed. Reported beside it: games with at least one level; paired better / same / worse; levels of 2 and above counted separately.

**Secondary.** Actions to level k with "k of n seeds reached" (censoring); AULC with its T_max; an RHAE-style efficiency score (`analyze_curves.py --human-baselines`), with the caveat that at 100k actions it is near zero for every arm (§1.2).

**The funnel, one set of numbers per stage** (each appears on the report page and in the written report):

| Stage | Metric | Definition |
|---|---|---|
| S1 | closure | share of changing cases whose object-level diff reproduces the after board exactly; also the share of changed cells explained (**perception coverage**) |
| S2 | compile rate | share of answers whose code passes the static and runtime checks |
| S2 | overrun rate | share of answers that ran out of room before writing code |
| S2 | tokens per answer; primitive usage | as named; usage = share of candidates (and of trusted rules) calling ≥ 1 H1 function |
| S3 | tier counts | hypothesis / trusted / axiom rules per game |
| S3 | cell coverage | share of the level's changed cells that the composed book claims and gets right (v2's definition, `book.numbers`) |
| S3 | case coverage; wrong | v2's definitions: share of changing cases whose whole board is right; share with a wrong claimed cell |
| S3 | guard rescues; exceptions | rules made exact by a fitted guard; exception rules admitted |
| S4 | T0 / T1 / T2 | per-move whole-screen exact rate on the transfer level's score split, untouched / re-bound / after one repair, beside "nothing" and "memory", with attempt-resampled 95% intervals (v2's definition) |
| S5 | avoidable waste | in the first 2,000 actions of each new level, actions spent on moves the carried no-ops covered and that indeed did nothing (v2's definition) |
| S5 | masking risk | covered actions that did something |
| S5 | **rule survival** | share of trusted and axiom rules never demoted before their level ended |
| S5 | overrides | probe moves, imagined walks (started / completed / mismatched), contact walks |
| H2 | LLM cost; useful calls | requests, tokens, wall clock, overruns; calls whose rule later changed at least one action's weight |

The overview's four diagnostic numbers map onto these: perception coverage → S1 closure; synthesis compilation rate → S2 compile rate; rule survival → S5 rule survival; action savings → S5 avoidable waste, with masking risk as its "did a pruned move hide the solution?" half.

**Standing rule from `CLAUDE.md`:** never report an exploration metric alone.

### 6.2 Arms

| Arm | What it is | Used in |
|---|---|---|
| **A0** | `mb_gated_att`; its 75 confirm runs are reused (seeds 0–2) | G2, G4; its recordings feed G1, G3 and the counterfactual |
| **CP1** | v2's registered CP1 results (`rulebook_v2_cp1_tier0a`) | G1's comparator |
| **GB** | full Glassbox, configuration frozen per gate | all gates |
| **GB-free** | Glassbox with S2 off, so no LLM: S1, S4's strict carried no-ops, S5's matrix probes and goal hints | G2 (isolates what the LLM adds) |
| **GB+T** | GB with H3's frozen templates | G3; G4 if G3 passes |
| **GB−X** | one component off: offline −facts, −vocab, −guards, −exceptions; online −probe, −imagine, −contact, −hints | reported ablations |
| **F** | the same pipeline with a frontier rule writer (optional; descriptive only) | §6.5 |

**Offline counterfactual, before any online run** (no GPU, no LLM). On A0's recordings (seed 0, and seeds 1–2 where logged), the first 2,000 actions of each level from level 2 up, with G1's books carried by S4: count avoidable waste and masking risk. Registered expectation, kept from v2: avoidable waste ≥ 10% on the games with carried click no-ops (ft09, vc33, m0r0), masking risk ≤ 1%.

### 6.3 Gates (all to be registered in `glassbox-prereg.md` before their runs)

**G0 — guard rescue (a diagnostic, not a gate; no LLM; Tue 20 Oct).** On CP1's registered candidates, run S1 and S3's guard fitter on every admitted-but-not-trusted rule. Report the rules that become trusted, and the book's coverage and T1 before and after. *Expectation, written before running:* m0r0 gains a trusted rule (it has 11 admitted rules, the best at 99.8%). (Revised 16 Oct: the first draft also named tu93, but CP1 admitted no tu93 rule, so G0 cannot reach it; the binding text is pre-registration section 3.) The result steers M1: no rescues means the features are the problem (S1 gets the remaining time); many rescues means guards are central (exception prompts get it).

**G1 — the offline rule test (dev games; Thu 22 → Fri 23 Oct).**

- *Held equal to CP1:* the 8 dev games; the seed-0 recordings from A0's confirm; the same training level (the first with ≥ 500 moves), transfer level (the next with ≥ 50 distinct cases) and fit split (the transfer level's first 300 moves); the same model with thinking on, 20,480-token answers, one code-only retry and one repair; 4 first-round candidates plus up to 8 calls per group; at most 12 groups per game.
- **Primary:** on the training level, the composed book's **cell coverage is higher than CP1's on ≥ 5 of 8 games**.
- **Safety:** T1 wrong on ≤ 5% of the transfer level's changing cases, on every game (CP1: 0.0% everywhere).
- **Pass = primary and safety.**
- *Reported, not gating:* CP1's own primary (T1 beats "nothing" and "memory" with both 95% intervals above zero; CP1: 2 of 8), so continuity with v2 stays visible; case coverage; trusted rules per game; overrun rate; tokens; H1 usage; G0's rescues inside G1.
- *Ablations, reported:* GB−facts and GB−vocab, first-round calls only (4 candidates per group, no refinement), about 2–3 GPU hours each; GB−guards and GB−exceptions re-scored from the cache at no LLM cost.
- *Why this primary.* CP1's diagnosis is that yield, not transfer form, now limits the result. Cell coverage on the training level measures yield directly, credits partial rules, and is computed by the same code as CP1's. The change of primary is stated here, before the run, and v2's verdict stands as it was.

| Game | CP1 | What Glassbox aims at | Expectation |
|---|---|---|---|
| tu93 | no admitted rule (best 77% claimed-exact); 11 conflict keys; its bar hides a move budget | guards on blocked moves; `translate`, `slide`; a counter rule for the bar | ≥ 1 trusted movement rule; coverage up from zero |
| tr87 | no rule with positive gain; 40,000 checked cases; 1,379 bindings timed out | `cycle`; selector rules; mirrored pairs | uncertain; may stay at zero |
| dc22 | 3 rules carried; beat both baselines | regression check | unchanged or better |
| g50t | 2 rules that never make a whole move right; 93 conflict keys | exceptions; residuals | coverage up a little; still partial |
| vc33 | no rule carried (2 changing cases in the fit window) | nothing offline (the fit split is held equal); S4's online wait in G2 | same as CP1 offline |
| ft09 | 3 rules; beat both baselines | `recolour`; regression check | unchanged or better |
| m0r0 | 11 admitted, none exact (best 99.8%) | the guard fitter | ≥ 1 trusted rule; likely the clearest gain |
| cd82 | 3 rules; whole screen right on 6.3% of changing cases | `rotate`, `fill`; exceptions; priorities | coverage up; still partial |

Rough odds of passing (for planning only): about 55%.

**G2 — the online dev gate (Tue 27 → Thu 29 Oct).** 8 dev games × seeds 0–1 × 100,000 actions; arms A0 (its 16 confirm runs, reused), GB and GB-free.

- **Pass** (v2's dev rule): GB levels ≥ A0; 16 of 16 runs complete; paired wins ≥ losses; no game worse on both seeds. Tool: `tools/paired_compare.py --rule dev --expect 16`.
- *Reported:* GB against GB-free (if they tie, that is reported plainly as "the LLM adds nothing at this stage"); avoidable waste against A0; masking risk; demotions; rule survival; useful calls; budget used; levels of 2 and above.
- Rough odds: about 45%.

**G3 — templates on held-out games (offline; Fri 6 → Sun 8 Nov).** The A/B-offline tier (ar25, lf52, re86, s5i5, sc25, sp80, su15, tn36), from A0's seed-0 recordings; arms GB and GB+T at the same per-group LLM budget. Check before 5 Nov that these games' recordings were logged like the dev games'.

- **Pass:** GB+T has more trusted rules **and** higher training-level cell coverage on ≥ 5 of 8 games; transfer-level wrong predictions (pooled over the 8 games) no higher; overrun rate (pooled) no higher.
- *Reported:* reuse rate; distinct templates reused; LLM calls saved; any negative transfer. GB's own numbers here are also the first held-out test of S1–S4.
- Rough odds: about 35–40%.

**G4 — the confirm (Mon 16 → Fri 20 Nov).** 25 games × 3 seeds × 100,000 actions; the configuration frozen on Sat 14 Nov (GB, or GB+T if G3 passed; each S5 component on or off as frozen) against A0.

- **Adopt:** strictly more than 112 levels; paired wins > losses; no game worse on every seed; 75 of 75 runs complete. Tool: `tools/paired_compare.py --rule confirm --expect 75`.
- *Changed 5 Nov (Matt), before §7 is written:* the comparator is **a same-day A0 arm on all 75 runs** (A0-fresh, interleaved with GB; 150 runs, ~27-30 h without an online LLM), so "more than 112" becomes "more than A0-fresh's total", by the same rule; A0's 27 Sep runs (112) are reported beside it. Reason: `a0-fresh.md` (the same agent moved 37 → 33 on 16 of those runs). Dev sweep 2 passed on 5 Nov (`dev-sweep-2.md`), so G4 runs GB with S5 v2.
- *Reported by tier* (dev, seen, A/B-offline, untouched). The untouched tier is the clean held-out headline.
- Rough odds: about 30%.

**After the confirm (reported, dev games only).** Online ablations on the 4 dev games where GB changed the most, × 2 seeds: GB−probe, GB−imagine (if it was on), GB−hints, and GB−templates where relevant.

**When a gate fails, what still happens.**

| Fails | What still happens |
|---|---|
| G1 | M2 goes ahead with whatever trusted rules exist (S5 only ever uses trusted and axiom rules, so it stays safe), plus the LLM-free parts. G1 is reported as a diagnosis with its funnel. |
| G2 | M3 still builds; the 2 Nov statement stands; the confirm runs only if dev sweep 2 (Wed 11 – Fri 13 Nov) shows GB at or above A0 on the dev games. Otherwise the report covers G1, G2 and the funnel, and says where it stopped. |
| G3 | Templates are not adopted; the confirm runs GB. G3 is reported as a result in its own right (reuse is a finding either way). |
| G4 | The method stands as built and measured; the headline is "not adopted", with the funnel showing where it stopped. |

### 6.4 Honesty rules

**Kept from v2:** pre-registration before each run; nothing in a registered section is edited after its run starts (corrections go in the file's last section, dated, with a reason); anything tuned on dev games is labelled as such; the off path is checked with `tools/cpu_check.py`; the world model has its own random stream; answer caches make offline reruns exact and are never shared between scored runs; `paired_compare --expect` blocks verdicts when runs are missing; the tier lists (`tiers.py`) are unchanged and the untouched tier is only ever run inside the confirm; cross-game artifacts (H1, H3) come only from dev and seen games and are frozen and hashed before any held-out use; no learning between scored runs; the frontier showcase's limits (v2 pre-registration §7.2) are unchanged.

**New:** v2 is closed formally (Appendix A): CP0 and CP1 are final; CP2–CP5 were not run and are superseded; the replacement is motivated by CP1's diagnosis; every Glassbox gate is registered before any Glassbox run it judges.

### 6.5 The frontier showcase (optional, last week of November)

Unchanged in spirit from v2 §9A: the same offline pipeline (G1's settings) rerun with a frontier rule writer on the dev games only, reported as a short boxed comparison; never a gate; nothing flows back into the vocabulary, the templates or any setting; a hard spend cap inside the ~$100 budget; cut first if anything is late.

### 6.6 How results are shown, and what they can claim

- Every run is shown as a dot, with paired lines between arms; intervals use the registered resampling; probability of improvement is reported beside wins and losses [R23]; "k of n seeds reached" accompanies every actions-to-level number; AULC always carries its T_max.
- Every result is on the 25 public games; "held-out" means our split, not ARC-AGI-3's private sets.
- Dev-game results are labelled as tuned. H1 is described as a hand-written prior; H3 as learned from dev games and tested on held-out games.
- The frontier showcase supports no claim about our method beyond "this is what a stronger rule writer does in the same pipeline".

---

## 7. Calendar

*Revised 16 Oct to Matt's timeline. The 15 Oct day-by-day table is replaced by two targets and a week-by-week order. The course dates do not move: **Fri 30 Oct** full draft, **Mon 2 Nov** idea statement, **Mon 7 Dec** final report.*

### 7.1 Two targets

1. **Every part tested, about two weeks (soft): by Sun 1 Nov.** A part counts as tested when it has run on real data at least once, written its artifacts, and passed its own unit tests. That says nothing about passing its gate.
2. **Every gate run, six weeks (hard): by Fri 27 Nov.** Gate dates below are targets. What binds is that each gate is registered in `glassbox-prereg.md` before its run starts, whenever that is.

| Part | Its first test (target 1, by ~1 Nov) | Its gate (target 2, by 27 Nov) |
|---|---|---|
| Artifact contract, S6 SHOW v0 | S6 builds a page from CP1's results, imported with `--import-cp1`; the same import proves `gb/core/` reproduces CP1 | — (S6 only reads) |
| S1 SEE | closure on the 8 dev games | G1 |
| H1 VOCAB | unit tests on synthetic boards; registered as `glassbox_vocab_v1` | G1, with its ablation |
| S3 CHECK | **G0**: the guard fitter on CP1's candidates, no LLM | G1 |
| S2 WRITE | dry run (prompts and token counts, no server), then the lp85 smoke test | G1 |
| S4 CARRY | reproduces CP1's T1 with role hints off | G1 |
| S5 ACT | replay on A0's recordings (the offline counterfactual, §6.2); ft09 online smoke test | G2, G4 |
| H2 SCHEDULER | mock-LLM online run on ft09, 20k actions | G2 |
| H3 TEMPLATES | a throwaway catalog from G1's trusted rules, tried on the two **seen** games (lp85, ls20) only, so no held-out game is touched | G3 |
| IMAGINE, contact goals | their preconditions (§7.3) measured offline; `GbMap` unit tests | dev sweep 2; G4 if built |

### 7.2 Week by week

```mermaid
gantt
    title Glassbox, 16 Oct to 7 Dec 2026 (two targets)
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Week 0 Foundation
    Refactor · prereg 1-3, 8-10 · contract      :w0a, 2026-10-16, 1d
    import CP1 · S6 v0 · S1 skeleton            :w0b, 2026-10-17, 2d
    section Week 1 Offline rules
    S1 · S3 guards · G0 · H1 · S2 · S4           :w1a, 2026-10-19, 4d
    G1 run and verdict                          :crit, w1b, 2026-10-22, 2d
    Offline ablations                           :w1c, 2026-10-23, 3d
    section Week 2 Online guide
    Counterfactual · S5 · H2 · smoke tests       :w2a, 2026-10-26, 2d
    H3 smoke (seen games) · IMAGINE precondition :w2b, 2026-10-27, 2d
    G2 dev sweep                                :crit, w2c, 2026-10-28, 4d
    Every part tested                           :milestone, t1, 2026-11-01, 0d
    Draft due                                   :milestone, d1, 2026-10-30, 0d
    section Weeks 3-4 Extensions
    Idea statement                              :milestone, d2, 2026-11-02, 0d
    H3 build · freeze · G3                      :crit, w3a, 2026-11-02, 7d
    IMAGINE · contact goals (if earned)         :w3b, 2026-11-02, 9d
    Dev sweep 2 · freeze · register G4          :w4a, 2026-11-11, 5d
    section Weeks 5-6 Confirm
    G4 confirm (75 runs)                        :crit, w5a, 2026-11-16, 6d
    Ablations · frontier showcase (optional)    :w6a, 2026-11-22, 5d
    Every gate run                              :milestone, t2, 2026-11-27, 0d
    section Write-up
    Write-up                                    :w7a, 2026-11-28, 9d
    Final report                                :milestone, d3, 2026-12-07, 0d
```

| Week | Dates | Work | GPU |
|---|---|---|---|
| 0 | Fri 16 – Sun 18 Oct | **Done 16 Oct:** v2 closed; repo refactor (v1/v2 frozen in `legacy/rulebook/`, `gb/core/` copied, docs in three folders); artifact contract, `glassbox.toml`, `gb.mk`. `tools/gb_offline.py --import-cp1` and the CP1 regression (437 of 437 numbers equal CP1's); S6 v0 on CP1's data; S1 skeleton (objects, correspondence, closure; S6 shows it). **Still to do:** register pre-registration sections 1–3 and 8–10 | none |
| 1 | Mon 19 – Sun 25 Oct | S1 relations, features, roles, matrix; S3 guard fitter, then **G0**; H1 (16 primitives, tests, registered); S3 priorities and tiers; S2 v3 prompts, dry runs, lp85 smoke; S4. **Register G1**, run **G1** overnight. Offline ablations | 10–16 h |
| 2 | Mon 26 Oct – Sun 1 Nov | Offline counterfactual; S5 v1 (prune, probe, hints, `GbMap`) and H2; `cpu_check.py` with the flag off; ft09 online smoke; H3 smoke on the seen games; IMAGINE and contact preconditions measured. **Register G2**, start the G2 sweep. Draft due Fri 30 Oct. **Target 1: every part tested** | 16–24 h |
| 3 | Mon 2 – Sun 8 Nov | Idea statement (Mon 2 Nov). G2 verdict; S6 v1 (online views). H3: build, freeze and register the catalog; **register G3**, run **G3**. IMAGINE and contact goals if their preconditions hold | 12–18 h |
| 4 | Mon 9 – Sun 15 Nov | Dev sweep 2 (the candidate final configuration; tuned on dev, labelled). **Freeze; register G4** | 12–20 h |
| 5 | Mon 16 – Sun 22 Nov | **G4 confirm**, 75 runs, starting by Tue 17 Nov; time the first 10 and project the end | 55–95 h |
| 6 | Mon 23 – Fri 27 Nov | Ablations; frontier showcase (optional). **Target 2: every gate run** | 18–30 h |
| — | Sat 28 Nov – Mon 7 Dec | Write-up; figures straight from S6. (Thanksgiving is Thu 26 Nov.) | none |

### 7.3 Slip rules and preconditions (unchanged from the 15 Oct draft, plus the first rule)

- **A part has no first test by Sun 1 Nov:** it gets its first test in week 3, before anything new is built. Its gate is not moved earlier to make up for it.
- **G1 hasn't run by Sun 25 Oct:** G2 starts on Tue 27 Oct with whatever S1–S4 exist (S5 only ever uses trusted and axiom rules, so this is safe). The draft reports G0 and whatever of G1 exists.
- **G2 isn't finished by Sun 1 Nov:** the 2 Nov statement is still made (it's about the design; G1 and the counterfactual support it). G2 finishes early in M3, and M3 shrinks (contact goals go first).
- **IMAGINE's precondition:** on at least one dev game, the axiom rules of the book (from G1 offline or G2 online) claim the whole live board on at least 20% of a level's cases, measured offline on A0's recordings with S4 re-binding. If no game qualifies, IMAGINE is not built; the coverage numbers are reported as the reason, and its two days go to contact goals or to S1/S3 yield.
- **Contact goals' precondition:** a trusted mover rule (with its blocking guard) on at least one dev game. Otherwise skipped.
- **H3 isn't frozen by Thu 5 Nov:** G3 moves to 9–11 Nov, and dev sweep 2 shrinks to 4 games.
- **The confirm starts by Tue 17 Nov at the latest.** If the first 10 runs project an end later than Mon 23 Nov, ablations shrink; the confirm itself is never shortened.
- **Cut order if time runs short:** frontier showcase → progress heuristic → online ablations (down to 2 games) → contact goals → IMAGINE → H3's optional extras → H3 itself (then the cross-game claim rests on H1, labelled as hand-written).

### 7.4 Next steps (as of 13 Nov)

1. Review the pre-registration draft (`docs/3-glassbox/glassbox-prereg.md`, sections 1–3 and 8–10) and commit it. Sections 1, 2 and 8–10 are copied from v2's or from this plan; section 3 (G0) must be committed before G0 runs.
2. ~~`tools/gb_offline.py --import-cp1`~~ **done 16 Oct**: `gb/cp1_import.py` re-grades every CP1 candidate, recomposes the books and re-scores T0/T1/T2 with `gb/core/` and CP1's bindings (no LLM, no search) into `results/glassbox/cp1_import/`; all 437 numbers on the 8 games equal CP1's registered ones (~80 s). `tests/test_gb_regression.py` checks 4 games in ~15 s.
3. ~~S6 v0~~ **done 16 Oct**: `make gb-report RUN=cp1_import` builds `results/glassbox/cp1_import/s6_show/index.html` (0.4 MB, offline): CP1's gate recomputed, the funnel per game for the training level and T1, and a case viewer (before / predicted / after / difference; flags WRONG, NEAR, UNCLAIMED, CONFLICT, EXACT; links to a single case). Each drawn case is re-run in the sandbox and must give the status S3 stored, or the build stops.
4. ~~S1 skeleton~~ **done 16 Oct**: `gb/s1_see.py` (`make gb-see`), objects, correspondence (moved, recoloured, grew, shrank, reshaped, vanished, appeared) and closure, about 2 minutes for all 8 games; S6 shows "S1 explains it" in the funnel and S1's items for each case. Closure as written cannot fail, so "explained" is the measure (step 3 above). Steps 4–8 (relations, feature bits, role hints, the exploration matrix, the facts text) **also done 16 Oct**; S6's viewer shows the facts text and the level's roles.
5. ~~S3 guard fitter~~ **built 16 Oct** (`gb/s3_guards.py`, `make gb-guards`), after S1's relation and feature code moved into `gb/h1_vocab.py` (S1's outputs identical on the 8 games; CP1's 437 numbers unchanged) and the rule sandbox was given `features()`. Tested on synthetic games only (section 5.3, "As built"). On the way, S1's `sits_on` was found to take a colour tie by the lower number (a mover between two low-numbered walls "sat on" them); fixed the same day, S1 VERSION 3 (a tie goes to the background; on the 8 games it changed the feature bits of 398 of 109,402 cases, on dc22, vc33 and ft09, and 54 of tu93's training texts; "explained" is unchanged). Pre-registration section 3 registered 16 Oct.
6. ~~G0~~ **run 16 Oct** (`docs/3-glassbox/g0-guard-rescue.md`): no rescue (12 rules in scope, 0 guards). m0r0's 11 near-misses are right on every case they apply to and miss trust only on cases seen to end two ways; the cause is a gap in the decoration mask (the last 6 cells of the move-budget bar on row 63), and masking whole bar rows removes every conflicting case on m0r0 and tu93; cd82's rule has 1 wrong case. The features were never tried; the cause is a gap in the decoration mask.
7. ~~G0b~~ **run 16 Oct** (`docs/3-glassbox/g0b-bar-mask.md`): S0 (`gb/s0_mask.py`) runs each bar in the mask to the screen's edges; with it off, S0 → S3 → S4 reproduce CP1 exactly. With it on, all 11 of m0r0's near-misses are trusted, its book explains 53.5% of the training level's changed cells (0% in CP1), and T1 is 51.7% per move (nothing 6.8%, memory 53.9%) with 4.3% wrong. Next: H1's primitives, S3's priorities and tiers, S2; G1 with S0 on (its section 4 decides).
8. ~~H1 v1, S2 v1, G1~~ **done 17 Oct**: H1's ten primitives (registered `glassbox_vocab_v1`), S2 v1 (v2's procedure with S1's facts, H1's card, one mechanism per rule, guards before near-miss calls), lp85 smoke, section 4 registered (S0 on, judged against G0b), **G1 run: FAIL**, 3 of 8 games above G0b (tu93 0% → 59.0%, tr87 0% → 35.5%, dc22 11.8% → 29.3%), safety met (`docs/3-glassbox/g1-offline-rules.md`). Per §6.3, M2 goes ahead with the trusted rules that exist.
9. **18 Oct (Matt: "(a) then (b)", then M2 up to registration):**
   - **S2 POOL** (`gb/s2_pool.py`, `make gb-pool`): G0b's and G1's candidates pooled on their shared evidence, no LLM. The book is never below the better source on the training level and is above both on dc22 (40.4%), g50t (18.1%) and cd82 (6.6%); T1 equals the better source's on every game (beats both baselines on dc22 and ft09). Exploratory, not a gate (`docs/3-glassbox/pool-g0b-g1.md`).
   - **S4 v1**: the role tie-break between exact bindings (`[carry] roles_in_bind`, off by default so S4 stays CP1's) and the online wait (`ready`); tested on G1's and the pool's books (same write-up).
   - **S5 ACT v1** (`gb/s5_act.py`): prune (carried colour no-ops, no LLM; the book's no-op rules re-bound on every level after S4's wait, retried with more of the level), goal hints, `GbMap`; weights reach Goose by rejection sampling with the guide's own generator (Goose's stream untouched). The hook: `EVAL_GB=1`, `EVAL_GB_BOOK=<run>`, 16 lines tagged `# [gb]` in `action.py`. **`cpu_check` with `EVAL_GB` unset: identical on every move** for `goose` (ft09, 1,970 moves) and `mb_gated_att` (tu93, 1,960). Not built: probes, IMAGINE, contact goals.
   - **Replay** (`make gb-replay`; on dev games it is the offline counterfactual and is refused before §5a is registered): smoke-tested on lp85, levels 2-6: 10.8% avoidable waste, 0 masking.
   - **ft09 online smoke** (2 runs × 20k actions, pooled book): no errors; ~85 act/s with the CPU busy; re-binding pauses Goose 1-3 s per level; the first run showed a rule refused for too few cases at 21 moves and never retried, fixed (retry at twice the moves, up to 4,000).
   - **H3 smoke** (`gb/h3_templates.py` v0, `--stage templates`): a throwaway catalog of 21 templates (the pool's trusted, lint-clean rules with PARAMS on the dev games), each re-bound on the seen games' training levels: **0 adopted** (lp85: 16 tries; ls20: 52). Nearest: dc22's ACTION4 rule on ls20, 41 moves, 97.6% claimed-exact, 320 cells, refused for one case seen to end two ways. A first test of H3, not G3.
   - **Prereg §5 drafted** (5a counterfactual, 5b G2), with four OPEN items for Matt: the book, the LLM online, roles, probes.
10. **18 Oct evening (Matt: "go with your recommendations; push, then register 5a and run it"):** OPEN items settled (book `pool_g0b_g1`; no online LLM in G2; S5 as built; no probes in G2). **5a registered** (`d9a6c80`, pushed) and **run**: avoidable waste vc33 60.1%, ft09 22.9% (expectation met), m0r0 5.4% (missed: 9.7% of its moves are clicks), dc22 8.4%, cd82 6.3%, g50t 1.3%, tu93 and tr87 0; masking ≤ 0.05%; GB-free nearly the same (`docs/3-glassbox/cf-counterfactual.md`). Next: register 5b, run G2.
11. **18-19 Oct: 5b registered (`4174874`, pushed) and G2 run** (21:46-03:45, 32 runs): **FAIL**, GB 34 levels vs A0 37 (1 / 12 / 3), no game worse on both seeds; GB-free 35 (1 / 12 / 3); GB vs GB-free 34 vs 35. The guide changed 0% of moves on tu93 and tr87, yet tr87 lost a level in each arm: a level per game is seed noise. dc22 s0 (GB 1 vs GB-free 4) is the one loss the book's no-op rules may have caused (`docs/3-glassbox/g2-online.md`). Per §6.3, M3 still builds; the confirm runs only if dev sweep 2 shows GB >= A0.
12. **19 Oct - 2 Nov, G2's follow-ups (Matt, 19 Oct: "IMAGINE first", plus the fresh A0 run and the dc22 check):**
   - **A0 run again** (`tools/gb_sweep.py` arm `A0-fresh`, `make gb-a0-fresh`; `docs/3-glassbox/a0-fresh.md`): the unchanged adopted Goose on G2's 16 runs, 33 levels vs 37 on 27 Sep (1 / 12 / 3); GB 34 and GB-free 35 are above it. The noise is about ±2.6 levels per 16-run total, so dev sweep 2 needs a same-day A0 arm and more seeds to show anything short of a large effect.
   - **dc22's no-op rules** (`docs/3-glassbox/dc22-noop-check.md`): clean over whole levels on 9 recordings (4,160 covered moves, 0 changing); the stall is dc22's. Online colour carry lags the replay (S5 judges clicks under the agent's mask at the time), so 5a overstates online prune on vc33, dc22, m0r0 and cd82.
   - **IMAGINE's precondition where Goose stops** (S4 `later_levels`, `--stage carry --later`; `docs/3-glassbox/carry-later-levels.md`): rules never claim every live cell, so §7.3's condition is met by no game; read as "the whole screen right, unclaimed cells unchanged", the book carries to the stop level on ft09 and tr87 only (partly dc22, cd82; not tu93, g50t, m0r0, vc33). By §7.3, IMAGINE is not built unless Matt decides otherwise.
13. **2 Nov (Matt):** follow §7.3: **IMAGINE is not built** (the numbers in `carry-later-levels.md` are the reason); contact goals are not built either (their use is the same carried mover rule). This week: H3's catalog built, frozen and registered by Thu 5 Nov, prereg §6, then G3 (Fri 6 - Sun 8 Nov). Then a small S5 v2 (colour no-ops judged at the level's end, `dc22-noop-check.md`) as dev sweep 2's candidate. **Dev sweep 2: a same-day A0 arm and 4 seeds per arm** (64 runs, about 12 h GPU; GB-free optional).
14. **2 Nov: H3 v1 built; prereg §6 drafted.** The catalog (`make gb-catalog`): 40 templates (16 button, 24 click) from the trusted, lint-clean rules with PARAMS of `pool_g0b_g1` and `smoke_lp85`; `artifacts/glassbox_templates_v1.jsonl`, sha256 `c263262ecffd8d75`, rebuilt byte for byte, not yet registered. Two departures from §5.9, both stated in §6: the behaviour dedup on synthetic boards compares only 4 of the 40 (the rules look for frames, bars and palettes that random blobs lack), so in practice duplicates go by code; and a template is re-bound with no source binding preferred (a source game's colours mean nothing on a new game). The try step on the seen games: ls20 0 of 64 adopted, lp85 only its own rule. S2 starts a group from its adopted templates (`[templates] enabled`). G3: `make gb-g3 G3=1`, verdict `tools/gb_gate.py g3`. §6's one OPEN item: GB+T starting from a copy of GB's answer cache (`G3_SHARE=1`).
15. **2-3 Nov: §6 registered (`b9f1988`, pushed; Matt: "Share it, G3_SHARE=1") and G3 run** (`make gb-g3 G3=1 G3_SHARE=1`, 21:47-10:15, after the launcher fix of prereg §11 entry 6): **FAIL, as expected** (`docs/3-glassbox/g3-templates.md`). H3 adopted no template on any of the 8 held-out games (0 of 792 tries; none got a changed cell right), so GB+T equals GB on every game; its S2 replayed GB's 285 calls from the shared cache. GB on games no artifact was built from: mean cell coverage 13.8% (G1 on the dev games 32.0%), 16 trusted rules, 46% of answers out of room (G1 35%); s5i5's book beats both baselines at T1 (CP1's criterion), tn36's is wrong on 8.1% of changing cases, lf52 is a perception gap (S1 explains 0.0%). Per §6.3, templates are not adopted; if dev sweep 2 lets the confirm run, it runs GB, which on the 17 games outside the dev tier has no book and plays as GB-free. Next: S5 v2, then dev sweep 2 (item 13), then §7 (G4).
16. **3 Nov (Matt: "OK to all four, go ahead with S5 v2"): the calendar moves up, and S5 v2 is built.** Goal: every plan item finished by **Tue 17 Nov**, then 2-3 weeks of write-up. G4 needs no online LLM (the book is fixed), so it runs 4 at a time: ~14 h per 75-run arm, not §8's 55-95 h. New order: S5 v2 (3-4 Nov), dev sweep 2 (~Thu 5 - Fri 6 Nov), §7 registered (~Sat 7 Nov), G4 (~Sun 8 - Tue 10 Nov), its write-up by Thu 12 Nov, buffer to 17 Nov. **Cut** (§7.3's cut order): the online ablations (noise ±2.6 levels per 16 runs makes 4 games × 2 seeds uninformative; G2's GB vs GB-free and the replay's colour/rule split stand in) and the frontier showcase (only if the buffer allows). **Dev sweep 2's design** (prereg §7a, drafted): A0-fresh and GB, 8 dev games × seeds 3-6 × 100k (64 runs, ~12 h), no GB-free, verdict GB vs A0-fresh under the dev rule. **S5 v2** (`docs/3-glassbox/s5-v2.md`, tuned on dev games): colours judged at the level's end (`[act] colour_judge`) and the guide's online mask with S0's bars completed (`mask_bars`); a replay that rebuilds the agent's own mask (`replay_mask = "agent"`) reproduces G2's online carries (9 of 10 recordings), and with v2 gives 5a's numbers exactly. Open for Matt by ~Sat 7 Nov: G4's baseline (recommended: a same-day A0 arm on all 75 as primary, 112 reported beside).
17. **4-5 Nov: §7a registered (`3386f77`, pushed; Matt: "register 7a and start") and dev sweep 2 run** (22:43-14:52, paused 08:03-12:41 at Matt's request, prereg §11 entry 8): **PASS**, GB 72 levels vs A0-fresh 67 on the 32 dev runs (6 / 24 / 2), no game worse on all 4 seeds (`docs/3-glassbox/dev-sweep-2.md`). The gain is small against the noise (+5 is ~1.6 standard deviations of two unguided arms' gap) and sits entirely on vc33, dc22 and cd82, where the guide changed the most moves; the other 20 pairs tied. **Matt, 5 Nov: G4's comparator is a same-day A0 arm on all 75 runs** (§6.3 above; 112 reported beside), and no new run is started in the chat that ran the sweep. Next, in order: G4's tooling (`gb_sweep --g4`, all 25 games, held-out levels kept out of the log, verdicts with `--rule confirm --expect 75 --seal`; `make gb-g4`), a short seen-game smoke (ls20, lp85; GPU, Matt to OK), prereg §7 written and registered with the tooling's commit, then G4 (150 runs, ~27-30 h; ~Fri 6 - Sat 7 Nov), its write-up by ~Tue 10 Nov, buffer to Tue 17 Nov.
18. **5 Nov evening (Matt: "follow the handoff; anything under 2-3 hours"): G4's tooling built (`0edd38c`), the seen-game smoke run, prereg §7 written (not registered).** `tools/gb_sweep.py --g4` runs G4 whole or not at all (`--arms A0-fresh,GB --games all --seeds 0,1,2 --cap 100000`; `--games all` = the four tiers in order), prints `levels=sealed` for held-out games, and writes the verdict (GB vs A0-fresh, `--rule confirm --expect 75`) with GB and A0-fresh against A0's 27 Sep runs beside it, each with its held-out rows in a `.sealed` file; `make gb-g4 BOOK=pool_g0b_g1 G4=1 [RESUME=1]`. Smoke (G4's two arms through `gb_sweep.py` on ls20 and lp85, seed 0, 20k; `results/glassbox/g4_smoke/`): no errors; GB records S5 v2 and no rules on these games; the guide changed 12.4% of lp85's moves (5 colours carried, 1 dropped) and none of ls20's (no clicks); act/s equal (44.4 vs 44.5, 36.0 vs 36.0); levels equal (one run each). §7a's last reported item, done: replayed with the agent's mask, dev sweep 2's 32 GB recordings carry exactly the colours those runs carried online, each at the same level (87 of 87; `dev-sweep-2.md`). **Noise, measured for §7's expectation** (`results/glassbox/g4_noise/`): resampling each game's unguided runs, the gap between two 75-run totals is within ±11 levels 90% of the time; lp85 alone (A0: 5, 7, 2 levels) gives ±8. The confirm rule passes 36% of the time with no effect anywhere and 54% if dev sweep 2's dev-game gain is real, so G4's verdict will be weak evidence either way. Next: Matt reviews and registers §7 (with §1, §2, §8, §9 recommended; §10 "not used"), push, `make gb-g4 BOOK=pool_g0b_g1 G4=1` on his word.
19. **7 Nov (Matt: "lets go with what you said. I wont be able to run the full 27 hours straight, so lets make sure that everything is able to be paused. you can push everything and start the run now"): pausing built and checked, §7 registered, G4 started.** `tools/gb_sweep.py --status/--pause/--stop` (`make gb-status`, `gb-pause`, `gb-stop`; `9b1ac79`, now G4's code hash): a pause stops the sweep once the runs in progress finish; a stop kills the sweep's own process group at once, and the runs it cut are in no manifest and rerun whole on `RESUME=1`. Checked on a small seen-game sweep launched like G4 (`results/glassbox/pause_test/`): stop mid-run (1 s, nothing left running), resume, pause mid-run (the 4 runs in progress kept), resume to the end (every run in the manifest once). Windows never sleeps on AC power (checked); the PC is not put to sleep with a run in progress. §7 registered with §1, §2, §8, §9; §10 marked not used; pushed; `make gb-g4 BOOK=pool_g0b_g1 G4=1`. Matt: open the sealed held-out rows right after the verdict. Next: G4's verdict, `g4-confirm.md` (~Wed 11 Nov), buffer to Tue 17 Nov.
20. **7-8 Nov: G4 run** (Sat 09:19 - Sun 14:59, 26 h 44 min of running; paused 08:29-11:25 on 8 Nov at Matt's request, prereg §11 entry 9): **ADOPT**, GB 110 levels vs the same-day A0's 101 on all 75 runs (12 / 57 / 6), no game worse on all 3 seeds; by tier dev 54 vs 50 (tuned), seen 20 vs 19, A/B-offline 22 vs 19, untouched 14 vs 13 (`docs/3-glassbox/g4-confirm.md`). Weak, as §7 expected: +9 is ~1.1 standard deviations of chance (the rule passes 36% with no effect); A0-fresh came in 11 below A0's 27 Sep runs, and GB ties those (110 vs 112, 10 / 53 / 12). The gain sits on the 11 games where the guide changed >= 5% of moves (+7, 8 / 22 / 3); the 9 where it changed nothing split +1 (3 / 21 / 3). Outside the dev tier GB used no LLM output, and its changes there were mostly goal hints (+5 on 7 held-out games with hints). Sealed rows opened after the verdict, as Matt asked (logged in `artifacts/registry.json`). Next, the buffer to Tue 17 Nov: G4's dev-game GB recordings replayed with the agent's mask; the funnel table and S6 figures; then the report. The `glassbox` preset: skipped for now (Matt, 8 Nov).
21. **10 Nov (Matt: tidy the repo, then take the review's items one at a time).** A review of the project against published work (`future/improvement-lists-2026-11-10.md`) was read against the code. **The repo was tidied with no agent file touched:** the README in four parts (Goose improvements, Glassbox, previously tried methods, future methods), `custom_agents/README.md`, a new `future/` folder for ideas that are not built, CLAUDE.md's status as tables; `make local` and `make metrics` now honour `AGENT`; the 35 settings in `glassbox.toml` that no code reads are marked `[unread]` (the hash is still `8c8e1cb023c827d2`); the `tensorboard/` folder of every run and 73 unlisted July run folders were deleted (`results/DELETED_2026-11-10.md`). After it: `make check`, the 261 live tests, the frozen Rulebook tests and `tools/artifacts.py verify` pass. **Chosen for the buffer, in order** (`future/README.md`): the time-to-level re-score of G4 and dev sweep 2, frozen runs in G4's recordings and an animation probe (all CPU); then Goose's reset watchdog and ACTION7 behind new flags (`cpu_check`, about 7 GPU-hours); then a pilot of "LLM plays first, Goose takes over", only if the instructor allows it under the 2 Nov idea statement. Not chosen: a hosted rule writer, the carry inside Goose. Item 20's CPU jobs for the report stay owed.
22. **10 Nov, the buffer's first item: finished runs re-scored on time to level** (`docs/3-glassbox/time-to-level.md`, exploratory; `tools/levels_by_budget.py`; tables and commands in `results/glassbox/time_to_level/`). By action budget nothing shows early: GB against the same-day A0 is +1 levels by 2,000 actions, +2 by 10,000, +6 by 30,000, +9 by 100,000, and two unguided arms differ by 11 at 100,000. Level by level (which arm finished a level in fewer actions, a level one run never finished counted against it), GB won levels 2 and up 36 against 17 in G4 and 23 against 16 in dev sweep 2; two unguided arms split 24 against 27 (G4) and 11 against 8 (dev games); level 1, where nothing can be carried, split 23 against 28. lp85 carries much of G4's margin (10 against 2), and G2's LLM-free arm did as well as the guided one (14 against 7 each). So the guide's LLM-free carry makes levels after the first come sooner, while the level count stays inside the noise. The measure was chosen after the runs and changed once (its first form left out levels one arm never finished).
23. **10 Nov, the buffer's second and third items: two probes** (`docs/1-goose-upgrades/input-probes.md`; `tools/frozen_moves.py`, `tools/probe_engine.py`; CPU, no agent changed). **Frozen moves:** in G4's 75 unguided runs a reset watchdog firing after 300 moves with no live change could have cut 179 of 7,391,716 moves; no run ended frozen; lf52 and sb26 are not dead screens but very few screens. **ACTION7** (2,000 random moves a game on the engine, 5 seeds): an undo on sk48, ar25 and bp35, no visible effect on sb26 and su15, something else on lf52; random play reaches fewer screens with it on five of the six games. **Frames:** 15 of 25 games return several frames on some moves, but a move Goose reads as "nothing happened" shows something in between on ft09 (99%: every dead click flashes), sc25 (81%) and cd82 (20%) only. So the review's "reset watchdog and ACTION7" has little to act on and is on hold; whether "carry inside Goose" takes its place is Matt's.
24. **12 Nov (Matt: "1. Replace it. 2. Hold on building the LLM for now. 3. do the commits. 4. do the cpu jobs.").** The work of 10 Nov was committed in three commits (`26ddcb6` the tidy-up, `e4f0f77` the small fixes, `2443dd3` the re-score and probes; not pushed). **Item 20's CPU jobs are done** (`44dbcbe`): G4's 24 dev-game GB recordings replayed with the agent's mask (the replay carries the 66 colours the runs carried online, 65 at the same level; the 66th, cd82 seed 1 colour 3, reached the 20-click threshold only in the replay, which counts the attempt-ending moves the online guide never sees; `g4-confirm.md`, "S5 online"); the funnel table (`docs/3-glassbox/funnel.md`, `tools/gb_funnel.py`): mean over 8 games, of a level's changing cases S1 describes 83%, an admitted rule gets 57% and the book gets the whole screen on 28% with the pooled book, against 78%, 40% and 5% on G3's held-out games, with rule survival online at 92% (G4) and 93% (dev sweep 2); S6 pages for `pool_g0b_g1` and `g3_gb`, the three funnel figures copied to `docs/3-glassbox/figures/`. **"Carry inside Goose" replaces "a reset watchdog and ACTION7" on the week's list and is built** (`docs/1-goose-upgrades/carry-inside-goose.md`): `custom_agents/carry.py`, switches `carry_noops` and `carry_hints` in `EVAL_UPGRADES`, a port of S5 v2 with no rule book, off by default. `cpu_check` (`results/cpu_check/2026-11-12_carry/`): with the switches off, `goose` on ft09 and `mb_gated_att` on tu93 make the same moves as before (1,970 of 1,970 and 1,960 of 1,960); with them on, Goose makes GB-free's moves on ft09 (2,934 of 2,934 over 3,000 actions, of which the upgrade changed 1,114). Its test is drafted and not registered: arms A5 (the adopted Goose by flag) and A6 (A5 + carry) through `sweep.sh`, on vc33, ft09, cd82, dc22, m0r0, lp85 and tu93 (a placebo: buttons only) x seeds 7-10 x 100k = 56 runs, about 11 GPU-hours; primary = level races on levels 2 and up, safety = the dev rule on levels. It waits for Matt's go. The "LLM plays first" pilot is on hold.
25. **12 Nov, afternoon (Matt: "push the commits and start the carry test. make sure it is able to be paused.").** The five commits were pushed (`c9f59df..c2f8d85`). **The carry test's launcher** (`experiments/goose/carry_test.sh`, `a9fec48`): start, status, pause (sweep.sh's STOP file: the run in progress finishes and is recorded), stop (the sweep's own process group, now; the run in progress reruns whole), resume, verdict. Tried on a tiny sweep first (`results/carry_smoke/`, 2 games x 1 seed x 3,000 actions): a pause in the middle of run 1 kept that run; a stop in the middle of run 2 ended everything in 0.5 s with the manifest still at 1 row; resume finished with every run in the manifest once. **The test was then registered** (`docs/1-goose-upgrades/carry-inside-goose.md`: A5 against A6 on vc33, ft09, cd82, dc22, m0r0, lp85 and tu93 as a placebo, seeds 7-10, 56 runs; primary = level races on levels 2 and up of the six click games with the 95% interval above zero, safety = the dev rule on levels), pushed, **and started**. No commit is made until its verdict.
26. **13 Nov (Matt: "i think it finished, can you run the verdict and write up").** The carry test ran in two parts (12 Nov 13:52-15:13, 7 runs; paused between runs at Matt's request; 22:49 to 08:02 on 13 Nov, 49 runs; no run cut or run twice): 56 of 56 runs on `57e178c`, none ended on an error, 54 at the 100,000-action cap and two lp85 runs that finished the game before it. **Verdict (`bash experiments/goose/carry_test.sh verdict`): FAIL.** Primary: on levels 2 and up of the six click games A6 finished 23 levels in fewer actions and A5 22, +1, 95% interval [-15, +18] (counted a second time from the runs' level-up times: the same). Safety met: 87 levels against 81 on the seven games (pairs 8 better / 15 same / 5 worse), no game worse on every seed; +3 of the +6 is tu93, where the carry changed no move. Placebos: tu93 6 against 5; level 1, where the two arms are the same agent, 13 against 7, so chance alone moves these counts by more than the carry did. The carry changed 9.4% of A6's moves, carried 104 colours (7 dropped later) and set hints at 53 level-ups. **Nothing is adopted: no preset `mb_carry`; `carry_noops` and `carry_hints` stay in the code, off by default.** The time-to-level lead of 10 Nov (item 22) did not repeat; `time-to-level.md`, `g4-confirm.md` and the READMEs now say so. Write-up: `docs/1-goose-upgrades/carry-results.md`; tables, the second count and what the carry did in every run: `results/sweeps/carry_test_*`. Committed and pushed the same day on Matt's word ("commit and push, keep the carry switches"): the switches stay in the code.

## 8. Compute

| Job | When | Local GPU | Notes |
|---|---|---|---|
| G0 guard rescue | Tue 20 Oct | none | CPU sandbox children |
| lp85 smoke test | Thu 22 Oct | ~1 h | real model, one seen game |
| **G1** | Thu 22 → Fri 23 Oct | 6–10 h | CP1 took 9 h 4 min for 551 requests; overnight, on AC power, GPU-heavy Windows apps closed |
| Offline ablations | Fri 23 – Sun 25 Oct | 4–6 h | two first-round-only arms |
| Offline counterfactual | Sat 24 Oct | none | CPU |
| Online smoke test | Mon 26 Oct | ~1 h | ft09, 20k actions; measures the KV cache beside Goose |
| **G2** dev sweep | Tue 27 → Thu 29 Oct | GB 12–20 h; GB-free ~4 h | GB runs one at a time beside the server: ~14 min of Goose (≈ 118 moves/s beside the LLM, v1's measurement) plus up to 30–60 min of LLM time |
| **G3** | Fri 6 → Sun 8 Nov | 12–18 h | 2 arms × 8 A/B-offline games |
| Dev sweep 2 | Wed 11 → Fri 13 Nov | 12–20 h | 16 runs |
| **G4** confirm | Mon 16 → Fri 20 Nov | 55–95 h | v2's estimate for the same budget, 75 runs one at a time |
| Ablations | Sat 21 → Tue 24 Nov | 18–30 h | 24 online runs |
| Frontier showcase | Mon 23 → Wed 25 Nov | none | API, inside the ~$100 budget |

**Total:** roughly 120–200 GPU hours over seven weeks, in blocks that don't overlap.

**Memory facts carried from v2 §5.4.** The served model takes 19.6 GiB; Goose peaks near 4 GB; Windows holds 1.4–3.6 GB; the cache costs about 84 KB per token, so beside one Goose run the server holds roughly 40,000–65,000 tokens. A k = 2 request at full online limits needs at most 49,152 tokens (2 × (12,288 prompt + 12,288 answer)). Offline (G1, G3) the server runs alone, with CP1's larger cache.

**Colab credits** stay unused unless H3's optional fine-tune runs.

---

## 9. Risks

| Risk | Where | Likelihood | Mitigation |
|---|---|---|---|
| One person, seven weeks | all | high | milestones that each stand alone; cut lines; slip rules (§7.3) |
| Replacing the plan after a failed gate looks like gate-shopping | the report | medium | v2's verdicts stand unchanged; every Glassbox gate is registered before its run; G1 compares directly with CP1 on the same recordings; the reason (CP1's diagnosis) is stated up front |
| The 27B still writes few exact rules | S2, S3 | high | guards and automatic exceptions need no LLM; H1; H3 saves calls; the funnel shows exactly where yield is lost |
| Hand-made inputs (facts, vocabulary) hurt the model | S1, H1, S2 | medium | G1's ablations; each can be switched off on its own |
| Better rules don't become more levels (in Tycho, the most accurate policy didn't score best [R4]) | S5 | high | the online gates judge levels, not rules; S5's components are ablated; the funnel is reported either way |
| Hidden state (g50t's and ls20's conflicts, tu93's bar) | S3, S5 | high | conflicts stay out of trust; per-step checks online; per-move features behind a cut line |
| Imagined walks drift | S5 | medium | depth ≤ 4; every step checked; abort at the first mismatch |
| One GPU shared by everything | online | high | one Goose run at a time; sleep mode if needed; GPU jobs scheduled (§8) |
| The confirm overruns | G4 | medium | starts by Tue 17 Nov; first 10 runs timed; never shortened |
| Templates are rarely reused | H3 | medium–high | reuse is measured and reported as a finding either way |
| Held-out contamination | H3, G4 | low | tiers, registry, hashes; templates only from dev and seen games |
| Plumbing and the viewer eat the schedule | §4, S6 | medium | v0 first and minimal; polish only after G1 |
| A stronger design exists: per-turn LLM agents on local mid-size models won Milestone #1 [R3] | strategy | — | out of scope by design. Our question is what an LLM adds to an exploring agent at 100k actions, and per-move LLM advice was tested here and failed (the Coach: 21 hits against 21.2 expected by chance). Discussed in the report's related work. |

---

## 10. Decisions (defaults in bold) and what's still open

| # | Decision | Default |
|---|---|---|
| 1 | Replace Rulebook v2 with Glassbox | **yes** (decided 15 Oct) |
| 2 | Keep v2's tier lists and honesty rules | **yes, unchanged** |
| 3 | G1's primary: training-level cell coverage above CP1's on ≥ 5 of 8, with CP1's transfer criterion reported beside it | **yes**, registered before G1 |
| 4 | G1's settings held equal to CP1's (20,480-token answers, the same budget and splits) | **yes** |
| 5 | One confirm (16–20 Nov) instead of two | **yes** (your priority: the strongest result by 7 Dec) |
| 6 | Build IMAGINE only if a dev game meets its precondition (§7.3) | **yes** |
| 7 | Build contact goals only with a trusted mover rule on a dev game | **yes** |
| 8 | The learned add-on is H3's templates; playbook, macro extraction and fine-tuning are optional extras | **yes** |
| 9 | The LLM progress heuristic | **cut first** |
| 10 | Frontier showcase | **optional; last week of November; offline; dev games only** |
| 11 | vLLM sleep mode | **only if the online smoke test shows the KV cache is short** |
| 12 | Thinking: 12,288-token answers with the code-only retry online; the two-turn split only as an ablation | **yes** (measured 14 Oct) |
| 13 | Name | **Glassbox** (free to change until 2 Nov) |
| 14 | Repo layout | **v1/v2 frozen in `legacy/rulebook/`; reusable modules copied to `gb/core/`; teammates' shared pieces (registry, benchmark suites, `make bench`/`compare`, `run_curriculum.py`) kept** (decided 16 Oct) |
| 15 | Calendar | **two targets: every part tested by ~1 Nov, every gate run by 27 Nov** (decided 16 Oct; §7) |

**Still open, and yours:**

- **a)** Does the advisor expect a confirmed result in the 30 Oct draft? You chose "strongest result by 7 Dec", so the draft carries dev-game results (G1, the counterfactual, G2 if finished). If the advisor wants more, G2's dev sweep is the draft's online result, and nothing in the calendar has to move.
- **b)** Should teammates' LLM modules plug into S5's interface for a joint arm in M5? Default: yes if they are ready by 14 Nov; otherwise they're compared side by side under the same arms and rules.

---

## 11. What goes into the report

*Added 3 Dec 2026: this section dates from 16 Oct and was not changed after. The carry test, upgrade screen 3 and the Knowledge Planner came later, and the outline the report follows now is in [`docs/reports/report-notes.md`](../reports/report-notes.md). The table below is left as written.*

| Report section | Content | Source | In the 30 Oct draft? |
|---|---|---|---|
| Introduction | ARC-AGI-3; Goose; the level-2/3 ceiling | semester-1 results | yes |
| Related work | world-model agents on ARC-AGI-3 [R4][R5][R6][R7][R8]; program-synthesis world models [R9][R10][R11][R12][R13][R22]; object representations and spatial reasoning [R14][R15][R16][R17]; libraries and DSLs [R18][R19][R31]; exploration [R21][R24][R25][R30]; per-turn LLM agents [R3] | §3, §13 | yes |
| Method I: the exploring agent | novelty label, return map, `mb_gated_att` (54 → 79 → 112 levels) | existing results docs | yes |
| Method II: what didn't work, and why | the Judge (at chance), the Coach (21 hits vs 21.2 expected), Rulebook v1 (2 of 8), v2's CP0 (2 of 7 exact) and CP1 (2 of 8; 0.0% wrong) | §1.6 | yes |
| Method III: Glassbox | §2–§5: the pipeline figure, the module table, the trust tiers | this plan | yes |
| Experiments | G0, G1 and its ablations, the counterfactual, G2, G3, G4 | §6 | G0, G1, counterfactual; G2 if finished |
| Results | the funnel; tier counts; T0 / T1 / T2; levels against A0; two or three case-viewer stills (a success, a failure, a guard rescue) | S6 figures | partial |
| Cross-game | H1 (hand-written) against H3 (learned); G3 | §5.7, §5.9 | no |
| Confirm | G4, by tier | §6.3 | no |
| Discussion | where it breaks; accuracy against usefulness; what the LLM adds (GB against GB-free); limits (hidden state, public games only) | | partial |

**If we stop after each milestone, the report says:**

- **M0.** We built a diagnostic layer that shows, move by move, why an LLM-written rule book succeeded or failed on each game.
- **M1.** Describing moves as objects and relations, giving the model a tested vocabulary, and fitting guards without the LLM raised the rule book's coverage over CP1's on N of 8 dev games, with zero wrong predictions after re-binding.
- **M2.** Guided by its rule book, Goose completes X levels against A0's Y on the dev games; an LLM-free ablation shows the LLM's share.
- **M3.** Rule templates learned on dev games are reused on held-out games at rate R (adopted or not); predicted moves extend the map where rules claim whole screens.
- **M4.** Against `mb_gated_att` on 25 games × 3 seeds × 100k actions, Glassbox completes X levels to 112 (adopted or not), and its funnel shows where each game stops.

---

## 12. Glossary

| Term | Meaning |
|---|---|
| Action group | each button, and clicks grouped by the colour clicked (`gb/core/evidence.group_of`) |
| Case / move | a distinct (screen with decorations blanked, action) / one recorded transition |
| Closure (perception coverage) | whether S1's object-level diff reproduces the after board; the share of changed cells it explains |
| Relations, feature bits | S1's touching / ray / border / aligned / inside facts, and their boolean vector per case |
| *Ahead* features | relations measured in the direction a rule moves its object |
| Role hints (`api.roles`) | S1's guesses at the mover, static colours, click-changers and counter cells, readable by `bind()` |
| Exploration matrix | per level, outcome counts for each (object type, action family); its entropy is OPINE-World's ontology error |
| Micro-rule | one rule for one mechanism; `KIND` is effect, exception, noop or counter |
| Guard | a condition, fitted from feature bits, that separates a rule's wrong cases from its right ones |
| Exception | a `PRIORITY = 1` rule that overrides its default where it applies |
| Composite | a default with its exceptions, graded case by case |
| Tiers | hypothesis (admitted), trusted (exact, ≥ 20 distinct cases), axiom (trusted on ≥ 2 levels or ≥ 60 cases) |
| Demotion | dropping a rule to hypothesis at its first online contradiction |
| Re-binding | fitting a rule's PARAMS to a new level by search, with no LLM call |
| Strict carried no-op | a colour whose every click on the previous level (≥ 20) changed nothing |
| Imagined edge / frontier | a map edge predicted by axiom rules for an untried action; a never-seen screen it leads to |
| Contact goal | an object type the mover has never touched, reached by a checked walk |
| Goal hint | a colour the last win removed or shrank most |
| Avoidable waste / masking risk | on new levels: moves the carried no-ops covered that did nothing / that did something |
| Rule survival | the share of trusted and axiom rules never demoted before their level ended |
| Useful call | an LLM call whose rule later changed at least one action's weight |
| Template | a trusted rule from a dev or seen game, frozen, tried by re-binding on new games |
| Funnel | per game, how many changing cases survive each stage, from perception to levels |
| A0 / GB / GB-free / GB+T | `mb_gated_att` / Glassbox / Glassbox without the LLM / Glassbox with templates |

---

## 13. References

Findings are paraphrased. Most ARC-AGI-3 results below are frontier models on the public games, so treat their scores as context and their designs as the part that transfers. [R29]–[R33] are carried from v2's evidence base (`rulebook-v2.md` §16) and were not re-checked for this plan.

| # | Source | Used for |
|---|---|---|
| R1 | ARC Prize Foundation, *ARC-AGI-3: A New Challenge for Frontier Agentic Intelligence*, technical report, 2026. [arXiv 2603.24621](https://arxiv.org/abs/2603.24621) | levels compose concepts learned earlier; core-knowledge priors; level score min(1.15, h/a)²; AI budget of 5× the human median per level |
| R2 | ARC Prize, [scoring methodology](https://docs.arcprize.org/methodology) | RHAE: per-level (h/a)², capped; level-weighted; completion cap |
| R3 | ARC Prize, [ARC Prize 2026: ARC-AGI-3 Milestone Prize #1](https://arcprize.org/blog/arc-prize-2026-milestone-1) | the winner (Qwen 3.6 27B, a local REPL agent) found hand-crafted tools hurt and multimodality helped; runner-up Reki's dead-signature check |
| R4 | J. Lehmann, A. Aioanei, S. Vahdati, *Tycho: Active Abstraction with Programmatic World Models for ARC-AGI-3*. [arXiv 2607.28287](https://arxiv.org/abs/2607.28287) | claimed cells and abstention; per-level start state; modelling on request 88.49 vs automatic repair 83.07 RHAE despite repair's higher accuracy; no fixed object decomposition |
| R5 | D. Courtis, W. Li, S. Sanner, *OPINE-World*. [arXiv 2607.01531](https://arxiv.org/abs/2607.01531) | ontology error steering exploration; 20 of 25 games, 78.4 RHAE; 58.2 without its Bayesian layer |
| R6 | W. Wu, *Kepler: Auditable World Models for ARC-AGI-3*. [arXiv 2610.00834](https://arxiv.org/abs/2610.00834) | high scores can hide faulty components; animation frames carried information missing from settled grids |
| R7 | S. Rodionov, *Executable World Models for ARC-AGI-3 in the Era of Coding Agents*. [arXiv 2605.05138](https://arxiv.org/abs/2605.05138) | the executor checks each predicted frame and stops at the first mismatch; premature commitment to a wrong model |
| R8 | S. Rodionov, *Do Coding Agents Need Executable World Models, Simplification, and Verification to Solve ARC-AGI-3?* [arXiv 2607.15439](https://arxiv.org/abs/2607.15439) | related work (as in v2) |
| R9 | W. T. Piriyakulkij, Y. Liang, H. Tang, A. Weller, M. Kryven, K. Ellis, *PoE-World: Compositional World Modeling with Products of Programmatic Experts*, NeurIPS 2025. [arXiv 2505.10819](https://arxiv.org/abs/2505.10819) | many small programs combined, weights fitted by maximum likelihood and pruned; hard constraints (Montezuma planning 5/9 → 2/9 without them); a hierarchical planner over object contacts |
| R10 | H. Tang, D. Key, K. Ellis, *WorldCoder, a Model-Based LLM Agent*, NeurIPS 2024. [arXiv 2402.12275](https://arxiv.org/abs/2402.12275) | counterexample-driven repair chosen by REx; optimism as a constraint between the model and a planner; transfer by editing old code |
| R11 | R. Das, J. B. Tenenbaum, A. Solar-Lezama, Z. Tavares, *Combining Functional and Automata Synthesis to Discover Causal Reactive Programs*, POPL 2023. [Programme page](https://popl23.sigplan.org/details/POPL-2023-popl-research-papers/56/Combining-Functional-and-Automata-Synthesis-to-Discover-Causal-Reactive-Programs) | latent state added by automata synthesis; the correct title of the overview's "Autumn" citation |
| R12 | P. Tsividis et al., *Human-Level Reinforcement Learning through Theory-Based Modeling, Exploration, and Planning* (EMPA). [arXiv 2107.12544](https://arxiv.org/abs/2107.12544) | goals to create contacts between unobserved object pairs; novelty pruning; within 0.1–10× human efficiency on 79 of 90 games |
| R13 | Z. Ahmed, K. Irie, J. B. Tenenbaum, C. J. Bates, S. J. Gershman, *Learning Abstractions for Hierarchical Planning in Program-Synthesis Agents* (TheoryCoder-2). [arXiv 2602.00929](https://arxiv.org/abs/2602.00929) | learned abstractions reused across games; about 121.5k tokens against WorldCoder's 437.7k |
| R14 | Y. Xu, W. Li, P. Vaezipoor, S. Sanner, E. B. Khalil, *LLMs and the Abstraction and Reasoning Corpus: Successes, Failures, and the Importance of Object-based Representations*, TMLR 2024. [arXiv 2305.18354](https://arxiv.org/abs/2305.18354) | GPT-4 from 13 to 23 of 50 tasks with object-based text; accuracy fell for vertical objects in text grids |
| R15 | M. Bai, A. K. Cohen, E. Koss, C. Lichtenbaum, *Stuck in the Matrix: Probing Spatial Reasoning in Large Language Models*. [arXiv 2510.20198](https://arxiv.org/abs/2510.20198) | an average 42.7% accuracy loss as grids scale |
| R16 | W. Li, Y. Zhu, P. Dube, R. Das, *Do LLMs Build Spatial World Models? Evidence from Grid-World Maze Tasks*. [arXiv 2604.10690](https://arxiv.org/abs/2604.10690) | Gemini on 7×7 mazes: 80% with adjacency lists, 16% with character grids |
| R17 | B. Zhang et al., *Think Visually, Reason Textually: Vision-Language Synergy in ARC*. [arXiv 2511.15703](https://arxiv.org/abs/2511.15703) | images help summarise a rule, text helps apply it |
| R18 | N. Butt et al., *CodeIt: Self-Improving Language Models with Prioritized Hindsight Replay*, ICML 2024. [arXiv 2402.04858](https://arxiv.org/abs/2402.04858) | a DSL (Hodel's) let a 220M model reach 59 of 400 ARC evaluation tasks |
| R19 | I. Berlot-Attwell, F. Rudzicz, X. Si, *Library Learning Doesn't: The Curious Case of the Single-Use "Library"*. [arXiv 2410.20274](https://arxiv.org/abs/2410.20274) | learned library functions were rarely reused (TroVE: 3 reuses across 3,201 questions); measure reuse directly |
| R20 | Y. Liang et al., *VisualPredicator: Learning Abstract World Models with Neuro-Symbolic Predicates for Robot Planning*, ICLR 2025. [arXiv 2410.23156](https://arxiv.org/abs/2410.23156) | predicates invented from interaction; preconditions learned from successes and failures |
| R21 | W. T. Piriyakulkij, C. Langenfeld, T. A. Le, K. Ellis, *Doing Experiments and Revising Rules with Natural Language and Probabilistic Reasoning*, NeurIPS 2024. [arXiv 2402.06025](https://arxiv.org/abs/2402.06025) | choosing experiments by expected information |
| R22 | N. Dainese et al., *Generating Code World Models with Large Language Models Guided by Monte Carlo Tree Search*, NeurIPS 2024. [arXiv 2405.15383](https://arxiv.org/abs/2405.15383) | code models plan 4–6 orders of magnitude faster than LLM-as-model, but matched the true return only when fully accurate |
| R23 | R. Agarwal et al., *Deep Reinforcement Learning at the Edge of the Statistical Precipice*, NeurIPS 2021 ([rliable summary](https://research.google/blog/rliable-towards-reliable-evaluation-reporting-in-reinforcement-learning/)) | intervals, all runs, probability of improvement when runs are few |
| R24 | A. Ecoffet et al., *Go-Explore: a New Approach for Hard-Exploration Problems*. [arXiv 1901.10995](https://arxiv.org/abs/1901.10995) | remember promising states, return, then explore |
| R25 | N. Lipovetzky, *Planning for Novelty: Width-Based Algorithms for Common Problems in Control, Planning and Reinforcement Learning*, IJCAI 2021. [arXiv 2106.04866](https://arxiv.org/abs/2106.04866) | novelty (width-based) pruning for IMAGINE |
| R26 | vLLM documentation, [Sleep Mode](https://docs.vllm.ai/en/latest/features/sleep_mode/) | freeing GPU memory between calls |
| R27 | B. Y. Lin et al., *SwiftSage: A Generative Agent with Fast and Slow Thinking for Complex Interactive Tasks*, NeurIPS 2023. [arXiv 2305.17390](https://arxiv.org/abs/2305.17390) | the fast/slow agent pattern behind the overview's 6B |
| R28 | J. A. Hanley, A. Lippman-Hand, "If nothing goes wrong, is everything all right? Interpreting zero numerators", *JAMA* 249(13), 1983 | the "rule of three": with 0 failures in n trials the 95% upper bound is about 3/n (exactly 1 − 0.05^(1/n)) |
| R29 | H. Tang et al., *Code Repair with LLMs gives an Exploration-Exploitation Tradeoff* (REx), NeurIPS 2024, arXiv 2405.17503 | the refinement bandit (v2 S15) |
| R30 | E. Rudakov et al., *Graph-Based Exploration for ARC-AGI-3 Interactive Reasoning Tasks*, arXiv 2512.24156 | related work (v2 S20) |
| R31 | G. Grand et al., *LILO: Learning Interpretable Libraries by Compressing and Documenting Code*, ICLR 2024, arXiv 2310.19791 | documented libraries; macro extraction (v2 S11) |
| R32 | J. Pourcel et al., *Self-Improving Language Models for Evolutionary Program Synthesis: A Case Study on ARC-AGI* (SOAR), ICML 2025, arXiv 2507.14172 | the optional fine-tuned writer (v2 S16) |
| R33 | G. Kamradt, *Analyzing GPT-5.5 & Opus 4.7 with ARC-AGI-3*, ARC Prize blog, 1 May 2026, [link](https://arcprize.org/blog/arc-agi-3-gpt-5-5-opus-4-7-analysis) | games are hand-crafted for novelty; false analogies to familiar games wasted actions (v2 S2) |

---

## Appendix A. Closing out Rulebook v2 (text to paste)

*Applied on 16 Oct 2026 (commit `8c067fa`), with the paths as they now are.*

**Into `docs/2-llm-history/rulebook-v2-prereg.md`, section 10:**

> **16 Oct 2026 — v2 closed; superseded by Glassbox.** CP0 (7 Oct) and CP1 (15 Oct; gate FAIL, primary 2 of 8, safety met on all 8) are final and will never be re-scored. CP2–CP5 were not run. Sections 5–7 of this file are withdrawn unrun: no result will be judged by them. The successor plan is `docs/3-glassbox/glassbox-plan.md`, motivated by CP1's diagnosis (rule-writing yield, not the form of the rules, now limits the result). Its gates are registered in `docs/3-glassbox/glassbox-prereg.md` before any Glassbox run. The tier lists (section 2) and the honesty rules (section 8) carry over unchanged.

**At the top of `docs/2-llm-history/rulebook-v2.md`:**

> **Status, 16 Oct 2026.** Closed after CP1 (gate FAIL, 2 of 8; 0.0% wrong at T1 on all 8 dev games). CP2–CP5 not run; superseded by `glassbox-plan.md`. CP0 and CP1 results stand.

**In `CLAUDE.md`, "Semester 2: where things stand":** mark Rulebook v2 as closed on 16 Oct after CP1, name Glassbox as the current plan (`docs/3-glassbox/glassbox-plan.md`, gates in `glassbox-prereg.md`), and extend the reproducibility rule: do not edit the prompt text in `legacy/rulebook/wm/rules.py` or `legacy/rulebook/wm/rules2.py`, `legacy/rulebook/tools/wm_offline.py` or `legacy/rulebook/tools/wm_tier0a_v2.py`.

## Appendix B. Build list, file by file

| File | Stage | New or reused | Milestone | Effort |
|---|---|---|---|---|
| `custom_agents/gb/__init__.py`, `gb/artifacts.py` | §4 | new; **done 16 Oct** | M0 | 0.5 d |
| `experiments/glassbox/glassbox.toml`, `gb.mk`, launchers | §4 | new (launchers copy `legacy/rulebook/experiments/llm_run.sh`'s pattern); toml and `gb.mk` **done 16 Oct** | M0 | in the above |
| `tools/gb_offline.py` (`--stage`, `--from-cache`, `--import-cp1`) | driver | new; structure from `legacy/rulebook/tools/wm_tier0a_v2.py` | M0–M1 | 1 d |
| `gb/s6_show.py` (and its page template) | S6 | new | M0 (v0), M2 (v1) | 2.5 d |
| `gb/s1_see.py` | S1 | new, on `gridtools.py` | M0–M1 | 1.5 d |
| `gb/h1_vocab.py` | H1 | new | M1 | 1.5 d |
| `gb/s3_guards.py` | S3 | new | M1 | 1 d |
| `gb/s3_check.py` (priority worker, tiers) | S3 | new; wraps `gb/core/bind.py` and `gb/core/book.py` | M1 | 1 d |
| `gb/s2_write.py` (v3 contract, prompts, call policy) | S2 | new; copies helpers from `legacy/rulebook/wm/rules.py` and `rules2.py`; uses `gb/core/llm.py` | M1 | 1 d |
| `gb/s4_carry.py` | S4 | new; wraps `bind.search` and `book.trust` | M1–M2 | 0.5 d |
| `gb/s5_act.py` (guide, `GbMap`, probes, hints) | S5 | new | M2 | 2 d |
| `gb/h2_schedule.py` | H2 | new | M2 | 1.5 d |
| `custom_agents/action.py` (`# [gb]` hooks), `custom_agents/presets.py` (a new preset, e.g. `glassbox`) | S5 | extended, removable | M2 | in S5 |
| `gb/s5_act.py`: IMAGINE, contact goals | S5 | new | M3 | 3.5 d |
| `gb/h3_templates.py` | H3 | new | M3 | 1.5 d |
| `tests/test_gb_*.py` (see, vocab, guards, check, carry, act, schedule, templates, report, regression) | all | new | throughout | inside each item |
| `check_repo.py` | isolation | extended; **done 16 Oct** | M0 | 0.1 d |
| `docs/3-glassbox/glassbox-prereg.md` | §6 | new | from M0 | — |

**Total build:** about 21–23 person-days, plus about 8 days of writing. M1 is the tightest week; its cut lines (two-feature guards, priority composition, exception prompts) exist for that reason.

## Appendix C. `experiments/glassbox/glassbox.toml`

```toml
# Every Glassbox knob, one section per stage. A run copies this file into
# results/glassbox/<run>/config.toml; gate runs hash it into the pre-registration.

[run]
tier = "dev"                      # dev | seen | ab_offline | untouched (untouched: only inside the confirm)
manifest = "results/confirm_upgrade/20260927_221915/manifest.tsv"
seed = 0

[see]                             # S1
version = 1
connectivity = 4
large_cells = 1024
relations_scope = "changed+clicked"
ray_max = 64
text_lines = 12
mover_min_buttons = 2
mover_min_moves = 10
matrix_size_buckets = [1, 4, 16, 64]

[vocab]                           # H1
version = 1                       # registered as glassbox_vocab_v1
enabled = true
max_doc_tokens = 1500

[write]                           # S2
k_first = 4
calls_per_group = 8
max_groups = 12
examples = 6
facts = true
exceptions = false                # exception prompts: not built (the plan's cut line; S2 v1)
thinking = true
answer_tokens_offline = 20480
answer_tokens_online = 12288
code_only_retry = true
repairs = 1

[check]                           # S3
guard_max_literals = 2
guard_holdout = 0.30
guard_min_wrong = 3
guard_seed = 0                    # the hold-out's random.Random seed (G0: settled as 0, prereg section 3)
guard_colour_features = "params"  # "params" | "off"
auto_exception = true
priorities = true
max_rules_per_group = 4
trusted_min_cases = 20
axiom_min_cases = 60
axiom_min_levels = 2

[carry]                           # S4
fit_moves_offline = 300
online_min_cases = 10
online_max_wait = 1000
noop_min_clicks = 20
roles_in_bind = true
repair_calls = 1

[act]                             # S5 (online)
prune = true
probe = true
hints = true
imagine = false                   # on only after its M3 build and precondition (section 7.3)
contact = false
progress = false
alpha = 0.1
beta = 2.0
gamma = 1.0
probe_share = 0.05
probe_moves = 30
hint_drop_moves = 2000
w = [1.0, 1.0, 2.0, 1.0]          # w1 changed, w2 new position, w3 goal progress, w4 already seen
imagine_depth = 4
iw_prune = true
contact_max_steps = 30
override_cap_run = 10000
override_stall = 500

[schedule]                        # H2 (online)
warmup_moves = 2000
contradictions_before_repair = 3
stall_coverage = 0.80
requests = 16
k = 2
completions = 48
tokens = 400000
sleep_mode = false

[templates]                       # H3
enabled = false                   # true only in GB+T arms
catalog = "artifacts/glassbox_templates_v1.jsonl"
search_budget_s = 240
max_templates = 60

[show]                            # S6
cases_per_flag = 50
flags = ["WRONG", "NEAR", "UNCLAIMED", "CONFLICT", "GUARD-FIXED", "DEMOTED",
         "PRUNED-BUT-CHANGED", "IMAGINED-MISMATCH", "PROBE", "LEVEL-UP"]
png_dpi = 200
```

## Appendix D. Outline of `docs/3-glassbox/glassbox-prereg.md`

| Section | Content | Registered by |
|---|---|---|
| 1 | v2 is closed (Appendix A's text) | Fri 16 Oct |
| 2 | Game tiers, copied unchanged from v2's section 2 (`tiers.py`) | Fri 16 Oct |
| 3 | G0: what is run, and the expectation (§6.3) | before Tue 20 Oct |
| 4 | G1: what is held equal; primary; safety; reported numbers; ablations; per-game expectations; the config hash | before Thu 22 Oct |
| 5 | The offline counterfactual and G2 | before Tue 27 Oct |
| 6 | G3, with the template catalog's registry entry and hash | before Fri 6 Nov |
| 7 | G4, with the frozen configuration's hash | before Mon 16 Nov |
| 8 | Honesty rules (v2's, plus §6.4's new one) | Fri 16 Oct |
| 9 | Failure taxonomy: v1's and v2's flags, plus *perception gap* (closure below 50% on a game), *guard overfit* (a guard that fails its hold-out or the next level), *imagined mismatch*, *template coincidence* (a template trusted on a held-out game's training level but wrong at T1) | Fri 16 Oct |
| 10 | Frontier showcase limits (v2's section 7.2, unchanged) | Fri 16 Oct |
| 11 | Changes after registration (dated, with reasons) | as needed |

