# The final ladder: results (5 Dec 2026)

**In one line.** `SOT` beats the adopted Goose by the registered rule: 40
levels against 31 on 25 games x seeds 21 and 22 x 5,000 actions (+9; of the 50
pairs of a game and a seed, 12 better and 3 worse; no game worse at both
seeds). Run side by side in one sweep, the five steps complete 8.0, 15.5,
20.0, 31.5 and 33.0 levels a seed. On the 15 held-out games the steps after
`SOT` add nothing. Nothing is adopted and no preset is created.

**Status.** Registered on 4 Dec, before any run
([`kp-final-test.md`](kp-final-test.md)). Run from 4 Dec 18:55 to 5 Dec 01:20:
250 of 250 runs, none failed. Verdict by the registered command, run once, on
5 Dec at 01:21. Runs: `results/kp/final/20261204_185507/`.

The five arms, each the agent an earlier test ran under that name:
**`goose`** is the semester-1 baseline; **`adopted`** is the adopted Goose
(`mb_gated_att`'s flags); **`SOT`** is the adopted Goose with upgrade screen
3's three upgrades (a bandit over map schedules in place of map gating, clicks
chosen by shape, training on every action); **`SOT-KP`** is `SOT` with the
groupmate's planner (E20) on the levels after the first; **`SOT-KP21F`** is
`SOT-KP` with their explorer (E21) and six repairs.

![The final ladder](figures/final_ladder.png)

## The verdict

| | The registered rule (`paired_compare.py --rule confirm --expect 50`) | Result | |
|---|---|---|---|
| (1) | `SOT` completes strictly more levels than `adopted` | 40 against 31 | met |
| (2) | more pairs better than worse | 12 better, 35 same, 3 worse | met |
| (3) | no game worse at both seeds | none: ar25, lp85 and sk48 are each worse at one seed | met |
| **The rule** | | | **`SOT` beats the adopted Goose** |

The interval with games resampled, +9 [+2, +17], is descriptive and not part
of the rule. `paired_compare.py` prints "ADOPT" when the confirm rule passes;
this test adopts nothing ([`kp-final-test.md`](kp-final-test.md), "Limits").

## The ladder

| Step | Arm | Levels at seeds 21, 22 | Levels a seed | Anchor | Against the step before | Better / same / worse |
|---|---|---|---:|---:|---|---|
| Baseline Goose | `goose` | 9, 7 | 8.0 | 8.5 | | |
| Adopted Goose | `adopted` | 16, 15 | 15.5 | 16 | +15 [+3, +31] | 10 / 39 / 1 |
| + three upgrades | `SOT` | 19, 21 | 20.0 | 22 | **+9 [+2, +17]** | 12 / 35 / 3 |
| + the planner (E20) | `SOT-KP` | 34, 29 | 31.5 | 31 | +23 [+1, +53] | 14 / 30 / 6 |
| + the explorer (E21) and six repairs | `SOT-KP21F` | 32, 34 | 33.0 | 33.5 | +3 [-6, +14] | 6 / 39 / 5 |

Only the `SOT` row has a rule. "Against the step before" is the difference in
levels, with a 95% interval that resamples games. An anchor is the same arm's
levels a seed in an earlier test, registered as a check on the set-up: at
seeds 11 and 12 ([`kp-ladder.md`](kp-ladder.md), [`kp-results.md`](kp-results.md)),
and for `SOT-KP21F` at seeds 18 and 19 ([`kp-fixes-results.md`](kp-fixes-results.md)).

| Levels completed by | `goose` | `adopted` | `SOT` | `SOT-KP` | `SOT-KP21F` |
|---|---:|---:|---:|---:|---:|
| 1,000 actions | 9 | 10 | 17 | 32 | 42 |
| 2,000 actions | 13 | 18 | 26 | 45 | 54 |
| 5,000 actions | 16 | 31 | 40 | 63 | 66 |

`SOT` gets its levels sooner. Where either arm finished level 1, `SOT` did so in
fewer actions in 27 of 31 cases, at a median of 0.34 of the adopted Goose's
actions where both finished it. It was also faster on 10 of 12 later levels.

## The 10 dev and seen games and the 15 held out

