# Experiments: launchers and settings

What starts a run, and the settings a run loads, one folder per part of the project. The
agents are in [`custom_agents/`](../custom_agents/README.md), the scoring and verdict tools
in [`tools/`](../tools/README.md) (which also holds Glassbox's sweep launcher,
`gb_sweep.py`), and the launchers of the finished Goose experiments (Plan B, the return
map, the first two upgrade screens, the confirm) in `legacy/goose_experiments/`.

The run launchers (`goose/carry_test.sh`, `goose/screen3.py`, `kp/kp_test.py`) start
detached and can be paused and resumed; `screen3.py` and `kp_test.py` print their plan
first. A 25-game sweep holds the GPU for hours.

## `goose/`: Goose upgrades

| File | What it is | Write-up |
|---|---|---|
| `carry_test.sh` | The carry test (12-13 Nov): `start`, `status`, `pause`, `resume`, `verdict` | [`carry-results.md`](../docs/1-goose-upgrades/carry-results.md) |
| `screen3.py` | Upgrade screen 3 (16-17 Nov), three upgrades alone and combined: `plan`, `smoke`, `start`, `status`, `pause`, `resume`, `report` | [`upgrade-screen3.md`](../docs/1-goose-upgrades/upgrade-screen3.md) |
| `screen3_report.py` | Its tables, read from the screen's manifest | [`upgrade-screen3-results.md`](../docs/1-goose-upgrades/upgrade-screen3-results.md) |
| `../kp/kp_test.py` with `SOTCONF=1` | The SOT confirm (registered 4 Dec, run 5 Dec), run by the planner's launcher | [`sot-confirm-test.md`](../docs/1-goose-upgrades/sot-confirm-test.md) |

## `glassbox/`: Glassbox

| File | What it is |
|---|---|
| `glassbox.toml` | Every Glassbox setting, one section per stage. Its hash is registered, so settings are added, never edited (`make gb-config`) |
| `gb.mk` | The `make gb-*` targets, one per stage (`make gb-help`) |

## `kp/`: the Knowledge Planner

| File | What it is | Write-up |
|---|---|---|
| `kp_test.py` | The launcher of every Knowledge Planner run set: `plan`, `smoke`, `start`, `status`, `pause`, `resume`, `verdict`. An environment variable before the command picks the run set (the table below) | [`kp-test.md`](../docs/4-knowledge-planner/kp-test.md) |
| `kp.toml` | The planner's settings: the groupmate's E20 as received (arm `SOT-KP`) | [`kp-plan.md`](../docs/4-knowledge-planner/kp-plan.md) |
| `kp_e21.toml` | The same with the explorer E21 on games with keys (arm `SOT-KP21`) | [`kp-explorer.md`](../docs/4-knowledge-planner/kp-explorer.md) |
| `kp_fix.toml` | The same with six repairs switched on (arm `SOT-KP21F`) | [`kp-fixes.md`](../docs/4-knowledge-planner/kp-fixes.md) |
| `kp_fix_l1.toml` | The same with the explorer on level 1 too (arm `SOT-KP21X`) | [`kp-fixes.md`](../docs/4-knowledge-planner/kp-fixes.md) |
| `kp_verdict.py` | The rule of the planner's test | [`kp-results.md`](../docs/4-knowledge-planner/kp-results.md) |
| `kp_explorer_verdict.py` | The two rules of the explorer's test | [`kp-explorer-results.md`](../docs/4-knowledge-planner/kp-explorer-results.md) |
| `kp_fix_verdict.py` | The rule of the repairs' test | [`kp-fixes-results.md`](../docs/4-knowledge-planner/kp-fixes-results.md) |
| `run_reference.py` | The groupmate's agents in their own harness: `repro`, `replay-check`, `prefix` (CPU) | [`kp-phase0.md`](../docs/4-knowledge-planner/kp-phase0.md) |
| `explorer_probe.py` | The groupmate's keyboard agents after Goose's level 1, from recordings (CPU) | [`kp-explorer.md`](../docs/4-knowledge-planner/kp-explorer.md) |
| `ladder_chart.py` | One figure of several agents at the same budget: a column per agent, a line per agent | [`kp-ladder.md`](../docs/4-knowledge-planner/kp-ladder.md) |
| `sweep_table.py` | The same runs as tables; `--by-game` gives one row per game | [`kp-ladder.md`](../docs/4-knowledge-planner/kp-ladder.md) |
| `rhae_table.py` | Scores the planner's levels with the benchmark's own scorer (RHAE, from the `arc_agi` package), with and without the technical report's 5x cut-off (CPU) | [`kp-results.md`](../docs/4-knowledge-planner/kp-results.md) |

The run sets of `kp_test.py`, all at 5,000 actions a run:

| Prefix | Run set | Runs | State |
|---|---|---|---|
| (none) | The planner's registered test: `SOT`, `SOT-KP`, `SOT` again, 25 games x seeds 11, 12 | 150 | finished 19 Nov: clears the noise |
| `DEV=1` | The planner's dev sweep, 7 dev games x seeds 14, 15 | 28 | finished 19 Nov |
| `LADDER=1` | The baseline and the adopted Goose on the test's seeds | 100 | finished 20 Nov |
| `E21=1` | The explorer's dev sweep, the ten dev and seen games x seeds 11, 12 | 40 | finished 20 Nov |
| `E21TEST=1` | The explorer's registered test, 25 games x seeds 16, 17 | 150 | finished 20 Nov: inside the noise |
| `FIX=1` | The repairs' dev sweep, the ten dev and seen games x seeds 11, 12 | 40 | finished 21 Nov |
| `FIXTEST=1` | The repairs' registered test, 25 games x seeds 18, 19 | 150 | finished 21 Nov: clears the noise |
| `FINAL=1` | The final ladder (registered): `goose`, `adopted`, `SOT`, `SOT-KP`, `SOT-KP21F`, 25 games x seeds 21, 22 | 250 | finished 5 Dec: `SOT` beats the adopted Goose |
| `SOTCONF=1` | The SOT confirm (registered): `adopted`, `SO` (`SOT` without the extra training), `SOT`, 25 games x seeds 23, 24, 25 | 225 | finished 5 Dec: `SOT` confirmed |

A finished registered test is not run again: its `verdict` prints the same
page (with `FINAL=1` or `SOTCONF=1` it refuses and names the page). A new run on the held-out games needs its own entry in the
pre-registration first (`docs/3-glassbox/glassbox-prereg.md`, section 11).

## `llm/`: the local LLM server

| File | What it is |
|---|---|
| `serve.sh` | Starts the server Glassbox's S2 WRITE calls: Qwen3.8-27B (AWQ INT4) on port 8018. It takes about 90% of the GPU |
| `make_env.sh`, `requirements-llm.txt` | Build `.venv-llm`, the server's own environment, kept apart from the baseline's pinned torch |
