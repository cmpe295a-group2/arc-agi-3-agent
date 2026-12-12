# The repairs' test: results (21 Nov 2026)

**In one line.** **The repairs clear the noise.** With them, Goose with the
planner and the explorer ended on 67 levels, against 59 and 60 for the two
control runs (25 games x seeds 18 and 19 x 5,000 actions): +8 against a bar
of 6. Six of the eight are on lp85, which the repaired planner wins at both
seeds (8 and 8 levels where both controls had 5 and 5). The other two are
Goose's level 1 on games with keys, which is chance. The repairs reached no
other game: the planner made no click outside ft09 and lp85, and the
explorer's two repairs added no level and cost one. Nothing is adopted.

**Status.** Registered on 21 Nov, before any run
([`kp-fixes-test.md`](kp-fixes-test.md)). Run 21 Nov, 00:39 to 06:09: 150 of
150 runs, none failed. Verdict by the registered command, run once, on 21 Nov
at 06:10. Runs: `results/kp/test_fix/20261121_003919/` (`verdict.md`,
`runs.csv`). No preset is created. All of it was built on the branch
`kp-fixes` (pushed on 21 Nov, merged into `glassbox` on 3 Dec).

The three arms: **`SOT-KP21`** is Goose with upgrade screen 3's three
upgrades, the planner (the groupmate's E20) and the explorer (their E21), the
arm of the explorer's test. **`SOT-KP21F`** is the same with six repairs
switched on, four for the planner and two for the explorer
([`kp-fixes.md`](kp-fixes.md)). **`SOT-KP21B`** is `SOT-KP21` again, to
measure chance.

**Read it as:** a narrow pass that rests on one game. The planner's repairs
do on the GPU exactly what they did on recordings, and that is worth 6
levels in 50 runs. The bar was lower than in the two tests before (6 against
10 and 9), because this time no two control runs came more than one level
apart.

![The repairs' test, with and without the repairs](figures/repairs_test.png)

## The verdict

| | The registered rule | Result | |
|---|---|---|---|
| (1) | `SOT-KP21F`'s levels are above both `SOT-KP21`'s and `SOT-KP21B`'s | 67 against 59 and 60 | met |
| (2) | `SOT-KP21F - SOT-KP21` is above the 97.5th percentile of the chance gap | **+8** against a bar of **6** | met |
| **The rule, more levels** | (1) and (2) | | **CLEARS THE NOISE** |

Command: `FIXTEST=1 uv run python experiments/kp/kp_test.py verdict`.

**The bar.** It is built from the test's 50 differences `SOT-KP21B -
SOT-KP21`, one per game and seed. Nine are not zero, each is one level
(bp35 twice, cn04, g50t, ls20 twice, sk48, tu93, vc33), and they sum to +1.
Of the 10,000 chance gaps drawn from them, 70 are +8 or more. In the
planner's test and the explorer's the bar was 10 and 9, and most of each came
from one pair of control runs several levels apart (lp85 once, tu93 once).
Here all four control runs of lp85 ended on 5 levels, and tu93's on 4, 3, 4
and 4.

**By seed:** 34 and 33 levels with the repairs, against 31 and 28, and 29
and 31.

## Where the levels are

| Games | Runs an arm | `SOT-KP21` | `SOT-KP21F` | `SOT-KP21B` |
|---|---:|---:|---:|---:|
| **lp85** | 2 | 10 | **16** | 10 |
| ft09 | 2 | 12 | 12 | 12 |
| The 18 games with keys | 36 | 27 | 29 | 27 |
| The five other games with clicks only | 10 | 10 | 10 | 11 |
| **All 25** | **50** | **59** | **67** | **60** |

So against `SOT-KP21` the +8 is **+6 on lp85 and +2 on the games with keys**,
and against `SOT-KP21B` the +7 is +6, +2 and -1.

On the games with keys, level 1 is Goose's in every arm:

| The 18 games with keys | `SOT-KP21` | `SOT-KP21F` | `SOT-KP21B` |
|---|---:|---:|---:|
| Runs with a level 1, of 36 (Goose's in every arm) | 18 | 20 | 17 |
| Levels after the first (the explorer's) | 9 | 9 | 10 |
| of them on cd82 | 2 | 2 | 2 |
| of them on tu93 | 5 | 6 | 6 |
| of them on sp80 | 2 | 1 | 2 |

The +2 there is two more of Goose's level 1s (20 runs against 18), which the
repairs cannot change: on level 1 every move sent is Goose's own. The
explorer's levels are 9 against 9 and 10.

Who cleared the levels: the planner 16, 24 and 16; the explorer 9, 9 and 10;
Goose 34 in every arm.

## lp85, level by level

The action at which each level was completed.

| Seed | Arm | Levels 1 to 4 | Level 5 | Levels 6 to 8 | |
|---|---|---|---|---|---|
| 18 | `SOT-KP21` | 336, 440, 485, 712 | 3,702 (Goose) | not cleared | 5 levels |
| 18 | `SOT-KP21B` | 208, 312, 357, 584 | 2,464 (Goose) | not cleared | 5 levels |
| 18 | **`SOT-KP21F`** | 332, 436, 481, 708 | **781** | **837, 908, 1,094** | **won** |
| 19 | `SOT-KP21` | 311, 415, 460, 687 | 1,069 (Goose) | not cleared | 5 levels |
| 19 | `SOT-KP21B` | 263, 367, 412, 639 | 1,412 (Goose) | not cleared | 5 levels |
| 19 | **`SOT-KP21F`** | 263, 367, 412, 639 | **712** | **768, 839, 1,025** | **won** |

- **Without the repairs** the planner gave up on level 5 at 41 wrong
  predictions and Goose cleared it 125 to 2,733 actions later. On level 6 no
  rule it had left could be read ("no rule left that fits this level"), and
  Goose did not clear it in the 1,300 to 3,900 actions left. That is 4 of 4
  control runs, and 10 of the 13 runs before this test.
- **With them** levels 5 to 8 are the planner's, in 73, 56, 71 and 186
  actions: the same counts as on the recordings and in the dev sweep.
- **Added 3 Dec 2026, on the benchmark's own scale** (exploratory, not part of
  the registered test; the method is in [`kp-results.md`](kp-results.md)). By
  the scorer in the installed `arc_agi` package, lp85's game score with the
  repairs is 46.95% at both seeds, against 4.76% and 4.92% for `SOT-KP21`.
  There level 8 counts 187 actions, the winning move included (the 186 above
  leaves it out). Under the technical report's 5x cut-off all four runs score
  0: Goose's level 1 is over 5 x 17 = 85 (331 and 262 actions; 335 and 310 in
  `SOT-KP21`), and so is the planner's level 4 in every run (227 against 80)
  and, in `SOT-KP21`, Goose's level 5 (2,990 and 382 against 205). Command:
  `uv run python experiments/kp/rhae_table.py`.
- **Every GPU run so far with the planner's repairs has won lp85:** 7 of 7
  (the smoke run, four in the dev sweep, two here), and 19 of 19 recordings.
- Level 8 ends on a step of the planner's fallback search, not on a plan
  (`kp-fixes.md`).

## By tier, by budget, pair by pair

Reported, not part of the rule.

| Tier | Games | `SOT-KP21` | `SOT-KP21F` | `SOT-KP21B` |
|---|---:|---:|---:|---:|
| dev (tuned) | 8 | 31 | 33 | 34 |
| seen (tuned) | 2 | 12 | 17 | 10 |
| A/B-offline (held out) | 8 | 12 | 11 | 12 |
| untouched (held out) | 7 | 4 | 6 | 4 |
| **Tuned tiers** | 10 | 43 | **50** | 44 |
| **Held-out tiers** | 15 | 16 | **17** | 16 |

**The gain is on a tuned-tier game.** On the 15 held-out games the three
arms ended on 16, 17 and 16.

| Levels completed by | `SOT-KP21` | `SOT-KP21F` | `SOT-KP21B` | `SOT-KP21F - SOT-KP21` |
|---|---:|---:|---:|---:|
| 1,000 actions | 28 | 41 | 26 | +13 |
| 2,000 actions | 49 | 52 | 51 | +3 |
| 5,000 actions | 59 | 67 | 60 | +8 |

The +13 at 1,000 actions is lp85 (14 levels against 8) and ft09 (12 against
6: Goose's level 1 came after action 1,000 in one control run, and the
planner wins the game 180 actions after it in every arm). By 2,000 the
control runs have ft09 too, and their Goose has lp85's level 5 at one seed.

| Difference | Levels | 95% interval, games resampled | Pairs better / same / worse | Games worse on every seed |
|---|---:|---|---|---|
| `SOT-KP21F - SOT-KP21` | +8 | [-3, +23] | 7 / 40 / 3 | none |
| `SOT-KP21F - SOT-KP21B` | +7 | [-3, +22] | 6 / 41 / 3 | none |
| `SOT-KP21B - SOT-KP21` | +1 | [-5, +6] | 5 / 41 / 4 | ls20 |

The interval with games resampled reaches zero. It has to: nearly all of the
gain is on one game of 25, and a resample without lp85 has none of it. The
rule's own yardstick is how far two runs of one agent come apart, and that
is what +8 is above.

**Level races** (which arm finished a level in fewer actions):

| Levels | Against | Races | `SOT-KP21F` faster | Control faster | Same or undecided | Net |
|---|---|---:|---:|---:|---:|---:|
| 1, all games | `SOT-KP21` | 34 | 17 | 11 | 6 | +6 |
| 1, all games | `SOT-KP21B` | 33 | 16 | 10 | 7 | +6 |
| 2 and up, games with keys | `SOT-KP21` | 10 | 4 | 4 | 2 | 0 |
| 2 and up, games with keys | `SOT-KP21B` | 10 | 4 | 4 | 2 | 0 |

`SOT-KP21B` against `SOT-KP21`: 12 against 15 on level 1, 3 against 3 on the
later levels of the games with keys.

## Every game

Levels by 5,000 actions, written `seed 18, seed 19`.

| Game | Tier | Keys | `SOT-KP21` | `SOT-KP21F` | `SOT-KP21B` | |
|---|---|---|---|---|---|---|
| **lp85** | seen | no | 5, 5 | **8, 8** | 5, 5 | the planner's repairs: won at action 1,094 and 1,025 |
| ft09 | dev | no | 6, 6 | 6, 6 | 6, 6 | won in every run |
| vc33 | dev | no | 2, 2 | 2, 2 | 3, 2 | Goose's: the planner made no click |
| r11l | untouched | no | 1, 1 | 1, 1 | 1, 1 | |
| s5i5 | A/B-offline | no | 1, 1 | 1, 1 | 1, 1 | |
| su15 | A/B-offline | no | 1, 1 | 1, 1 | 1, 1 | |
| tn36 | A/B-offline | no | 0, 0 | 0, 0 | 0, 0 | |
| tu93 | dev | yes | 4, 3 | 4, 4 | 4, 4 | the explorer: 5, 6 and 6 later levels |
| cd82 | dev | yes | 2, 2 | 2, 2 | 2, 2 | the explorer: level 2 in every run |
| **sp80** | A/B-offline | yes | 2, 2 | 2, **1** | 2, 2 | the explorer: level 2 in both controls at both seeds; with the repairs at seed 18 only |
| dc22 | dev | yes | 1, 1 | 1, 1 | 1, 1 | |
| m0r0 | dev | yes | 1, 1 | 1, 1 | 1, 1 | |
| ar25 | A/B-offline | yes | 1, 1 | 1, 1 | 1, 1 | |
| lf52 | A/B-offline | yes | 1, 1 | 1, 1 | 1, 1 | |
| ls20 | seen | yes | 1, 1 | 0, 1 | 0, 0 | level 1, Goose's |
| bp35 | untouched | yes | 1, 0 | 1, 1 | 0, 1 | level 1, Goose's |
| cn04 | untouched | yes | 0, 0 | 1, 1 | 0, 1 | level 1, Goose's |
| tr87 | dev | yes | 0, 0 | 1, 0 | 0, 0 | level 1, Goose's |
| g50t | dev | yes | 0, 0 | 0, 0 | 0, 1 | level 1, Goose's |
| sk48 | untouched | yes | 1, 0 | 0, 0 | 0, 0 | level 1, Goose's |
| ka59, re86, sb26, sc25, wa30 | held out | yes | 0, 0 | 0, 0 | 0, 0 | no level 1 in any arm |
| **All 25** | | | **31, 28** | **34, 33** | **29, 31** | |

One row per game with the action of each run's last level:
`results/kp/test_fix/per_game.md`.

## What the repairs did

- **The planner's four (B1, B3, B4, B6): lp85, and nothing else.** In all
  three arms the planner clicked on ft09 and lp85 only (356 and 1,442 clicks;
  1,518 on lp85 with the repairs). On the five other games with clicks only
  it never started, with the repairs or without, so they changed nothing
  there: 10 levels against 10 and 11.
- **The explorer's two (A1, A2) ran everywhere and added no level.** The
  explorer's clock took a bar from Goose on seven games, two of them
  held-out (cn04, wa30; and dc22, g50t, ls20, m0r0, tr87). On every game
  with keys some game overs were not booked against a move (1,118 of 2,153
  in the 36 runs). The explorer's levels: 9, against 9 and 10.
- **They cost one level, on a held-out game.** sp80, seed 19: Goose cleared
  level 1 at action 161 in all three runs, and the explorer then cleared
  level 2 at action 4,675 in both control runs. With the repairs it had
  not cleared it by action 5,000. Which of the two
  repairs changed its path was not looked at: that needs a held-out game's
  recording.
- **tu93, seed 19:** the first control run did not clear level 4 in its last
  3,200 actions; the repaired arm and the second control did, in 626 and 680.
  One run, so not counted as the repairs'.
- **New about the explorer itself:** in its own test it cleared no level
  outside cd82 and tu93. Here, without the repairs, it cleared sp80's level 2
  in 4 of 4 control runs.
- **No error in 150 runs.** No move went by unseen, and every move the
  planner or the explorer chose was the move sent.
- **Cost: none.** 111 ms per action against 111 and 110 at the median; a run
  took 9.2 minutes.

## What the written expectation got right and wrong

| Written before the runs (`kp-fixes-test.md`) | What happened | |
|---|---|---|
| lp85: 8 levels in each repaired run, against 5 in a control run: +6 | 8 and 8, against 5 and 5 twice: +6 | right |
| lp85 is what the bar is most likely to be made of | all four control runs ended on 5, so lp85 put nothing into the bar | **wrong, and it is why the bar was 6** |
| ft09: 6 levels in every run of every arm | 6 in all six | right |
| cd82 and tu93 as `SOT-KP21`: 2 and 4 a run | cd82 2 in all six; tu93 4 and 4, against 4 and 3, and 4 and 4 | right, but for one control run |
| m0r0: +0 or +1 | +0 | right |
| dc22, g50t, ls20, tr87: the same count | dc22 the same; the three others moved by one level 1 each way | level 1 moved them |
| The five other games with clicks only: between -1 and +1 | 10 against 10 and 11; the planner never started | right |
| The 11 held-out games with keys: between -1 and +1 | 11 against 10 and 10: +1 | right; it is +2 of Goose's level 1 and -1 of the explorer's (sp80) |
| `SOT-KP21` and `SOT-KP21B` near 59 each | 59 and 60 | right |
| `SOT-KP21F - SOT-KP21` about +6, between +2 and +9 | +8 | inside the range |
| The bar was 10 and 9: the rule more likely says "inside the noise" | the bar was 6, and +8 is above it | **wrong: it passed** |

## Did the test work?

| Check | Result |
|---|---|
| The run set | 150 of 150 runs, each in the manifest once. None failed and none was retried (there is no `failed.tsv`). 142 played 5,000 actions; the six ft09 runs and the two repaired lp85 runs stopped before, because they won the game |
| The frozen code | Started from `7c46619` with a clean tree. Code hash `0ef1066272311b79` and settings hashes `991f479318fce2d0` and `929b047c1c8c3253`, as registered, and the same after the runs. No file a run loads differs from `35fe3d1` |
| The arms | `SOT`'s flags in all 150 `run_config.json`. The repairs' settings in the 50 `SOT-KP21F` runs only |
| Sanity anchor | `SOT-KP21` 59 and `SOT-KP21B` 60: inside 40 to 80, and at the 59 expected |
| The verdict | Run once. `kp_fix_verdict.py` is unchanged (sha256 starts `1a8e270b21ec2ebb`). The totals by budget, the pair counts and the intervals were counted a second time by `tools/levels_by_budget.py` and agree |
| Changes after the start | None |
| Looks before the end | At 00:48, 02:05 and 03:39 (4, 36 and 77 runs in): settings, errors and how each run ended. No level count was read, and nothing was changed, stopped or rerun |

## What it means

- **The planner's repairs work, on the game they were found on.** lp85 is
  won where it stopped at 5 levels, in every run and from every recording,
  about 700 actions after Goose's level 1.
- **They reach no other game.** The planner still starts on ft09 and lp85
  only. On the other click games its limit is the one the planner's test
  found: the screen does not stay on a level's slots.
- **The explorer's repairs fix what the recordings show and add nothing at
  5,000 actions.** On the six games with keys of the dev and seen tiers the
  later levels are the ones it had. On a held-out game they cost a level at
  one seed.
- **The pass is narrow.** +8 against 6. The six levels of lp85 alone would
  equal the bar and not clear it; the other two are Goose's level 1. And the
  bar is a yardstick that moved from 10 and 9 to 6.
- **What is solid is the lp85 result itself,** because it repeats exactly:
  the same levels, in the same number of actions, in every run.

## Limits

1. **One game.** Six of the eight levels are lp85's, and lp85 is where the
   four repairs were found. It is a tuned-tier result, as the planner's own
   test was.
2. **Two seeds, 5,000 actions.**
3. **The bar is a yardstick.** It is estimated from 50 differences, and it
   was 6 here because the control runs agreed more than in the two tests
   before.
4. **The held-out tiers show nothing:** 17 against 16 and 16.
5. **The explorer's repairs are not separated from the planner's.** One arm
   has both. What each did is read from where the levels are, not from an
   arm of its own.
6. **The base is `SOT-KP21`,** which is not adopted.

## Open, Matt's

Items 2 to 4 are not decided or done.

1. ~~Whether the branch `kp-fixes` is merged.~~ **Decided 3 Dec:** at Matt's
   word it was merged into `glassbox`, with `kp` and `goose-screen3` under
   it.
2. **Whether the explorer's two repairs stay switched on in `kp_fix.toml`.**
   They added no level and cost one on sp80 at one seed. The planner's four
   could be kept alone; that file was not run on the GPU.
3. **How the report names the repaired agents.** The groupmate's files are
   unedited; the behaviour is not theirs any more on lp85.
4. **What the pass leads to.** There is no preset, and the base is not
   adopted.

## Files

| | |
|---|---|
| The test and its rule | [`kp-fixes-test.md`](kp-fixes-test.md) |
| The repairs, the checks on recordings, the dev sweep | [`kp-fixes.md`](kp-fixes.md) |
| The verdict page and one row per run | `results/kp/test_fix/20261121_003919/verdict.md`, `runs.csv` |
| The runs | `results/kp/test_fix/20261121_003919/runs/<arm>/<game>_s<seed>/`; a run's `kp/` folder holds `kp_stats.json`, `events.jsonl` and `store.json` |
| The figure and the table by game | `figures/repairs_test.png`; `results/kp/test_fix/per_game.md` |

```bash
FIXTEST=1 uv run python experiments/kp/kp_test.py verdict        # the verdict page again
M=results/kp/test_fix/20261121_003919/manifest.tsv
uv run python tools/levels_by_budget.py --base $M:SOT-KP21 --new $M:SOT-KP21F --budgets 1000,2000,5000 --by-game
uv run python experiments/kp/sweep_table.py --by-game --arms "SOT-KP21=$M:SOT-KP21" "SOT-KP21F=$M:SOT-KP21F" "SOT-KP21B=$M:SOT-KP21B"
uv run python experiments/kp/ladder_chart.py --out results/kp/test_fix/chart_test --colours 5,6 \
    --series "SOT + E20 + E21=$M:SOT-KP21+$M:SOT-KP21B" "SOT + E20 + E21 + repairs=$M:SOT-KP21F"
```
