# Tools: checks, verdicts and offline drivers

Commands that read finished runs or recordings, or check the code; most need no GPU. Two
also run the agent: `cpu_check.py` (on the CPU) and `gb_sweep.py` (Glassbox's online
sweeps, on the GPU). The other launchers are in [`experiments/`](../experiments/README.md)
and the root `Makefile`. Each tool's first lines say what it is for and how to call it.

## For any agent

| File | What it answers | Needs |
|---|---|---|
| `cpu_check.py` | Did a code change leave the agent's moves alone? Records 2,000 moves on the CPU before and after and compares them move for move | CPU, about 20 min a run |
| `paired_compare.py` | Which of two arms completed more levels, pair by pair, under a rule fixed before the runs (`--rule adopt`, `dev` or `confirm`) | finished runs |
| `levels_by_budget.py` | When did the levels come: levels by action budget, AULC, and which arm finished each level in fewer actions. No verdict | finished runs |
| `frozen_moves.py` | How long did a run sit on a screen that no move changed? | finished runs |
| `probe_engine.py` | What does the local engine give that Goose does not use: frames per move, what ACTION7 does | CPU |
| `artifacts.py` | Freeze and verify the registered artifacts (`artifacts/registry.json`) | CPU |

## Glassbox

| File | What it is | Needs |
|---|---|---|
| `gb_offline.py` | The offline driver: one command per stage, files in, files out (`make gb-help`) | the LLM server for S2 WRITE only |
| `gb_sweep.py` | The online runs: Goose with S5's guide, without it, and the adopted Goose again | GPU |
| `gb_gate.py` | A gate's verdict from a finished run, as its pre-registration section defines it | finished runs |
| `gb_funnel.py` | The funnel: what each stage did on each game, side by side | finished runs |

## Knowledge Planner

| File | What it is | Needs |
|---|---|---|
| `kp_offline.py` | Where the planner and the explorer work and where they do not, from recordings: `takeover`, `induct`, `funnel` | CPU |

Write-ups: [`docs/`](../docs/README.md). Figures of the whole project are
drawn by `docs/reports/make_impact_charts.py`; figures of several agents at
one budget by `experiments/kp/ladder_chart.py`.
