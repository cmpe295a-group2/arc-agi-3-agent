# The SOT confirm (written before its first run)

**The question.** Do upgrade screen 3's three upgrades together (`SOT`) let
Goose complete more levels in 5,000 actions than the adopted Goose, on seeds
no earlier run used? And how much of it comes without the extra training
(`SO`)?

**Status: written and frozen on 4 Dec 2026, before any run.** Nothing under
"The test" is edited once the first run starts; corrections go under "Changes
after the start". Requested on 4 Dec. Run on 5 Dec from 01:21 to 05:31, after the final ladder
(`docs/4-knowledge-planner/kp-final-test.md`): 225 of 225 runs. Result: `SOT`
is confirmed, 62 levels against 46
([`sot-confirm-results.md`](sot-confirm-results.md)).

This is the confirm proposed on 17 Nov in
[`upgrade-screen3-results.md`](upgrade-screen3-results.md) ("What I would
confirm next"): `base`, `SO` and `SOT` on all 25 games x 3 seeds x 5,000
actions with the confirm rule. One change: it proposed seeds 1 to 3, which G4
and dev sweep 2 had already used for the adopted Goose (seeds 0 to 6). This
test uses seeds 23, 24 and 25 instead, so no arm replays an earlier run's first
moves. `base` is named `adopted` here, as in the ladder; its flags are the same.

## The test

| | |
|---|---|
| Arms | `adopted`: the adopted Goose by its preset's flags (`EVAL_LABEL=novel EVAL_RETURN_MAP=1 EVAL_UPGRADES=bars,map_gated,attempt`), screen 3's `base`. `SO`: `map_sched` in `map_gated`'s place and `objclick` (`EVAL_UPGRADES=bars,map_sched,attempt,objclick`), screen 3's `SO`. `SOT`: `SO` with training on every action and the 16 newest moves in every batch (`EVAL_TRAIN_EVERY=1 EVAL_TRAIN_RECENT=16`), screen 3's `SOT` |
| Games | All 25 (pre-registration, section 11, entry 15). Results are reported by tier |
| Seeds | 23, 24 and 25. No earlier run used them |
| Budget | 5,000 actions a run |
| Runs | 3 arms x 25 games x 3 seeds = 225, 4 at a time, about 4.6 hours: `SOTCONF=1 uv run python experiments/kp/kp_test.py start` |
| Score | Levels completed by 5,000 actions, summed over an arm's 75 runs (the engine's count) |
| **The rule (one): `SOT` is confirmed if** | over the 75 pairs of a game and a seed, (1) `SOT` completes strictly more levels than `adopted`, (2) more pairs are better than worse, and (3) no game is worse on all three seeds: `tools/paired_compare.py --rule confirm --expect 75` |
| Otherwise | `SOT` is not confirmed at this budget |
| Reported with no rule | `SO` against `adopted` and `SOT` against `SO` (what the extra training adds): levels, better / same / worse, 95% intervals with games resampled; every comparison on the 10 dev and seen games and on the 15 held-out games apart; time per action |
| Sanity anchors | Screen 3, seed 0: `base` 15, `SO` 19, `SOT` 22 levels. A total under half or over twice 3 x its anchor: the set-up is checked and the results page says so at the top |
| Expectation, written before the runs | `SOT` about +20 over the three seeds (+7 at seed 0; +12 over seeds 11 and 12), with more pairs better than worse. As in the final ladder, the third part of the rule is the likeliest to fail. A pass is more likely than not. `SO` between `adopted` and `SOT`. `SOT` about 3 times slower per action |

`SOTCONF=1 uv run python experiments/kp/kp_test.py verdict` applies the rule
and writes the tables to the sweep's `verdict.md`, once, after all 225 runs.

## What makes the run set valid

As for the final ladder: every run played to its cap or to the end of the game
on the frozen commit; a cut run is rerun whole; no conclusion before all 225
are in; nothing changed after results are seen.

## Limits

1. 5,000 actions only; `SOT` has never been run at 100,000 (about 56
   GPU-hours for 25 games x 3 seeds).
2. `SOT` was chosen on all 25 games at seed 0, so no game is held out from it.
3. `SO` and `SOT` are one sweep each; the effect of any single upgrade is not
   settled by them.

A pass makes `SOT` a candidate for adoption at 5,000 actions; adopting it and
creating a preset is Matt's decision.

## What is frozen

| | |
|---|---|
| Code | the commit that adds this page |
| Launcher | `experiments/kp/kp_test.py`, run set `SOTCONF=1` |

## Changes after the start

None.
