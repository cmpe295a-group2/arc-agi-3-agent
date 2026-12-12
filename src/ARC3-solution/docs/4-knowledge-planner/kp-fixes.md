# Knowledge Planner: nine repairs to the planner and the explorer (20 Nov 2026)

**In one line.** The recordings of the two tests show where the groupmate's
planner (E20) and explorer (E21) stop, and nine small repairs were made from
outside their files, each behind its own setting. On recordings the planner's
four repairs take lp85 from 4 planned levels to a win (all 8 levels) from 15
of 15 recordings, and leave ft09 as it was (won from 20 of 20, with the same
clicks). The explorer's two repairs add one level in 35 recordings (64
against 63). With them the explorer playing alone from the first move clears
tu93's four levels and ls20's level 1 from every recording, but never dc22's
or g50t's level 1, so "the explorer on level 1 too" is a separate arm with a
hand-back rule. **On the GPU, on the ten dev and seen games at seeds 11 and
12, the repaired arm ended on 51 levels against 48 without the repairs: lp85
won in every run (8 and 8 levels where it was 5 and 7), the same count on
eight games, one level fewer on vc33, which is Goose's.** The explorer on
level 1 ended on 50. **Their registered test on all 25 games cleared the
noise: 67 levels against 59 and 60, +8 against a bar of 6; six of the eight
are lp85's** ([`kp-fixes-results.md`](kp-fixes-results.md)).

**Status: exploratory.** Built and checked on dev and seen games only. No
game's source was read for a held-out game, and no recording of one was used.
Nothing is adopted and there is no preset. The registered test of the repairs
on all 25 games is [`kp-fixes-test.md`](kp-fixes-test.md), and its results
are [`kp-fixes-results.md`](kp-fixes-results.md).

Asked by Matt on 20 Nov, after the explorer's test: implement the changes
found in the review of that day, and run what is needed overnight. The two
tests are [`kp-results.md`](kp-results.md) and
[`kp-explorer-results.md`](kp-explorer-results.md).

## How the repairs are made

The groupmate's files in `custom_agents/kp_ref/` are not edited (the test that
checks their hashes still passes). Each repair is a short function in
[`custom_agents/kp_fixes.py`](../../custom_agents/kp_fixes.py), put in place
by the bridge at run time for the one agent of the run, and switched on by its
own setting. Every setting's default is the reference's behaviour: `kp.toml`
and `kp_e21.toml` keep the hashes their tests recorded (`d468480ec9387b71`,
`991f479318fce2d0`), and with them the offline check of the explorer gives
the rows it gave before, 28 of 28 (`results/kp/fixes/base_e21/`).

Two settings files switch repairs on:

| File | Arm | What is on |
|---|---|---|
| `experiments/kp/kp_fix.toml` | `SOT-KP21F` | B1, B3, B4, B6 (the planner) and A1, A2 (the explorer) |
| `experiments/kp/kp_fix_l1.toml` | `SOT-KP21X` | the same, and A3: the explorer on level 1 too |

## Where the planner lost levels: lp85

lp85 has 8 levels. In 13 GPU runs with the planner that cleared level 1
(seeds 11, 12, 14, 16, 17), it ended on 5 levels in 10 and on 7 in 3:

| Level | What happened | Why |
|---|---|---|
| 2 to 4 | planned, in 265 to 380 actions together | |
| 5 | the planner gave up after 231 to 257 clicks ("41 wrong predictions"); Goose then cleared it in 100 to 2,200 more actions | **B1** |
| 6 | "no rule left that fits" in 10 of 13 runs, and the level was never cleared (1,800 to 3,900 actions); planned in the 3 others | **B3**, and **B6** once level 5 is planned |
| 7 | planned where level 6 was | |
| 8 | "no rule left that fits" in 3 of 3 | **B4** |

## The planner's repairs