The tiers are `tiers.py`'s. Glassbox, and the planner's bridge and repairs,
were built and checked on the 10 dev and seen games; the 15 held-out games
were not used for either before their tests. `SOT` was chosen on all 25 games
at seed 0, so no game is held out from it.

| Levels | `goose` | `adopted` | `SOT` | `SOT-KP` | `SOT-KP21F` |
|---|---:|---:|---:|---:|---:|
| The 10 dev and seen games | 9 | 19 | 22 | 45 | 51 |
| The 15 held-out games | 7 | 12 | 18 | 18 | 15 |

- **`SOT`:** +3 on the dev and seen games [-2, +8] and +6 on the held-out
  games [+0, +12].
- **The planner:** +23 on the dev and seen games [+4, +49], +0 on the
  held-out games [-6, +6].
- **The explorer and the repairs:** +6 on the dev and seen games [-1, +15],
  -3 on the held-out games [-8, +0].

## Where the planner and the explorer acted

- **The planner clicked on ft09 and lp85 only:** 1,953 clicks in `SOT-KP` and
  1,868 in `SOT-KP21F`. It cleared 18 levels in `SOT-KP` and 24 in
  `SOT-KP21F`. ft09 went from 3 levels under `SOT` to 12 and lp85 from 2 to
  12: +19 of the planner's +23. Every run with the planner won ft09.
- **The other +4 between `SOT` and `SOT-KP` is Goose's:** tu93 +2, g50t +2,
  ar25 +2, lf52 +1, bp35 -1 and sp80 -2 (worse at both seeds). The planner
  made no click on any of them, and on the six games played with keys alone
  (g50t, ls20, re86, tr87, tu93, wa30) it never starts.
- **The repairs gave lp85 +4, not the +6 expected,** because without them
  lp85 reached 7 levels at seed 21: Goose cleared level 5 at action 2,684 and
  the planner then cleared levels 6 and 7. With the repairs both runs won (8
  levels, at actions 889 and 891), so they added 1 at seed 21 and 3 at seed 22.
- **The explorer played 59,455 moves on 10 games and cleared 9 levels:**
  tu93 6, cd82 2, and m0r0's level 2 at seed 22. That m0r0 level is the
  explorer's first outside cd82, tu93 and sp80 in a registered test. Goose
  cleared the other 33 levels of `SOT-KP21F`.
