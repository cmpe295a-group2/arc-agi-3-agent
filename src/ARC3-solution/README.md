# ARC3-solution

Team B's work on [ARC-AGI-3](https://arcprize.org/arc-agi/3/) (ARC Prize 2026). We start
from [StochasticGoose](https://github.com/DriesSmit/ARC3-solution), an exploring agent by
Dries Smit at Tufa Labs, and ask two questions: how far can better exploration go on its
own, and does a local LLM that writes rules about a game, each checked against recorded
play, add to it?

Results are levels completed on the 25 public games (183 levels in all) within a fixed
budget of actions per game. Each main step was judged by a rule written down before its
confirming run; a result marked exploratory had no such rule.

## Results

![Levels completed on the 25 public games at each step](docs/reports/impact_levels.png)

**With the full budget** (100,000 actions a game; levels summed over 3 seeds):

| Agent | What it adds | Levels | Verdict |
|---|---|---|---|
| Goose | the baseline: a small CNN that learns which moves change the screen | 54 | baseline |
| + novelty label | learns which moves reach a screen not seen before on the level | 79 | adopted |
| Adopted Goose (`mb_gated_att`) | a return map, masked progress bars, map gating, credit within an attempt | 112 (101 when run again) | adopted |
| + Glassbox guide | rules a local LLM wrote from Goose's recordings, each replay-checked | 110 (the adopted Goose 101 in the same sweep) | passed its rule, inside the noise |

**In the first 5,000 actions** (levels a seed in the final ladder, which ran all five
agents on the same 25 games and seeds 21 and 22; nothing after the adopted Goose has been
adopted):

| Agent | What it adds | Levels a seed | Verdict |
|---|---|---|---|
| Goose | | 8.0 | baseline |
| Adopted Goose | | 15.5 | |
| + three upgrades (`SOT`) | a bandit over map schedules, clicks chosen by shape, more training | 20.0 | passed twice: 40 against the adopted Goose's 31 (seeds 21, 22), and 62 against 46 in its confirm (seeds 23-25) |
| + Knowledge Planner | a groupmate's planner for the levels after the first | 31.5 | passed in its own test: 62 against 44 and 47 (seeds 11, 12), all on ft09 and lp85 |
| + explorer and six repairs | the groupmate's explorer on the later levels of games with keys; four repairs to the planner, two to the explorer | 33.0 | the explorer alone stayed inside the noise (59 against 58 and 57); with the repairs, passed (67 against 59 and 60), mostly lp85 |

What we found:

- **Exploration did most of the work.** Two rounds of upgrades took Goose from 54 to 79 to
  101-112 levels. The same adopted code made 112 levels in one sweep and 101 in another,
  which is the size of the run-to-run noise. A third round (`SOT`) beat the adopted Goose
  at 5,000 actions in two tests registered first (40 levels against 31, then 62 against 46).
  In the second, the same upgrades without the extra training made 65 at the adopted
  Goose's speed (no rule).
- **The LLM's rules did not add levels.** Glassbox passed its pre-registered confirm (110
  levels against 101) inside the noise, and the guide's LLM-free part, tested alone, did
  not reach later levels sooner (it was faster on 23 levels, the plain agent on 22). The
  rules were lost at writing, not at seeing: the seeing stage describes 83% of a level's
  changes, admitted rules predict 57% of them, and the full rule book gets the whole
  screen right on 28% (5% on held-out games).
- **The planner wins the two games it was built on.** A groupmate's planner, run behind
  Goose, wins ft09 178 actions after Goose clears its first level and, with six repairs,
  wins lp85. It makes no move on the other 23 games.

Limits: only the 25 public games were played ("held out" is our own split); the steps from
upgrade screen 3 (16 Nov) on were tested at 5,000 actions, 5% of the earlier budget; GPU
runs are not reproducible run to run, so results are compared across seeds. September's
totals (54, 79, 112) are each one level short, because a won run's last level was not
recorded. The full list of limits is in
[report-notes.md, section 7](docs/reports/report-notes.md#7-limits); every test with its
noise bar is in section 4, and the costs are in section 6.

## Repository layout

| Folder | What is in it |
|---|---|
| [`custom_agents/`](custom_agents/README.md) | the agents: Goose and its upgrades, Glassbox (`gb/`), the planner bridge |
| [`experiments/`](experiments/README.md) | launchers and settings for each test |
| [`tools/`](tools/README.md) | scoring, verdicts and offline drivers |
| [`docs/`](docs/README.md) | the write-ups in the order things happened, and the report's figures (`docs/reports/`) |
| [`legacy/`](legacy/README.md) | earlier methods that stopped at their tests, and the launchers of finished Goose experiments (frozen) |
| [`future/`](future/README.md) | ideas not built or not fully tested |
| `artifacts/` | frozen inputs checked by hash: Glassbox's rule book and templates (`registry.json`) |
| `tests/` | the test suite |

At the top level: `run_local.py` plays one agent on one game, `benchmark.py` defines the
frozen test suites, `compute_metrics.py` and `analyze_curves.py` score runs, and
`make help` lists every command.

## Quickstart

Needs Linux or WSL2 (Ubuntu), an NVIDIA GPU, [`uv`](https://docs.astral.sh/uv/) and `make`.
Local runs need no API key; the first run of each game downloads it.

```bash
git clone --recurse-submodules https://github.com/sauerpatchkid/ARC3-solution.git
cd ARC3-solution
make install
uv pip install arc-agi==0.9.9  # the local game engine, installed on its own
make check                    # dependencies, agents, isolation
make bench-fg SUITE=smoke     # about 30 seconds, end to end
```

Then play the adopted Goose on one game:

```bash
EVAL_SEED=0 EVAL_MAX_ACTIONS=5000 PYTHONHASHSEED=0 \
    uv run python run_local.py --game ft09 --agent mb_gated_att
```

[docs/usage.md](docs/usage.md) covers adding your own agent, the benchmark suites, the
`EVAL_*` switches and scoring. [CONTRIBUTING.md](CONTRIBUTING.md) has the rules for changing
shared code.

## Reproducing the figures and verdicts

Run output lives under `results/`, which is not in git. One row per run (1,963 runs: the
14 registered online tests, upgrade screen 3, the 20 Nov ladder and A0 run again), with the
action at which each level was completed, is in [docs/reports/runs.csv](docs/reports/runs.csv).
From a machine that has the runs:

```bash
uv run python docs/reports/make_impact_charts.py    # the four figures in docs/reports/
uv run python docs/reports/make_runs_table.py       # runs.csv
uv run python tools/paired_compare.py --base <manifest>:<arm> --new <manifest>:<arm> --rule confirm
```

## Credits

- StochasticGoose, the agent this work builds on, is by Dries Smit (lead developer) at
  Tufa Labs, with Jack Cole as adviser and reviewer:
  [github.com/DriesSmit/ARC3-solution](https://github.com/DriesSmit/ARC3-solution). This
  repository is a fork of it.
- The harness in `ARC-AGI-3-Agents/` is ARC Prize's (a git submodule, MIT licence).
- The Knowledge Planner and its explorer (`custom_agents/kp_ref/`) are a Team B
  groupmate's code, kept unedited and run through a bridge.

Neither this repository nor the upstream one has a licence file.
