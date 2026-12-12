# The SOT confirm: results (5 Dec 2026)

**In one line.** `SOT` is confirmed at 5,000 actions: 62 levels against the
adopted Goose's 46 on 25 games x seeds 23, 24 and 25 (+16; of the 75 pairs of
a game and a seed, 19 better and 4 worse; no game worse on all three seeds).
Without the extra training, `SO` made 65 levels at the adopted Goose's speed,
where `SOT` takes 2.6 times as long per action; that comparison had no rule.
Nothing is adopted and no preset is created.

**Status.** Registered on 4 Dec, before any run
([`sot-confirm-test.md`](sot-confirm-test.md)). Run on 5 Dec from 01:21 to
05:31: 225 of 225 runs, none failed. Verdict by the registered command, run
once, on 5 Dec at 05:32. Runs: `results/kp/sot_confirm/20261205_012113/`.

The three arms: **`adopted`** is the adopted Goose (`mb_gated_att`'s flags;
upgrade screen 3's `base`). **`SO`** puts a bandit over five map schedules in
map gating's place (`map_sched`) and chooses clicks by shape (`objclick`).
**`SOT`** is `SO` with a training step on every action and the 16 newest moves
in every batch. Upgrade screen 3 chose `SOT` on all 25 games at seed 0
([`upgrade-screen3-results.md`](upgrade-screen3-results.md)).

## The verdict

| | The registered rule (`paired_compare.py --rule confirm --expect 75`) | Result | |
|---|---|---|---|
| (1) | `SOT` completes strictly more levels than `adopted` | 62 against 46 | met |
| (2) | more pairs better than worse | 19 better, 52 same, 4 worse | met |
| (3) | no game worse on all three seeds | none: bp35, ft09, lp85 and sk48 are each worse at one seed | met |
| **The rule** | | | **`SOT` is confirmed** |

The interval with games resampled, +16 [+3, +29], is descriptive and not part
of the rule. `paired_compare.py` prints "ADOPT" when the confirm rule passes;
this test adopts nothing ([`sot-confirm-test.md`](sot-confirm-test.md),
"Limits").

## The three arms

| Arm | Levels at seeds 23, 24, 25 | Levels a seed | Anchor (seed 0) | Against `adopted` | Better / same / worse | Time per action |
|---|---|---:|---:|---|---|---:|
| `adopted` | 15, 18, 13 | 15.3 | 15 | | | 34 ms |
| `SO` | 23, 21, 21 | 21.7 | 19 | +19 [+10, +29] | 24 / 46 / 5 | 35 ms |
| `SOT` | 23, 20, 19 | 20.7 | 22 | **+16 [+3, +29]** | 19 / 52 / 4 | 90 ms |

Only the `SOT` row has a rule. `SOT` against `SO`: -3 [-12, +7], 8 better and
11 worse. The brackets are 95% intervals that resample games. An anchor is the
arm's levels at upgrade screen 3's seed 0, registered as a check on the set-up.

| Levels completed by | `adopted` | `SO` | `SOT` |
|---|---:|---:|---:|
| 1,000 actions | 13 | 21 | 28 |
| 2,000 actions | 26 | 45 | 48 |
| 5,000 actions | 46 | 65 | 62 |

- **Most of the gain is first levels.** Of `SOT`'s +16, 13 are first
  levels. Where either arm finished level 1, `SOT` did so in fewer actions in
  40 of 49 cases, at a median of 0.46 of the adopted Goose's actions where
  both finished it. `SO`'s +19 is 12 first levels and 7 later ones.
- **`SOT` against `SO` (no rule): level 1 sooner, 3 fewer levels by 5,000
  actions.** `SOT` had 28 levels to 21 by 1,000 actions and 62 to 65 by 5,000.
  It finished level 1 sooner in 32 cases, later in 15 and at the same action
  in 4, and a later level sooner in 9 and later in 12. At upgrade screen 3's
  seed 0 the two went the other way: `SOT` 22, `SO` 19.
- **By game,** `SOT` against `adopted`: cd82, dc22, g50t, lf52 and su15 +3
  each, tu93 +2, ar25, ls20 and r11l +1 each; bp35, ft09, lp85 and sk48 -1
  each. dc22, g50t, lf52 and su15 reached a level in every `SOT` run and in
  none of the adopted Goose's.

## The 10 dev and seen games and the 15 held out

The tiers are `tiers.py`'s. The 15 held-out games are held out from Glassbox
and the planner, not from these upgrades: upgrade screen 3 chose them on all
25 games.

| Levels | `adopted` | `SO` | `SOT` |
|---|---:|---:|---:|
| The 10 dev and seen games | 29 | 36 | 39 |
| The 15 held-out games | 17 | 29 | 23 |

- **`SOT` against `adopted`:** +10 on the dev and seen games [+1, +20], +6 on
  the held-out games [-2, +15].
- **`SO` against `adopted`:** +7 [+2, +13] and +12 [+5, +20].
- **`SOT` against `SO`:** +3 [-5, +11] and -6 [-11, -2]. On the held-out games
  `SO`'s six more levels are sk48 +2, and bp35, r11l, sb26 and sp80 +1 each.

## Against the expectation written before the runs

| Written before the runs | What happened | |
|---|---|---|
| `SOT` about +20 over the three seeds, more pairs better than worse | +16; 19 better, 4 worse | smaller, same direction |
| The rule's third part the likeliest to fail | no game worse on all three seeds | passed |
| A pass more likely than not | passed | right |
| `SO` between `adopted` and `SOT` | `SO` 65, above `SOT`'s 62 | **wrong** |
| `SOT` about 3 times slower per action | 2.6 times (90 against 34 ms) | about right |

## Did the test work?

| Check | Result |
|---|---|
| The run set | 225 of 225, each in the manifest once; none failed or was retried. Every run played 5,000 actions |
| The frozen code | started from `747fb79`, the commit that registered it, with a clean tree (code hash `77070322dc90b557`); the final ladder ran on the same commit just before |
| The arms | one set of settings per arm across all 225 `run_config.json` files, as registered. `SO` and `SOT` differ only in the training settings |
| Sanity anchors | every arm between half and twice its anchor (15.3, 21.7 and 20.7 levels a seed against 15, 19 and 22), so the set-up needed no check |
| The verdict | run once. The totals agree with `tools/levels_by_budget.py` and with [`runs.csv`](../reports/runs.csv) (test `sot-confirm`) |
| Changes after the start | none |
| Looks before the end | none: the progress checks read only run counts |
| Time | 4 h 10 min, four runs at a time. Per action: `adopted` 34 ms, `SO` 35, `SOT` 90 |

## What it means

- **`SOT` passed both of its registered tests,** this one (+16 on seeds 23
  to 25) and the final ladder's (+9 on seeds 21 and 22,
  [`kp-final-results.md`](../4-knowledge-planner/kp-final-results.md)), both
  at 5,000 actions. Most of each gain is first levels; where both arms
  finished level 1, `SOT` took a median of 0.34 (final ladder) and 0.46 (here)
  of the adopted Goose's actions.
