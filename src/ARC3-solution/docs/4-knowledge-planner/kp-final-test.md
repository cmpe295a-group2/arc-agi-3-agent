# The final ladder (written before its first run)

**The question.** On the same games and seeds, how many levels does each step
of the project complete in 5,000 actions, and does upgrade screen 3's step
(`SOT`) beat the adopted Goose under a rule written first?

**Status: written and frozen on 4 Dec 2026, before any run.** Nothing under
"The test" is edited once the first run starts; corrections go under "Changes
after the start". Requested on 4 Dec as one last run for the report, with two seeds
(the shorter of two options). Run from 4 Dec 18:55 to 5 Dec 01:20, 250 of 250
runs. Result: `SOT` beats the adopted Goose, 40 levels against 31
([`kp-final-results.md`](kp-final-results.md)).

Why it is run: the report's headline figure (`docs/reports/impact_levels.png`,
5,000-action panel) mixes seeds from separate tests, its last column rests on
two runs of each game, and the `SOT` step has never had a rule written before
its runs.

## The test

| | |
|---|---|
| Arms | `goose`: the semester-1 baseline, no flag. `adopted`: the adopted Goose by its preset's flags (`EVAL_LABEL=novel EVAL_RETURN_MAP=1 EVAL_UPGRADES=bars,map_gated,attempt`). `SOT`: Goose with upgrade screen 3's three upgrades (`EVAL_UPGRADES=bars,map_sched,attempt,objclick EVAL_TRAIN_EVERY=1 EVAL_TRAIN_RECENT=16`, with the same label and map). `SOT-KP`: `SOT` with the planner (`EVAL_KP=1`, `experiments/kp/kp.toml`). `SOT-KP21F`: `SOT` with the planner, the explorer and the six repairs (`experiments/kp/kp_fix.toml`). Each arm is the agent an earlier test ran under that name |
| Games | All 25. The held-out tiers are included at Matt's word (pre-registration, section 11, entry 14). Results are reported by tier |
| Seeds | 21 and 22. No earlier run used them |
| Budget | 5,000 actions a run |
| Runs | 5 arms x 25 games x 2 seeds = 250, 4 at a time, about 6.5 hours: `FINAL=1 uv run python experiments/kp/kp_test.py start` |
| Score | Levels completed by 5,000 actions, summed over an arm's 50 runs (the engine's count) |
| **The rule (one): `SOT` beats the adopted Goose if** | over the 50 pairs of a game and a seed, (1) `SOT` completes strictly more levels, (2) more pairs are better than worse, and (3) no game is worse on both seeds: `tools/paired_compare.py --rule confirm --expect 50` |
| Otherwise | The `SOT` step is not shown at this budget |
| Reported with no rule | Each arm's total and its runs; `adopted` against `goose`, `SOT-KP` against `SOT`, `SOT-KP21F` against `SOT-KP`: levels, better / same / worse, 95% intervals with games resampled; all four steps on the 10 dev and seen games and on the 15 held-out games apart |
| Sanity anchors | From seeds 11 and 12 (`kp-ladder.md`, `kp-results.md`, `kp-fixes-results.md`): about 8.5, 16, 22, 31 and 33.5 levels a seed. A total under half or over twice its anchor: the set-up is checked and the results page says so at the top |
| Expectation, written before the runs | `SOT` against `adopted` about +12 over the two seeds (+12 at seeds 11 and 12, +7 at seed 0), with more pairs better than worse. The rule's third part is the likeliest to fail: at seed 0 lp85 was worse under `SOT`. A pass is more likely than not. The planner's gain on ft09 and lp85, about +9 and +10 over two seeds; the repairs' on lp85, about +6. The 15 held-out games flat after `SOT` (about 8.5 levels a seed) |

`FINAL=1 uv run python experiments/kp/kp_test.py verdict` applies the rule and
writes the tables to the sweep's `verdict.md`. It gives no verdict before all
250 runs are in, and it is run once.

## What makes the run set valid

- Every run played to its cap or to the end of the game, on the frozen commit.
- A run cut by a stop, a crash or a reboot is in no manifest and is rerun
  whole; a failed run is tried once more.
- No conclusion before all 250 are in. Nothing is changed after results are
  seen, and no run is rerun to get a better number.

## Limits

1. Two seeds and 5,000 actions, 5% of the earlier budget.
2. `SOT` was chosen on all 25 games at seed 0, so no game is held out from it;
   the planner and the repairs were built on ft09 and lp85.
3. No repeated arm, so no chance bar: the rule is the confirm rule only.

Nothing is adopted from the test and no preset is created.

## What is frozen

| | |
|---|---|
| Code | the commit that adds this page; `kp_test.py` checks that the runs' code is unchanged on a resume |
| Settings | `kp.toml` (hash `d468480ec9387b71`), `kp_fix.toml` (hash `929b047c1c8c3253`) |
| Launcher | `experiments/kp/kp_test.py`, run set `FINAL=1` |

## Changes after the start

1. **5 Dec, after the runs; a wording correction that changes nothing in the
   test.** The sanity anchors' row says the anchors come from seeds 11 and 12.
   Four do. `SOT-KP21F`'s 33.5 comes from the repairs' test at seeds 18 and 19
   ([`kp-fixes-results.md`](kp-fixes-results.md)), the only 25-game runs of
   that arm before this test.
