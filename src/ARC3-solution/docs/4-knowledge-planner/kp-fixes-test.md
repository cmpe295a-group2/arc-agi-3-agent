# The repairs' test (written before its first run)

**The question.** Do the repairs to the planner and the explorer let Goose
with both (`SOT-KP21`) complete more levels in 5,000 actions on the 25 games?

**Status: written and frozen on 21 Nov 2026, before any run of the test.**
Nothing under "The test" is edited once the first run starts; corrections go
under "Changes after the start". It starts on Matt's word (20 Nov, evening:
first the ten dev and seen games, then, if the repairs gain on recordings and
in that sweep, all 25 games on seeds 18 and 19).

The repairs are six settings of `experiments/kp/kp_fix.toml`: four for the
groupmate's planner E20 and two for their explorer E21, made from outside
their files (`custom_agents/kp_fixes.py`). [`kp-fixes.md`](kp-fixes.md) has
what each repairs, the checks on recordings, and the dev sweep.

## The test

| | |
|---|---|
| Arms | `SOT-KP21`: Goose with upgrade screen 3's three upgrades, by flags (`EVAL_LABEL=novel EVAL_RETURN_MAP=1 EVAL_UPGRADES=bars,map_sched,attempt,objclick EVAL_TRAIN_EVERY=1 EVAL_TRAIN_RECENT=16`), the planner and the explorer (`EVAL_KP=1`, `experiments/kp/kp_e21.toml`): the explorer's test's arm. `SOT-KP21F`: the same with `experiments/kp/kp_fix.toml`, which switches the repairs on. `SOT-KP21B`: `SOT-KP21` again, to measure chance |
| Games | All 25. The held-out tiers are included at Matt's word of 20 Nov, noted in the pre-registration as the two tests before it were (`docs/3-glassbox/glassbox-prereg.md`, section 11, entry 13). Results are reported by tier |
| Seeds | 18 and 19. No run of this project used them before |
| Budget | 5,000 actions a run |
| Runs | 3 arms x 25 games x 2 seeds = 150, 4 at a time, about 5.5 hours, pausable |
| Score | Levels completed by 5,000 actions, summed over an arm's 50 runs (the engine's count, as `compute_metrics.py` reports it) |
| **The rule: `SOT-KP21F` clears the noise if** | (1) its score is above both `SOT-KP21`'s and `SOT-KP21B`'s, **and** (2) `SOT-KP21F - SOT-KP21` is above the 97.5th percentile of the chance gap. The chance gap is the difference between two 50-run totals of the same agent: this test's 50 differences `SOT-KP21B - SOT-KP21`, one per game and seed, drawn again with replacement, each with a sign at random, and summed, 10,000 times (seed 0). This is the planner's test's rule and rule A of the explorer's |
| Otherwise | Inside the noise at this budget |
| Reported, not part of the rule | By tier. lp85 and ft09 (where the planner plans), the 18 games with keys (where the explorer may act) and the five other games with clicks only, each apart. Levels by 1,000 and 2,000 actions. The 95% interval with games resampled. Pairs better, same and worse, and games worse on both seeds, for each of the three comparisons, on all games and on the held-out tiers. Level races. Who cleared the levels: the planner, the explorer, Goose. What the repairs did per game: bar lines taken from Goose, game overs not booked. Errors, run times |
| Sanity anchors | Every run's `run_config.json` shows `SOT`'s flags and its arm's settings hash. `SOT-KP21` and `SOT-KP21B` should each land near 59 levels, the explorer's test's score. Under 40 or over 80: the set-up is checked and the results page says so at the top |
| Expectation, written before the runs | **lp85:** 8 levels in each `SOT-KP21F` run where Goose clears level 1 (the game is won from 19 of 19 recordings and in 5 of 5 GPU runs with these planner settings), against 5 in a control run (5 in 10 of 13 runs so far, 7 in 3). So +6 over the two seeds if Goose clears level 1 in all six runs; it did in 13 of 14. lp85 is also what the bar is most likely to be made of, if one control run reaches 7 and the other 5. **ft09:** 6 levels in every run of every arm. **cd82 and tu93:** as `SOT-KP21`, 2 and 4 a run. **m0r0:** +0 or +1 (level 2 from 1 of 11 recordings, in neither run of the dev sweep). **dc22, g50t, ls20, tr87:** the same count. **The five other games with clicks only** (r11l, s5i5, su15, tn36, vc33): on vc33 the repairs change nothing on recordings; nothing is known for the four held-out ones. The planner's repairs can let it start where it did not before, and a planner that starts and fails costs Goose a few hundred clicks a level. A guess: between -1 and +1. **The 11 held-out games with keys:** in its own test the explorer entered 14 later levels on ten games and cleared none; with its two repairs it hands some of those moves back to Goose. A guess: between -1 and +1. **Totals:** `SOT-KP21` and `SOT-KP21B` near 59 each; `SOT-KP21F - SOT-KP21` about +6, between +2 and +9. **The bar:** it was 10 and 9 in the two tests before. So the rule is more likely to say "inside the noise" than not, even if lp85 is won at both seeds: the gain is on one game, and the bar is made of what Goose's level 1 does on all 25 |