- **Without the extra training, `SO` did as well here (no rule).** It made 65
  levels to `SOT`'s 62, and 29 to 23 on the held-out games, at the adopted
  Goose's time per action; `SOT` took 2.6 times as long. This is one sweep of
  each arm, and at screen 3's seed 0 `SOT` led `SO`, so what the training adds
  is not settled.
- **Nothing is adopted.** Whether to adopt `SOT` is still open; `SO` would
  need a rule of its own first.

## Limits

1. 5,000 actions only. Neither `SOT` nor `SO` has been run at 100,000 (about
   56 GPU-hours for `SOT` on 25 games x 3 seeds).
2. No game is held out from `SO` or `SOT`: upgrade screen 3 chose them on all
   25 games at seed 0.
3. `SO` against `adopted` and `SOT` against `SO` had no rule, and each arm
   was run once.

## Files

| | |
|---|---|
| The test and its rule | [`sot-confirm-test.md`](sot-confirm-test.md) |
| The verdict, written once | `results/kp/sot_confirm/20261205_012113/verdict.md` (the command refuses a second run) |
| Every game, with the action of each run's last level | `results/kp/sot_confirm/per_game.md` |
| One row per run | [`docs/reports/runs.csv`](../reports/runs.csv), test `sot-confirm` |

```bash
M=results/kp/sot_confirm/20261205_012113/manifest.tsv
uv run python tools/levels_by_budget.py --base $M:adopted --new $M:SOT --budgets 1000,2000,5000
uv run python tools/levels_by_budget.py --base $M:SO --new $M:SOT --budgets 1000,2000,5000
uv run python experiments/kp/sweep_table.py --by-game --arms "adopted=$M:adopted" "SO=$M:SO" "SOT=$M:SOT"
```