| | Setting | The defect | The repair |
|---|---|---|---|
| **B1** | `[see] edge_objects = "drop"` | Level 5 is narrower than the screen, so a strip 4 cells wide stands beside the step bar in column 0. The strip is 320 cells, and E20 calls a colour background only above 327 cells. Strip and bar are one object that changes whenever the bar ticks, so every prediction counts as wrong: all 4 buttons hit the 12-press verify cap and the planner gives up at 41 wrong predictions | An object that holds every cell of the first or last row or column is left out of the parse. E20 already leaves out a border line one cell thick |
| **B3** | `[planner] refuted_rules = "last"` | A goal rule refuted once is never tried again. In 10 of 13 runs the rule that clears levels 6 and 7 ("for every mark, some nearest tile has the same colour") is refuted once, on level 2, and confirmed on levels 1, 3, 4 and 5. Level 6 has no frame, so the two rules left cannot be read there | Rules never refuted come first, as before. After them come the rules confirmed on more levels than they were refuted on |
| **B6** | `[planner] probe = "unclicked"` | E20 probes the kinds of object whose click changed something on an earlier level, and the kinds it has never seen. A button that stood on an earlier level and was not clicked there is neither. With level 5 planned in 25 clicks, six of level 6's seven buttons stay unknown ("no plan, and no new board within reach") | After E20's own probes, one click on each object of a kind nobody has clicked yet. A kind that was clicked and did nothing is still left alone |
| **B4** | `[planner] mark_sizes = "apart"` | E20 names a mark by its shape with the size divided out. On level 8 the 21 tiles that no button moves are "marks" like the 12 real ones (33 marks), and the rule then asks something of every tile: no plan | After a mark rule, the same rule on each size of mark the level has, smallest first. The rule on all sizes together is still tried first |
| B2 | `[planner] verify_cap = <n>` | Three quarters of the planner's clicks on lp85 are verify presses (551 of 721), because a button can be settled only if every moved tile has one possible source, and tiles of one colour prevent that | A setting for E19's own constant (12). **Left at 12 and not tried:** lp85 is won inside 800 actions with it, and no other game verifies (ft09's clicks recolour, and E19 verifies moves only) |

**On recordings** (the planner takes over after Goose's recorded level 1 and
plays alone; every ft09 and lp85 recording of the plan's list, 20 and 15 with
a level 1; `results/kp/fixes/p*/`):

| Settings | lp85: levels cleared, of 8 | Where it stopped | ft09 |
|---|---|---|---|
| the reference | 4 from 15 of 15 | level 5: 41 wrong predictions | won from 20 of 20 |
| B1 | 5 from 15 of 15 | level 6: no rule left (10), no plan (5) | the same 20 rows |
| B1 + B3 | 7 from 10, 5 from 5 | level 8: no rule left (10); level 6: no plan (5) | the same |
| B1 + B6 | 7 from 5, 5 from 10 | level 8 (5); level 6: no rule left (10) | the same |
| B1 + B3 + B6 | 7 from 15 of 15 | level 8: no rule left | the same |
| **B1 + B3 + B6 + B4** | **8 from 15 of 15: the game is won** | | **the same 20 rows** |

With all four, levels 2 to 8 take 757 or 763 actions (104, 45, 227, 73, 56,
71 and 187 a level, or 94 and 75 on levels 2 and 7), where Goose alone
needed 100 to 2,200 for level 5.

**Level 8 is not cleared by a plan.** With B4 the planner tries the mark rule
three ways there (all 33 marks, the 7 small ones, the 26 tiles). None gives a
plan. While a rule is being tried, each failed plan is followed by one click
towards a board not seen before, and the level ends on the 77th such click.
The reference gives up after 31. So what B4 adds on level 8 is more of the
planner's own fallback search, and that it ends the level is true of this
level, not a property of the repair.

## Where the explorer stopped

In its test the explorer cleared 8 levels, all on cd82 and tu93, and none of
the 14 later levels it entered on ten other games. Two defects explain part
of that, and the recordings show both.

| | Setting | The defect | The repair |
|---|---|---|---|
| **A1** | `[explore] clock = "agent"` | E21 looks for a step bar on the two outermost rows and columns only, and needs a line to change on 60% of moves. On four of the six dev and seen games with keys where it played it misses the bar, or half of it (table below). Every screen then looks new: its graph never closes and it cannot walk back to a screen it knows | Goose's own bar detector (the `bars` upgrade) has the bar on all six. The bridge gives E21's clock the rows and columns of Goose's mask that hold a bar. E21's graph then starts again once, as it does when its own detector finds a line |
| **A2** | `[explore] deaths = "not_clock"` | When a life ends E21 marks the last move deadly, and never tries or walks it again. On cd82, dc22, g50t, ls20 and m0r0 every game over is the step bar running out (every life of a level has the same length: 100, 192, 130, 66 to 70, 151 moves); on tu93 about half are | A game over that comes within a tenth of the level's longest life so far is the clock's: E21 books nothing against the move. The first game over of a level is booked as before, and a move is spared once |
| A3 | `[explore] level1 = "e21"` | Level 1 is Goose's and takes most of a run: 1,200 to 2,200 actions on tu93, 800 to 2,900 on ls20 | The explorer plays level 1 too, for its first `level1_moves` moves there (1,500); a level 1 not cleared by then goes back to Goose. **Its own arm**, see below |
| A5 | `[explore] level_end = "skip"` | E21 learns the jump from a cleared level's last screen to the next level's first as a piece moving | That one transition teaches no movement. **Left off:** it changes no level on the 35 recordings |

What E21's clock had by itself, and what it took from Goose (35 recordings,
`results/kp/fixes/final_keys/takeover.md`):

