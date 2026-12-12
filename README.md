# ARC-AGI-3 Five Agents

Five agents for the 25 official public demo games. Requires Python 3.12+. [ARC Prize tasks](https://arcprize.org/tasks)

[Final report (PDF)](docs/G07_Final_Report.pdf) · [Online demo](https://web.group7agent.workers.dev/report/)

## ARC3-solution (Glassbox)

For ARC Prize 2026, Team G07 built on StochasticGoose to test better exploration and rules written by a local LLM and checked against recorded moves. The experiments count levels completed across 25 public games with 183 levels in all. The team set the decision rule before each confirmatory run. [ARC3-solution `glassbox` branch](https://github.com/sauerpatchkid/ARC3-solution/tree/glassbox)

### Quickstart

From this repository's root, use Linux or WSL2 (Ubuntu) with `uv` and `make`. The published benchmarks used an NVIDIA GPU. Local runs download each game on first use and need no personal API key.

```bash
cd src/ARC3-solution
uv venv --no-project --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt arc-agi==0.9.9
source .venv/bin/activate
export UV_NO_PROJECT=1
make check
make bench-fg SUITE=smoke
```

Play `ft09` with the adopted Goose, then run it again with the frozen Glassbox rule book.

```bash
make local GAME=ft09 AGENT=mb_gated_att CAP=5000 SEED=0
EVAL_GB=1 EVAL_GB_BOOK="$PWD/artifacts/glassbox_book" \
    make local GAME=ft09 AGENT=mb_gated_att CAP=5000 SEED=0
```

The [usage guide](https://github.com/sauerpatchkid/ARC3-solution/blob/2ea1c43aac9214b9f99af0e7a2050964d29b150b/docs/usage.md) covers additional agents, benchmark suites, settings and scoring.

### Results

![Levels completed on the 25 public games at each step](https://raw.githubusercontent.com/sauerpatchkid/ARC3-solution/2ea1c43aac9214b9f99af0e7a2050964d29b150b/docs/reports/impact_levels.png)

**100,000 actions per game, summed across three seeds**

| Agent | Change | Levels |
| --- | --- | ---: |
| Goose | A small CNN learns which moves change the screen | 54 |
| Goose + novelty label | Learns which moves reach a new screen | 79 |
| Adopted Goose (`mb_gated_att`) | Adds a return map, masks progress bars, gates the map and assigns credit within an attempt | 112 (101 on a rerun) |
| Adopted Goose + Glassbox | Uses replay-checked rules to guide Goose | 110 |

**First 5,000 actions per game, mean across seeds 21 and 22**

| Agent | Levels per seed |
| --- | ---: |
| Goose | 8.0 |
| Adopted Goose | 15.5 |
| + map scheduling, shape-based clicks and more training (`SOT`) | 20.0 |
| + Knowledge Planner | 31.5 |
| + explorer and six fixes | 33.0 |

Better exploration accounted for most of the gains. The Glassbox result was within the variation across Goose reruns. The Knowledge Planner's gains came from `ft09` and `lp85`. The September totals (54, 79 and 112) each miss one completed level. [Report notes and limits](https://github.com/sauerpatchkid/ARC3-solution/blob/2ea1c43aac9214b9f99af0e7a2050964d29b150b/docs/reports/report-notes.md#7-limits)

### Repository layout

| Path in `src/ARC3-solution` | Contents |
| --- | --- |
| `custom_agents/` | Goose, Glassbox (`gb/`) and the Knowledge Planner bridge |
| `experiments/`, `tools/` | Experiment launchers, scoring and offline tools |
| `docs/` | Experiment notes, results and figures |
| `artifacts/`, `tests/` | Frozen rule book, templates and tests |
| `legacy/`, `future/` | Archived experiments and proposed work |

`run_local.py` plays one game, `benchmark.py` defines the suites, and `compute_metrics.py` and `analyze_curves.py` score the runs. Use `make help` or `make gb-help` for commands. [Contributing guide](https://github.com/sauerpatchkid/ARC3-solution/blob/2ea1c43aac9214b9f99af0e7a2050964d29b150b/CONTRIBUTING.md)

### Reproduce the report

From `src/ARC3-solution` with its environment active, rerun the full Glassbox comparison (G4). It schedules 150 runs across 25 games and three seeds. [G4 protocol and results](https://github.com/sauerpatchkid/ARC3-solution/blob/2ea1c43aac9214b9f99af0e7a2050964d29b150b/docs/3-glassbox/g4-confirm.md)

```bash
python tools/gb_sweep.py --run g4 --g4 --arms A0-fresh,GB --games all \
    --seeds 0,1,2 --cap 100000 --book "$PWD/artifacts/glassbox_book"
```

To regenerate the published figures and run table, put the original manifests and logs under `results/`. The checked-in table lists all 1,963 runs and when each level was completed. [Published run table](https://github.com/sauerpatchkid/ARC3-solution/blob/2ea1c43aac9214b9f99af0e7a2050964d29b150b/docs/reports/runs.csv) · [Experiment launchers](https://github.com/sauerpatchkid/ARC3-solution/blob/2ea1c43aac9214b9f99af0e7a2050964d29b150b/experiments/README.md)

```bash
python docs/reports/make_impact_charts.py
python docs/reports/make_runs_table.py
python tools/paired_compare.py \
    --base results/glassbox/g4/online/manifest.tsv:A0-fresh \
    --new results/glassbox/g4/online/manifest.tsv:GB --rule confirm
```

### Credits

Dries Smit led StochasticGoose at Tufa Labs, with Jack Cole as adviser and reviewer. ARC Prize provides the MIT-licensed harness. A member of Team G07 wrote the Knowledge Planner and its explorer. [StochasticGoose](https://github.com/DriesSmit/ARC3-solution)

## Run

Run these commands from the repository root in PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install .
arc-five play random --game ar25 --seed 1123691133 --cap 10000
```

On macOS or Linux, use `python3 -m venv .venv` and `source .venv/bin/activate` for setup.

To rerun the saved suite, omit `--game` and use the same seed and cap with each agent (`random`, `explore`, `hybrid`, `inkling`, and `bonsai`). Without `--seed`, each command picks one random seed for the games it runs. The default cap is 10,000 actions per level. Results and action journals go to `runs/<timestamp>-seed-<seed>/<agent>/<game>/`.

## Local models

Save the GGUF files in `models/`. Start one server at a time, then run `arc-five play inkling` or `arc-five play bonsai` from the activated Python environment.

- `inkling` uses Inkling 2 Mini UD-Q3_K_XL with Portfolio Review and object evidence. [GGUF](https://huggingface.co/unsloth/Inkling-2-Mini-GGUF/blob/main/Inkling-2-Mini-UD-Q3_K_XL.gguf) · [Unsloth server, b12631-mix](https://github.com/unslothai/llama.cpp/releases)
- `bonsai` uses Ternary Bonsai 2.5 27B Q2_0 with hypothesis tests. [GGUF](https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF/blob/main/Ternary-Bonsai-2.5-27B-Q2_0.gguf) · [llama.cpp server, b11556](https://github.com/ggml-org/llama.cpp/releases)

```console
llama-server --model models/Inkling-2-Mini-UD-Q3_K_XL.gguf --alias inkling-mini-ud-q3-k-xl --host 127.0.0.1 --port 8080 --ctx-size 6144 --parallel 1 --jinja
llama-server --model models/Ternary-Bonsai-2.5-27B-Q2_0.gguf --alias ternary-bonsai-2.5-27b-q2_0 --host 127.0.0.1 --port 8080 --ctx-size 6144 --parallel 1 --jinja
```

## Policy sources

- Hybrid state graph, object segmentation, and response-guided sampling. [BlindSquirrel](https://github.com/wd13ca/ARC-AGI-3-Agents/tree/641c00ef6b149527e5268927a664a6a6d6bb13fa) · [StochasticGoose](https://github.com/DriesSmit/ARC3-solution/tree/a6e77bbf90b5438d37f2d4d35b1c4825d769844d)
- Returning to visited states, extending inputs, and choosing among controllers. [Go-Explore](https://arxiv.org/abs/2004.12919) · [Temporally Extended Exploration](https://arxiv.org/abs/2006.01782) · [Agent57](https://arxiv.org/abs/2003.13350)
- Object changes and hypothesis tests against observations. [Tufa Labs Duck](https://github.com/Tufalabs/duck-harness/blob/main/ARC3-Inference/inference/agent/prompts.py) · [OPINE-World](https://arxiv.org/abs/2607.01531)
- Contingency probes and reversible effects. [Contingency Awareness](https://cdn.aaai.org/ojs/8321/8321-13-11849-1-2-20201228.pdf) · [Binary linear algebra](https://people.sc.fsu.edu/~jburkardt/classes/imps_2017/11_28/2690705.pdf)
- Intermediate-frame cues and context-retention research. [Kepler](https://arxiv.org/abs/2610.00834) · [OpenAI ARC-AGI-3 harness study](https://openai.com/index/how-two-settings-tripled-our-arc-agi-3-scores/)

See [third-party notices](THIRD_PARTY_LICENSES.txt).
