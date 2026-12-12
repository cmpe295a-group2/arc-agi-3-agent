# Agents (`custom_agents/`)

Every agent lives here: Goose and its upgrades (the files in this folder), Glassbox
(`gb/`, with its own [README](gb/README.md)) and the bridge to the Knowledge Planner
(`kp_bridge.py`, `kp_fixes.py`, `kp_ref/`).

## Goose and its upgrades

Goose is StochasticGoose, by Dries Smit at Tufa Labs
([upstream](https://github.com/DriesSmit/ARC3-solution)): a small CNN that learns, while it
plays, which moves do something, and samples its moves from that prediction. Each upgrade
sits behind its own switch, off by default, so `--agent goose` with no flags is still the
semester-1 baseline.

| File | What it is | Switch | Result |
|---|---|---|---|
| `action.py` | Goose: the network, the sampler, the training step, the recording of every move | `--agent goose` | 54 levels |
| `canon.py` | novelty label: learn whether a move reached a screen not seen before on the level | `EVAL_LABEL=novel` | 79 levels, adopted |
| `return_map.py` | remember which move leads where; walk back to untried places when stuck | `EVAL_RETURN_MAP=1` | not adopted alone |
| `upgrades.py` | `bars` (progress bars masked), `attempt` (credit for a screen new this attempt), `map_gated` (walk back only while it pays), `deadclick` (a click that did nothing 4 times on a level is not chosen again; not adopted) | `EVAL_UPGRADES=bars,map_gated,attempt` | the first three adopted |
| `presets.py` | `mb_gated_att`, the adopted Goose: the switches above under one name | `--agent mb_gated_att` | 112 levels (101 when run again), adopted |
| `carry.py` | carry no-op colours and goal hints to the next level | `EVAL_UPGRADES=...,carry_noops,carry_hints` | failed its test |
| `upgrades.py` | `map_sched` (a bandit over five map schedules) and `objclick` (clicks chosen by shape) | `EVAL_UPGRADES=bars,map_sched,attempt,objclick` | with `train_more.py`, `SOT`: beat the adopted Goose at 5,000 actions in two registered tests; not adopted |
| `train_more.py` | train every N actions, with the newest moves in every batch | `EVAL_TRAIN_EVERY=1 EVAL_TRAIN_RECENT=16` | part of `SOT` (above); without it, `SO` made 65 levels to `SOT`'s 62 in the SOT confirm (no rule) |

Levels above are on the 25 public games x 3 seeds x 100,000 actions. Write-ups are in
[docs/1-goose-upgrades/](../docs/1-goose-upgrades/).

`action.py` hooks every feature in on tagged lines (`# [return-map]`, `# [upgrades]`,
`# [train]`, `# [gb]`, `# [kp]`); deleting a tag's lines removes that feature:
`sed -i '/\[upgrades\]/d' custom_agents/action.py`.

## The Knowledge Planner

A groupmate's planner for the levels after the first, run unedited behind Goose and off by
default. Its results are at 5,000 actions a run, 2 seeds. Write-ups:
[docs/4-knowledge-planner/](../docs/4-knowledge-planner/).

| File | What it is | Switch | Result |
|---|---|---|---|
| `kp_bridge.py` | loads the planner, shows it every screen, and sends its click when it has one; an error inside the planner switches it off for the run | `EVAL_KP=1` (settings: `experiments/kp/kp.toml`) | passed its test: 62 levels against 44 and 47, all on ft09 and lp85 |
| `kp_fixes.py` | nine small repairs to the planner and the explorer, made from outside their files, each behind its own setting | `experiments/kp/kp_fix.toml` switches six on | passed its test: 67 against 59 and 60, mostly lp85 |
| `kp_ref/` | the groupmate's files byte for byte: the planner (E18 to E20), the knowledge bank and the explorer E21. Never edited; a test checks their hashes | loaded by the bridge | E21's test stayed inside the noise |

## Shared pieces

| File | What it is |
|---|---|
| `__init__.py` | the agent registry: one line per agent; `--agent <name>` looks it up here |
| `TEMPLATE.py` | a working random agent with the whole interface wired up; copy it to start your own |
| `random_agent.py` | the matched random floor, uniform over the same actions Goose chooses from |
| `gridtools.py` | helpers for 64x64 screens (bars, blobs, objects) |
| `view_utils.py` | heatmap pictures (`EVAL_SAVE_VIS=1`) |

To add an agent: copy `TEMPLATE.py`, add one line to `REGISTRY` in `__init__.py`, and run
`make check` ([docs/usage.md](../docs/usage.md#add-your-own-agent)).
