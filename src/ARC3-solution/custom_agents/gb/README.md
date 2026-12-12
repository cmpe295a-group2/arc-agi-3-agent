# Glassbox (`custom_agents/gb/`)

Goose explores. A local LLM writes small rules about the game from Goose's own
moves. Each rule is checked against every recorded move, and only checked rules
are allowed to steer Goose. Plan: [`docs/3-glassbox/glassbox-plan.md`](../../docs/3-glassbox/glassbox-plan.md).

**One stage per file, numbered in the order the data flows.** Each stage reads
files and writes files into its own folder of the run
(`results/glassbox/<run>/<stage>/`), so you can change one stage and re-run it
and the stages after it, without touching the ones before.

## The stages, and the problem each one fixes

| Step | File | The problem it fixes | What it does | LLM? | Judged by |
|---|---|---|---|---|---|
| **S0 MASK** | `s0_mask.py` | The decoration mask misses the last cells of a bar (they change once per attempt, late), so the same screen seems to end two ways and every rule there is refused trust (G0, m0r0) | Rebuilds each level's evidence from the recording with each bar in the mask run to the screen's edges; off, it is CP1's evidence exactly | no | G0b |
| **S1 SEE** | `s1_see.py` | The LLM must work out from pictures what moved and what blocked it, and we can't tell "couldn't see it" from "couldn't write it" | Finds objects, matches them before and after, lists relations (touching, what's ahead), and checks whether that description rebuilds the after-screen (**closure**) | no | G1 |
| **H1 VOCAB** | `h1_vocab.py` | Rules are long raw numpy with boundary bugs; 44% of CP1's answers ran out of room | Ten tested grid primitives (`translate`, `is_blocked`, `recolour`…) the rules may call | no | G1 |
| **S2 WRITE** | `s2_write.py` | One rule tried to explain several mechanisms at once | Asks the LLM for one mechanism per rule, with S1's facts and H1's primitives in the prompt | **yes** | G1 |
| S2 POOL | `s2_pool.py` | Each S2 run starts from scratch, so it loses rules an earlier run found (G1: ft09's red-click rule) | Pools finished runs' candidates on the same evidence into a new run; S3 and S4 then choose and carry the book by CP1's procedure | no | (exploratory) |
| **S3 CHECK** | `s3_check.py`, `s3_guards.py` | Near-miss rules (90–99.8% right) only became exact by covering less | Replays every rule; a **guard fitter** learns when a rule fails and splits it into a narrowed rule and an exception (priorities and trust tiers: not built) | no | G0, G1 |
| **S4 CARRY** | `s4_carry.py` | Each new level needs its rules re-fitted, and at first it has little evidence (vc33) | Re-binds rules to the new level by search; waits for enough evidence online | no | G1 |
| **S5 ACT** | `s5_act.py` | Rules have never been used online: Goose still spends moves on actions known to do nothing | Soft-prunes known no-ops and follows goal hints. Not built: probes, IMAGINE, contact goals (the last two dropped 2 Nov) | no | G2, G4 |
| H2 SCHEDULER | *not built* (no file) | An LLM call takes 1–2 minutes; it must come at useful moments, within a budget, and keep runs reproducible | Planned: event triggers (warm-up, level-up, surprise, stall) and a fixed budget. No LLM runs online, so nothing needed scheduling | (would decide) | — |
| **H3 TEMPLATES** | `h3_templates.py` | Every new game starts from zero rules | Tries rules learned on dev games on a new game, by re-binding, before asking the LLM | no | G3 |
| **S6 SHOW** | `s6_show.py` | The numbers are spread over many files, and you can't see a prediction next to what happened | One offline page per run: a funnel per game, a panel per stage, a move-by-move case viewer | no | (reads only) |

Inherited, not new: `core/` is Rulebook v2's checking machinery, copied
(see `core/__init__.py`). `artifacts.py` is the plumbing that keeps stages
separate. `cp1_import.py` re-runs Rulebook v2's CP1 with `core/` and writes it
as Glassbox artifacts: it proves the copy still gives CP1's numbers, and it is
S6's first data.

## Where things are

| | Path |
|---|---|
| Settings, one section per stage | `experiments/glassbox/glassbox.toml` |
| Commands, one per stage | `experiments/glassbox/gb.mk` (included by the root Makefile: `make gb-help`) |
| The offline driver | `tools/gb_offline.py`: `--import-cp1`, or `--stage` with one of mask, see, pool, write, check, carry, guards, replay, templates, catalog, show |
| Online runs (GB, GB-free, A0-fresh) | `tools/gb_sweep.py`, through `make gb-online`, `gb-g2`, `gb-dev2` and `gb-g4`; `make gb-status`, `gb-pause` and `gb-stop` watch, pause or stop a sweep. The agent hook is `EVAL_GB=1` in `custom_agents/action.py` |
| A run's files | `results/glassbox/<run>/` (offline), `results/runs/<ts>/<game>/glassbox/` (online) |
| Tests | `tests/test_gb_*.py` |
| Gates, registered before each run | `docs/3-glassbox/glassbox-prereg.md` |

## Status

| Piece | State |
|---|---|
| `core/`, `artifacts.py`, `cp1_import.py` | built 16 Oct; `cp1_import.py` recomputes all 437 of CP1's registered numbers on its 8 games (`tests/test_gb_regression.py`) |
| S0 MASK | built 16 Oct; off, it rebuilds CP1's evidence exactly; on, m0r0's conflicting cases go from 13 to 0 and tu93's from 11 to 0 |
| S1 SEE | built 16 Oct (version 3) |
| H1 VOCAB | built 16-17 Oct: ten primitives; registered as `glassbox_vocab_v1`, frozen |
| S2 WRITE, S2 POOL | built 17 and 18 Oct; run in G1 and for the pooled book |
| S3 CHECK and its guard fitter | built 16 Oct; the fitter's run on CP1's candidates was G0, which rescued nothing |
| S4 CARRY | built 16-18 Oct; re-binding on every later level added 2 Nov |
| S5 ACT | v1 built 18 Oct and run in G2 (failed); v2 built 3 Nov and run in dev sweep 2 (passed, 72 against 67) and G4 (passed its rule inside the noise, 110 against 101) |
| H3 TEMPLATES | built 2 Nov: 40 templates, registered as `glassbox_templates_v1`; G3 failed, 0 of 792 tries adopted |
| S6 SHOW | v0 built 16 Oct: `make gb-report RUN=<name>` |
| Not built | S3's priorities and trust tiers, S4's repair calls, S5's probes, H2 SCHEDULER; their settings in `glassbox.toml` are marked `[unread]` |

Tests: `tests/test_gb_*.py`. Write-ups: [docs/3-glassbox/](../../docs/3-glassbox/).