- **On ar25 the explorer played level 2 at both seeds and cleared it at
  neither.** Goose had cleared level 1 in both runs. Where Goose played level
  2 (the four other arms), it cleared it in 4 of the 7 runs that reached it:
  both in `SOT-KP`, neither in `SOT`. Two runs cannot separate this from
  chance. ar25's -2 and sk48's level 1 (Goose's, chance) make the -3 on the
  held-out games.
- **No error** from the planner or the explorer in the 100 runs that load
  them.

## Against the expectation written before the runs

| Written before the runs | What happened | |
|---|---|---|
| `SOT` against `adopted` about +12, more pairs better than worse | +9; 12 better, 3 worse | smaller, same direction |
| The rule's third part the likeliest to fail (lp85 was worse at seed 0) | no game worse at both seeds; lp85 worse at seed 22 only | passed |
| A pass more likely than not | passed | right |
| The planner: ft09 about +9, lp85 about +10 | +9 and +10 | right |
| The repairs: lp85 about +6 | +4 | smaller: the planner alone reached 7 levels at seed 21 |
| The 15 held-out games flat after `SOT`, about 8.5 levels a seed | 9.0, 9.0 and 7.5 | flat with the planner; down 1.5 a seed with the explorer and the repairs (ar25 -2, sk48 -1) |

## Did the test work?

| Check | Result |
|---|---|
| The run set | 250 of 250, each in the manifest once; none failed or was retried. 244 played 5,000 actions; six won their game sooner (ft09 in the four planner runs, lp85 in both `SOT-KP21F` runs) |
| The frozen code | started from `747fb79` with a clean tree (code hash `77070322dc90b557`). Settings hashes `d468480ec9387b71` and `929b047c1c8c3253` in every planner run, as registered |
| The arms | one set of settings per arm across all 250 `run_config.json` files, each as registered |
| Sanity anchors | every arm between half and twice its anchor (8.0, 15.5, 20.0, 31.5 and 33.0 against 8.5, 16, 22, 31 and 33.5 levels a seed), so the set-up needed no check |
| The verdict | run once. The totals agree with `tools/levels_by_budget.py` and with [`runs.csv`](../reports/runs.csv) (test `kp-final`) |
| Changes after the start | one wording correction, made after the runs, that changes nothing in the test: the registration gives all five anchors as from seeds 11 and 12, and `SOT-KP21F`'s is from seeds 18 and 19 ([`kp-final-test.md`](kp-final-test.md), "Changes after the start") |
| Looks before the end | two, on 4 Dec at 19:44:03 and 19:44:13, with 30 and 31 runs in: `verdict --partial`, to check that the verdict code reads the run set, the second time for its tier tables. They printed the finished runs' tables and, under `paired_compare.py`'s default rule, its verdict lines: for `SOT` against `adopted`, 9 levels against 9 on 6 pairs, "DO NOT ADOPT". Nothing was changed, stopped or rerun |
| Time | 6 h 25 min, four runs at a time. Per action: `goose` 37 ms, `adopted` 36, `SOT` 97, `SOT-KP` 104, `SOT-KP21F` 105. `SOT` takes 2.7 times the adopted Goose's time, from its extra training (upgrade screen 3 measured about 3 times for that alone) |

## What it means

- **`SOT` is the first Goose upgrade since the adopted Goose to pass a rule
  registered before its runs:** +9 levels in 50 pairs at 5,000 actions, +7 of
  them first levels. The carry upgrade, the only other Goose upgrade tested
  this way since, failed on 13 Nov. The SOT confirm then passed on seeds 23
  to 25, 62 levels against 46
  ([`sot-confirm-results.md`](../1-goose-upgrades/sot-confirm-results.md)). Whether to adopt `SOT`, with a preset, is still
  open.
- **The planner's gain repeated where it was built:** +19 of its +23 levels
  are on ft09 and lp85, and it made no click on any other game.
- **The explorer and the repairs add 3 levels in all:** lp85 +4 and the
  explorer's levels on cd82 and m0r0 +3, against ar25 -2 and two of Goose's
  level 1s (g50t, sk48).
- **The held-out games gain nothing after `SOT`** (18, 18 and 15 levels), as
  in the planner's and the explorer's own tests.

## Limits

1. Two seeds and 5,000 actions, 5% of the earlier budget. The results at
   100,000 actions (54, 79 and 101 to 112 levels, and Glassbox's) come from
   their own tests, not this one.
2. No game is held out from `SOT`: it was chosen on all 25 games at seed 0.
3. No arm was run twice, so there is no chance bar (the 97.5th percentile of
   the gap between two runs of one agent, the yardstick of the planner's, the
   explorer's and the repairs' tests). The other steps have no rule.
4. The planner and the repairs were built on ft09 and lp85, where their gain
   is.

## Files

| | |
|---|---|
| The test and its rule | [`kp-final-test.md`](kp-final-test.md) |
| The verdict, written once | `results/kp/final/20261204_185507/verdict.md` (the command refuses a second run) |
| Every game, with the action of each run's last level | `results/kp/final/per_game.md` |
| One row per run | [`docs/reports/runs.csv`](../reports/runs.csv), test `kp-final` |
| The figure and its numbers | `figures/final_ladder.png`, `figures/final_ladder.csv` |

```bash
M=results/kp/final/20261204_185507/manifest.tsv
uv run python tools/levels_by_budget.py --base $M:adopted --new $M:SOT --budgets 1000,2000,5000
uv run python experiments/kp/sweep_table.py --by-game --arms "goose=$M:goose" "adopted=$M:adopted" \
    "SOT=$M:SOT" "SOT-KP=$M:SOT-KP" "SOT-KP21F=$M:SOT-KP21F"
uv run python experiments/kp/ladder_chart.py --out docs/4-knowledge-planner/figures/final_ladder \
    --colours 1,2,3,4,6 --title "The final ladder: levels completed by 5,000 actions" \
    --note "25 games x seeds 21 and 22, every arm run in one sweep (4-5 Dec 2026)." \
    --series "Baseline Goose=$M:goose" "Adopted Goose=$M:adopted" "+ 3 more upgrades (SOT)=$M:SOT" \
             "+ planner (E20)=$M:SOT-KP" "+ explorer (E21) and repairs=$M:SOT-KP21F"
```