`FIXTEST=1 uv run python experiments/kp/kp_test.py verdict` applies the rule
(`experiments/kp/kp_fix_verdict.py`; tested on made-up runs). It gives no
verdict before all 150 runs are in.

## Why one rule

The two tests before this one asked "more levels". The explorer's test added
a second rule for "sooner", and one control run without a level 1 was enough
to decide it. The repairs act in three places (the planner's games, the
later levels of games with keys, and nothing else), so one measure over all
25 games is the fair one, and it is the project's.

The rule is hard to pass by design. Its bar was 10 levels in the planner's
test and 9 in the explorer's, and most of each bar came from one pair of
control runs.

## What makes the run set valid

- Every run played to its cap or to the end of the game; none ended on an
  error.
- Every run on the frozen commit and the frozen settings.
- A run cut by a stop, a crash or a reboot is in no manifest and is rerun
  whole. A pause lets the runs in progress finish.
- No conclusion before all 150 are in. Nothing is changed after results are
  seen, and no run is rerun to get a better number.

## Six limits

1. **Where the repairs were found is in the test.** lp85 is where the
   planner's four were found, and it is a game the planner already worked on.
   The six dev and seen games with keys are where the explorer's two were
   found.
2. **Two seeds, 5,000 actions.** A pass is a candidate for a longer confirm.
3. **The chance gap is estimated from 50 differences,** so the bar moves from
   test to test. It is a yardstick, not an exact test.
4. **The base is `SOT-KP21`,** which is not adopted, and whose own test
   stayed inside the noise.
5. **The held-out games have been played before by the base arm** (seeds 11,
   12, 16 and 17). They are new for the repairs.
6. **Level 8 of lp85 ends on a search step, not on a plan** (`kp-fixes.md`).
   A run that clears it is counted like any other.

Nothing is adopted from the test and no preset is created. What a pass leads
to is Matt's decision.

## What is frozen

| | |
|---|---|
| Commit | `35fe3d1`: the code every run loads, the launcher and the rule. It is the dev sweep's commit. This page, the dev sweep's results and the pre-registration note are the commit after it; they change no such file |
| The planner and the explorer | E20 and E21 as received: `custom_agents/kp_ref/`, hashes in its README. The repairs are `custom_agents/kp_fixes.py`, put in place by `custom_agents/kp_bridge.py` |
| Settings | `experiments/kp/kp_e21.toml`, hash `991f479318fce2d0` (`SOT-KP21`, `SOT-KP21B`); `experiments/kp/kp_fix.toml`, hash `929b047c1c8c3253` (`SOT-KP21F`). Each is in its runs' `run_config.json` as `kp_config_hash` |
| Code the runs depend on | hash `0ef1066272311b79` (`FIXTEST=1 kp_test.py plan` prints it, the sweep's `sweep.json` records it, and a resume refuses to go on if it changed) |
| The rule's code | `experiments/kp/kp_fix_verdict.py`, sha256 starting `1a8e270b21ec2ebb`. It is not among the files a resume checks, so a table can be mended while the test is paused; any change to it after the start is listed below |
| Every run | `run_local.py --agent goose --offline` with its arm's flags and none of the caller's `EVAL_*` settings |
| Every run | starts with an empty knowledge store; no LLM; `EVAL_GB` unset |

## How it is run

```bash
FIXTEST=1 uv run python experiments/kp/kp_test.py plan      # the arms, their flags, the run count
FIXTEST=1 uv run python experiments/kp/kp_test.py start     # begin, detached; it refuses uncommitted code
FIXTEST=1 uv run python experiments/kp/kp_test.py status    # also: pause, resume
FIXTEST=1 uv run python experiments/kp/kp_test.py verdict   # once, when every run is in
```

## Changes after the start

None.
