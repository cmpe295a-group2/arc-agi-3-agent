# Documentation

The write-ups, in the order the work happened. A registered test has a page written before
its first run and a results page after it. The [README](../README.md) has the summary,
[usage.md](usage.md) explains how to run things, and [reports/](reports/) holds the
figures and the notes for the final report.

| Folder | What it covers |
|---|---|
| [1-goose-upgrades](1-goose-upgrades/) | upgrades to the exploring agent itself; no LLM |
| [2-llm-history](2-llm-history/) | earlier LLM methods and why each one stopped (code frozen in `legacy/`) |
| [3-glassbox](3-glassbox/) | Goose steered by rules an LLM writes and the repo replay-checks |
| [4-knowledge-planner](4-knowledge-planner/) | a groupmate's planner for the levels after the first; no LLM |
| [reports](reports/) | the figures, one row per run ([runs.csv](reports/runs.csv)), the report's notes ([report-notes.md](reports/report-notes.md)) |

Unless a row says otherwise, levels are summed over the 25 public games: 3 seeds x 100,000
actions a game up to G4, and 1 to 3 seeds x 5,000 actions from upgrade screen 3 on. Some
rows (the dev sweeps, G2, A0 run again, the carry test) used fewer games; their pages say
which.

## 1. Goose upgrades

| Step | Date | Result | Pages |
|---|---|---|---|
| Novelty label | 15-22 Sep | **adopted**: 79 levels against 54 | [plan](1-goose-upgrades/plan-B-goose-novelty.md), [dev sweep](1-goose-upgrades/plan-B-dev-sweep-results.md), [confirm](1-goose-upgrades/plan-B-confirm-sweep-results.md) |
| Return map | 23-25 Sep | dev pass (45 against 32); not adopted alone | [plan](1-goose-upgrades/option-1-return-map.md), [dev](1-goose-upgrades/option-1-dev-results.md), [confirm](1-goose-upgrades/option-1-confirm-results.md) |
| Upgrade screen, two rounds | 25-26 Sep | winners: bars, map_gated, attempt | [round 1](1-goose-upgrades/upgrade-screen.md) ([results](1-goose-upgrades/upgrade-screen-results.md)), [round 2](1-goose-upgrades/upgrade-screen2.md) ([results](1-goose-upgrades/upgrade-screen2-results.md)) |
| Upgrade confirm (`mb_gated_att`) | 27-28 Sep | **adopted**: 112 against 79; the same code made 101 on 7-8 Nov | [plan](1-goose-upgrades/upgrade-confirm.md), [results](1-goose-upgrades/upgrade-confirm-results.md) |
| Input probes | 10 Nov | a reset watchdog and ACTION7 have little to act on | [probes](1-goose-upgrades/input-probes.md) |
| Carry between levels | 12-13 Nov | **failed** its registered test: later levels no sooner (23 races against 22) | [design](1-goose-upgrades/carry-inside-goose.md), [results](1-goose-upgrades/carry-results.md) |
| Upgrade screen 3 (`SOT`) | 16-17 Nov | exploratory: 22 against 15 at seed 0; then **`SOT` beat the adopted Goose** in two registered tests: the final ladder (section 4) and its confirm (below) | [plan](1-goose-upgrades/upgrade-screen3.md), [results](1-goose-upgrades/upgrade-screen3-results.md) |
| `SOT` confirm | 5 Dec | registered: **`SOT` confirmed**, 62 against 46 on seeds 23 to 25; without the extra training (`SO`) 65, with no rule | [test](1-goose-upgrades/sot-confirm-test.md), [results](1-goose-upgrades/sot-confirm-results.md) |

## 2. Earlier LLM methods

| Method | Result | What it taught | Pages |
|---|---|---|---|
| Judge and heuristics (semester 1) | at chance; never beat a one-line rule | judging single moves does not help | [README](../legacy/llm_track/README.md) |
| Coach | 21 hits against 21.2 expected by chance | advice from a text summary is not enough | [plan](2-llm-history/plan-A-llm-advisor.md), [Coach](2-llm-history/llm-coach.md), [results](2-llm-history/coach-probe-results.md) |
| Rulebook v1 | 2 of 8 games; rules did not carry to the next level | replay checking works; rules must carry | [plan](2-llm-history/llm-rulebook.md), [Stage A](2-llm-history/rulebook-stageA.md), [Tier 0a](2-llm-history/rulebook-tier0a.md) |
| Rulebook v2 | 2 of 8 games; 0.0% wrong after re-fitting | carrying is fixed; too few exact rules | [plan](2-llm-history/rulebook-v2.md), [pre-registration](2-llm-history/rulebook-v2-prereg.md), [CP0](2-llm-history/rulebook-v2-cp0-results.md), [CP1](2-llm-history/rulebook-v2-cp1-results.md) |

## 3. Glassbox

Glassbox is split into stages, each fixing one problem
([custom_agents/gb/README.md](../custom_agents/gb/README.md)). The
[plan](3-glassbox/glassbox-plan.md) explains them; the
[pre-registration](3-glassbox/glassbox-prereg.md) holds every rule, written before each run.