| Game | The bar | E21's own clock | Taken from Goose | Game overs | ... of them the clock's, not booked |
|---|---|---|---|---|---|
| cd82 | row 63 | row 63 | | 335 | 315 |
| tu93 | row 63 | row 63 | | 1,103 | 476 |
| ls20 | rows 61 and 62 | row 62 | row 61 | 178 | 100 |
| dc22 | row 63 | | row 63 | 230 | 184 |
| g50t | row 63 | | row 63 | 112 | 101 |
| m0r0 | rows 0 and 63 | | rows 0 and 63 | 222 | 188 |

**On recordings, after Goose's level 1** (the explorer plays the later levels
to action 5,000; where it has nothing left to try, a key drawn at random
stands in for Goose's move; 35 recordings of the six games, tr87 has no level
1 in them; `results/kp/fixes/x*_stand/`):

| Settings | Levels | cd82 | dc22 | g50t | ls20 | m0r0 | tu93 |
|---|---|---|---|---|---|---|---|
| The recordings' Goose | 52 | 7 | 7 | 3 | 4 | 7 | 24 |
| E21 as received | 63 | 14 | 7 | 3 | 4 | 7 | 28 |
| A1 | 63 | 14 | 7 | 3 | 4 | 7 | 28 |
| A2 | 63 | 14 | 7 | 3 | 4 | 7 | 28 |
| **A1 + A2** | **64** | 14 | 7 | 3 | 4 | **8** | 28 |
| A1 + A2 + A5 | 64 | 14 | 7 | 3 | 4 | 8 | 28 |