| Test | Date | Result | Page |
|---|---|---|---|
| G0, G0b | 16 Oct | near-miss rules came from a gap in the mask; masking whole progress bars fixed it (m0r0 0% to 53.5%) | [G0](3-glassbox/g0-guard-rescue.md), [G0b](3-glassbox/g0b-bar-mask.md) |
| G1 | 17 Oct | **failed**: 3 of 8 games above G0b, 5 needed | [G1](3-glassbox/g1-offline-rules.md) |
| Pooled book | 18 Oct | exploratory: never below the better of its two sources | [pool](3-glassbox/pool-g0b-g1.md) |
| Counterfactual | 18 Oct | carried no-op rules would have covered 60.1% of vc33's moves and 22.9% of ft09's | [counterfactual](3-glassbox/cf-counterfactual.md) |
| G2 | 18-19 Oct | **failed**: 34 levels against 37; the LLM-free arm 35 | [G2](3-glassbox/g2-online.md) |
| Adopted Goose run again | 19 Oct | 33 against its own 37: the noise is about 2.6 levels per 16 runs | [A0 again](3-glassbox/a0-fresh.md) |
| dc22 no-op rules; rules on later levels | 2 Nov | exploratory | [dc22](3-glassbox/dc22-noop-check.md), [later levels](3-glassbox/carry-later-levels.md) |
| G3 | 2-3 Nov | **failed**: 0 of 792 template tries adopted on held-out games | [G3](3-glassbox/g3-templates.md) |
| S5 v2 check | 3 Nov | exploratory: the replay matches what the runs carry | [S5 v2](3-glassbox/s5-v2.md) |
| Dev sweep 2 | 4-5 Nov | **passed**: 72 against 67 (about 1.6 standard deviations) | [dev sweep 2](3-glassbox/dev-sweep-2.md) |
| G4, the confirm | 7-8 Nov | **passed its rule**: 110 against 101, inside the noise (about 1.1 standard deviations) | [G4](3-glassbox/g4-confirm.md) |
| Time to level | 10 Nov | exploratory lead (36 against 17) that the registered carry test did not repeat | [time to level](3-glassbox/time-to-level.md) |
| The funnel | 12 Nov | seeing 83%, admitted rules 57%, whole screen 28% (held out: 78%, 40%, 5%) | [funnel](3-glassbox/funnel.md) |

## 4. Knowledge Planner

Goose plays level 1. Each time a level is cleared, the planner learns what is clickable,
what a click does and which rule holds only on the solved board, then plans the next level
to that rule.
It is a groupmate's agent (their E20), run unedited through a bridge
(`custom_agents/kp_bridge.py`). Every run is at 5,000 actions; the planner runs on top of
Goose with upgrade screen 3's upgrades (`SOT`).

| Step | Date | Result | Page |
|---|---|---|---|
| Plan | 19 Nov | method, phases, the test's draft | [plan](4-knowledge-planner/kp-plan.md) |
| Phase 0, bridge, offline | 19 Nov | wins ft09 and reaches lp85 level 4 from Goose's recordings; never starts on cd82, dc22, m0r0, vc33 | [phase 0](4-knowledge-planner/kp-phase0.md), [bridge](4-knowledge-planner/kp-bridge-check.md), [offline](4-knowledge-planner/kp-offline-dev.md) |
| Dev sweep | 19 Nov | exploratory: 36 against 20 | [dev sweep](4-knowledge-planner/kp-dev-sweep.md) |
| The planner's test | 19 Nov | **passed**: 62 against 44 and 47 (+18 against a bar of 10), all on ft09 and lp85 | [test](4-knowledge-planner/kp-test.md), [results](4-knowledge-planner/kp-results.md) |
| Ladder of four agents | 20 Nov | exploratory: 8.5, 16.0, 22.0, 31.0 levels a seed | [ladder](4-knowledge-planner/kp-ladder.md) |
| The explorer (E21) | 20 Nov | registered test **inside the noise**: 59 against 58 and 57 | [explorer](4-knowledge-planner/kp-explorer.md), [test](4-knowledge-planner/kp-explorer-test.md), [results](4-knowledge-planner/kp-explorer-results.md) |
| Repairs | 20-21 Nov | registered test **passed**: 67 against 59 and 60, mostly lp85 | [repairs](4-knowledge-planner/kp-fixes.md), [test](4-knowledge-planner/kp-fixes-test.md), [results](4-knowledge-planner/kp-fixes-results.md) |
| Final ladder | 4-5 Dec | registered: **`SOT` beat the adopted Goose**, 40 against 31. The five agents side by side: 8.0, 15.5, 20.0, 31.5 and 33.0 levels a seed | [test](4-knowledge-planner/kp-final-test.md), [results](4-knowledge-planner/kp-final-results.md) |

## Notes

- Ideas not built yet are in [future/](../future/README.md).
- Older pages cite paths as they were when written:

  | Cited as | Now |
  |---|---|
  | `docs/plans/` | the numbered folders here |
  | `custom_agents/wm/` | `legacy/rulebook/wm/` (copied to `custom_agents/gb/core/`) |
  | `experiments/upgrade_*`, `experiments/rulebook/` | `legacy/goose_experiments/`, `legacy/rulebook/experiments/` |
  | `CLAUDE.md` | the team's working notes (not published) |

- `2-llm-history/plan update.docx` is the outside review of 14 Oct 2026 that
  `rulebook-v2.md` answers in its section 10.5.