So the two repairs together add one level (m0r0's level 2, from 1 of 7) and
lose none. They change what the explorer does more than what it clears: on
dc22 and g50t, with the bar out of its screens, it runs out of moves to try
after 7,060 and 3,793 moves and hands the other 10,702 and 1,101 to Goose,
where before it never gave a move back. On ls20, m0r0, cd82's level 3 and
tu93's level 5 it searches to the cap without clearing the level.

**The explorer alone, from the first move** (no recorded move is fed; the same
stand-in; 43 recordings of the seven games; `results/kp/fixes/s*_start/`,
`final_l1/`):

| | Levels | cd82 | dc22 | g50t | ls20 | m0r0 | tr87 | tu93 |
|---|---|---|---|---|---|---|---|---|
| The recordings' Goose | 52 | 7 | 7 | 3 | 4 | 7 | 0 | 24 |
| E21 as received, from the first move | 21 | 14 | 0 | 0 | 0 | 7 | 0 | 0 |
| A1 + A2, from the first move | 54 | 14 | 0 | 0 | 5 | 7 | 0 | 28 |
| Level 1 by the explorer at action | | 570 | never | never | 611 | 1,026 | never | 407 |
| Level 1 by Goose at action (range) | | 478 to 1,556 | 1,139 to 4,610 | 2,047 to 4,266, or never | 814 to 2,922, or never | 294 to 1,567 | never | 1,193 to 2,175 |

The explorer draws no random number, so it plays the same game from every
recording. With the two repairs it goes from 21 levels to 54: tu93's four
levels by action 1,690 from 7 of 7 (it cleared none before), and ls20's level
1 from 5 of 5. It does not clear dc22's, g50t's or tr87's level 1: on dc22 it
has nothing left to try after 473 moves and on g50t after about 1,200, and on
tr87 it searches to the cap. The stand-in for Goose there is a random key,
which is much weaker than Goose, so the 54 understates a real run on those
three games and says nothing about how many of Goose's level 1s are lost.

That is why A3 has a hand-back rule (1,500 moves, above the 1,026 of the
slowest level 1 it clears) and its own arm, and is not in `kp_fix.toml`: on
recordings it does not meet "more levels, none lost".

## The same checks on seeds the repairs were not built on

The recordings above are from seeds 0, 11, 12, 14 and 15. The explorer's
test left recordings of the same ten games at seeds 16 and 17 (its two
control arms; level 1 is Goose's own in them). Nothing was changed after
these were run (`results/kp/fixes/new_base/`, `new_fix/`, `new_l1/`):

| Seeds 16 and 17 | lp85 (4 recordings) | ft09 (4) | The games with keys (23 with a level 1): levels, against Goose's 31 |
|---|---|---|---|
| `kp_e21.toml` (as tested) | 4 levels from 4 of 4 | won from 4 of 4 | 34 (tu93 10: one recording better, one worse) |
| `kp_fix.toml` | **won from 4 of 4** | won from 4 of 4 | 36 (cd82 8 against 4, tu93 12 against 11, no recording worse) |
| `kp_fix_l1.toml`, from the first move | | | 32 of 28 recordings' 31: tu93 16 against 11, ls20 4 against 3, dc22 0 against 4, g50t 0 against 4, tr87 0 against 1 |

On vc33, the one other dev game with clicks only, `kp_fix.toml` gives the
rows `kp_e21.toml` gives (the planner never starts there, 20 of 20). And
`kp_fix.toml` gives on ft09 and lp85 the 36 rows the planner's four repairs
gave alone.

## What was not built

| From the review of 20 Nov | Why not |
|---|---|
| A4: tell Goose's map when a move was not its own | It is in Goose (`return_map.py`, `upgrades.py`), and nothing offline can show an effect. Left as a note (Matt, 20 Nov) |
| A6: the keyboard planner E22 | It lost levels to E21 in the probe, it reads walls only where they are objects, and it inherits A1 and A2 |
| B5: Goose's bar mask for the planner, frozen per level | By estimate it moves only dc22, from 42% to 73% of level-1 screens on the slots, and the planner needs 95% |
| The return map marking a move dead on any game over; a random key on a frame of the wrong shape | Both are in the adopted Goose and need their own switch, CPU check and test. Left as notes (Matt, 20 Nov) |

## The dev sweep on the GPU

**Written before the sweep.** `SOT-KP21F` and `SOT-KP21X` x the ten dev and
seen games x seeds 11 and 12 x 5,000 actions = 40 runs (`FIX=1` in front of
`kp_test.py`). Exploratory, with no rule: two runs of one agent come 2 levels
apart on these ten games. The arms already run on these seeds stand beside
them: `SOT-KP21` 48 levels (24 a seed), `SOT-KP` 44 and 46.

Expected: lp85 8 and 8 where it was 5 and 7, the rest as `SOT-KP21`, so
`SOT-KP21F` near 52. `SOT-KP21X` the same with tu93 at 4 and 4 and ls20's
level 1 sure, and with dc22, g50t and tr87 at risk.

**The registered test's arm is `SOT-KP21F`, whatever this sweep shows.** It is
the settings file that met "more levels, none lost" on recordings.
`SOT-KP21X` is run here to see what the explorer on level 1 does with the
real Goose behind it.

**Results** (20 Nov 23:14 to 21 Nov 00:36;
`results/kp/dev_fix/20261120_231444/`). 40 of 40 runs, none failed, no error
in the planner's files and no move unseen. A run took 546.5 seconds at
the median (551.5 for `SOT-KP21X`).

![The ten dev and seen games, six agents](figures/repairs_dev_games.png)

Levels by 5,000 actions, written `seed 11, seed 12`:

| Game | `SOT-KP21` (run 20 Nov) | `SOT-KP21F` | `SOT-KP21X` | |
|---|---|---|---|---|
| **lp85** | 5, 7 | **8, 8** | **8, 8** | won at action 1,072 and 916 (`SOT-KP21X`: 975 and 922): level 1 by Goose, seven levels by the planner |
| ft09 | 6, 6 | 6, 6 | 6, 6 | won in every run |
| tu93 | 4, 4 | 4, 4 | 4, 4 | level 4 at action 3,181 and 2,956; 3,016 and 2,335; 1,691 and 1,691 |
| cd82 | 2, 2 | 2, 2 | 2, 2 | |
| ls20 | 1, 1 | 1, 1 | 1, 1 | level 1 at 601 and 1,189; 2,818 and 1,789; 612 and 612 |
| m0r0 | 1, 1 | 1, 1 | 1, 1 | |
| dc22 | 1, 1 | 1, 1 | 1, 1 | `SOT-KP21X`: Goose's level 1 after the explorer ran out of moves, at 4,743 and 1,975 |
| g50t | 0, 1 | 0, 1 | 0, 0 | `SOT-KP21X` has no level 1 at seed 12, where Goose cleared it in the two other arms |
| vc33 | 3, 2 | 2, 2 | 2, 2 | Goose's game: the planner starts there in no arm |
| tr87 | 0, 0 | 0, 0 | 0, 0 | |
| **All ten** | **23, 25 = 48** | **25, 26 = 51** | **25, 25 = 50** | |

| Levels completed by | `SOT-KP21` | `SOT-KP21F` | Difference | Pairs better / same / worse | 95% interval, games resampled |
|---|---|---|---|---|---|
| 1,000 actions | 27 | 33 | +6 | 3 / 14 / 3 | [-5, +22] |
| 2,000 actions | 41 | 44 | +3 | 5 / 11 / 4 | [-6, +14] |
| **5,000 actions** | **48** | **51** | **+3** | **2 / 17 / 1** | [-3, +12] |

- **lp85 is won in every run:** 8 levels in 4 of 4, by action 916 to 1,072,
  where the arm without the repairs had 5 and 7. With the smoke run that is
  5 GPU runs of 5, as the recordings said (19 of 19).
- **The rest of the +3 is chance.** +4 on lp85, -1 on vc33, where every level
  is Goose's own in every arm.
- **Who cleared the levels** in `SOT-KP21F`: the planner 24 (ft09 10, lp85
  14), the explorer 8 (cd82 2, tu93 6), Goose 19. Without the repairs: 18, 8
  and 22.
- **The explorer's two repairs ran and changed no count.** Its clock took 12
  bar lines from Goose in the 20 runs, and 506 of 976 game overs were not
  booked against a move. The explorer's levels are the ones it had before.
- **The explorer on level 1 (`SOT-KP21X`) is not better: 50 against 51.** It
  clears level 1 sooner where the recordings said it would (tu93 at action
  408 against 1,660 and 894; ls20 at 612 against 2,818 and 1,789), and that
  buys no level at this budget: it does not clear tu93's level 5 in the 3,300
  actions it then has, or ls20's level 2 in 4,400. It costs g50t's level 1 at
  one seed, and dc22's came at action 4,743 at one seed.

**How to read it.** +3 on ten games is inside what chance moves these totals
by. What carries weight is lp85, which repeats exactly: won from every
recording and in every GPU run. The registered test asks whether that, and
whatever the repairs do on the 15 other games, shows in the 25-game total.

```bash
G=tu93,tr87,dc22,g50t,vc33,ft09,m0r0,cd82,ls20,lp85; L=results/kp/ladder/20261120_102540/manifest.tsv
T=results/kp/test/20261119_181131/manifest.tsv; E=results/kp/dev_e21/20261120_112115/manifest.tsv
F=results/kp/dev_fix/20261120_231444/manifest.tsv
uv run python experiments/kp/ladder_chart.py --out results/kp/dev_fix/chart_dev_games --games $G \
    --series "Baseline=$L:goose" "Adopted=$L:adopted" "SOT=$T:SOT+$T:SOT2" "SOT + E20=$T:SOT-KP+$E:SOT-KP" \
    "SOT + E20 + E21=$E:SOT-KP21" "SOT + E20 + E21 + repairs=$F:SOT-KP21F"
uv run python experiments/kp/sweep_table.py --by-game --games $G --arms "SOT-KP21=$E:SOT-KP21" "SOT-KP21F=$F:SOT-KP21F" "SOT-KP21X=$F:SOT-KP21X"
uv run python tools/levels_by_budget.py --base $E:SOT-KP21 --new $F:SOT-KP21F --budgets 1000,2000,5000 --by-game
```

## Limits

1. **Tuned-tier evidence.** Every check above is on dev and seen games, and
   lp85 is one of the two games the planner was already known to work on.
2. **The planner's four repairs were found on one game.** Whether any of them
   matters on another game is what the registered test asks.
3. **Level 8 of lp85 ends on a search step, not a plan** (above).
4. **The explorer's repairs barely change the level count at 5,000 actions.**
   They fix what the recordings show, and the explorer is still a
   breadth-first search of a state space that is often too large.
5. **A3's 1,500 moves is a number read off four games.**

## Files

| | |
|---|---|
| The repairs | `custom_agents/kp_fixes.py`; where they are put in place: `custom_agents/kp_bridge.py` |
| Settings | `experiments/kp/kp_fix.toml`, `experiments/kp/kp_fix_l1.toml` |
| Tests | `tests/test_kp_fixes.py` (18), `tests/test_kp_fix_verdict.py` (4): 387 live tests pass |
| The checks on recordings | `results/kp/fixes/` (one folder per settings file tried; `takeover.md` in each) |

```bash
uv run python tools/kp_offline.py takeover --config experiments/kp/kp_fix.toml --games ft09,lp85 --out <folder>    # the planner (about 25 minutes: level 8 is slow)
uv run python tools/kp_offline.py takeover --stand-in --config experiments/kp/kp_fix.toml --out <folder> \
    --games cd82,dc22,m0r0,g50t,ls20,tu93,tr87 --runs <the probe's four manifests>                                  # the explorer after Goose's level 1
uv run python tools/kp_offline.py takeover --from-start --config experiments/kp/kp_fix_l1.toml --out <folder> ...   # the explorer alone
FIX=1 uv run python experiments/kp/kp_test.py plan        # the dev sweep: also start, status, pause, resume
FIXTEST=1 uv run python experiments/kp/kp_test.py plan    # the registered test: also start, status, verdict
```
