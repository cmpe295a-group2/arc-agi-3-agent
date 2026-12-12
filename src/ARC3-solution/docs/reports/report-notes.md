# Notes for the final report

This page holds what the final report (Mon 7 Dec 2026) takes from the repo: an
outline, the claims as they hold, every test with its noise yardstick, the
costs, the limits, the outside numbers and the credits. Every number was
checked on 3 Dec against the page or run named beside it, and on 5 Dec for the
final ladder and the SOT confirm, the two registered results added since (run
4-5 Dec). The re-scorings dated 3 Dec (the September intervals, `SOT` paired
at new seeds, the scores on the benchmark's own scale) are descriptive or
exploratory. One row per run of the project's
tests is in [`runs.csv`](runs.csv) (1,963 runs in seventeen run sets: the
fourteen registered online tests of section 4, two exploratory sets the
figures read before the final ladder (upgrade screen 3 and the 20 Nov
ladder), and A0 run again of 19 Oct; written by
[`make_runs_table.py`](make_runs_table.py)). Screen rounds 1 and 2 and the
planner's three dev sweeps are not in it. The figures are
[`impact_levels.png`](impact_levels.png), [`impact_tiers.png`](impact_tiers.png),
[`impact_efficiency.png`](impact_efficiency.png) and
[`impact_by_game.png`](impact_by_game.png), each with a PDF beside it, drawn by
[`make_impact_charts.py`](make_impact_charts.py); their numbers are in
[`impact_seed_totals.csv`](impact_seed_totals.csv) and
[`impact_by_game.csv`](impact_by_game.csv).

Two terms used below. "Levels a seed" is the levels completed on the 25 games
by one run of each game. "Better / same / worse" counts (game, seed) pairs.

## 1. An outline that fits the evidence

[`glassbox-plan.md`](../3-glassbox/glassbox-plan.md) section 11 is the outline
of 16 Oct, kept as written. The carry test, upgrade screen 3 and the Knowledge
Planner came after it, so the report follows this one.

1. **Introduction.**
   - ARC-AGI-3 (ARC Prize 2026): turn-based games with no instructions. An
     agent must find out by playing what its moves do and what ends a level.
     The 25 public games hold 183 levels, 549 over three seeds. The
     semi-private and private sets (55 games each; arXiv 2603.24621, Table 1)
     were not played here.
   - Goose: StochasticGoose, built at Tufa Labs for the ARC-AGI-3 Agent
     Preview Competition (section 10). A small CNN that learns, while it
     plays, which moves change the screen, and samples its moves from that.
   - The problem, stated with the September baseline (not "the level-2/3
     ceiling"). Goose as run in semester 1 completed 54 of the 549 levels
     (Plan B's A0: 25 games x 3 seeds x 100,000 actions, 17-19 Sep). 11 of the
     25 games completed a level. The best level per game was none on 14
     games, 1 on 7, 2 on 3 (ar25, cd82, ft09), and lp85 was won outright (all
     8 levels) at one seed, which its September recording counts as 7
     (section 7)
     ([`plan-B-confirm-sweep-results.md`](../1-goose-upgrades/plan-B-confirm-sweep-results.md)).
     In semester 1's July sweep (25 games x 1 seed x 100,000) no game
     completed more than 2 levels: 11 completed one, and 4 of them a second
     (`results/sweeps/all25_20260727_225826.log`).
   - The questions: how far does exploration alone go, and do a local LLM's
     checked rules add to it?
   - Related work: `glassbox-plan.md` section 13 (33 references, R1 to R33)
     and the review of published work of 10 Nov
     ([`improvement-lists-2026-11-10.md`](../../future/improvement-lists-2026-11-10.md)).
2. **Goose's upgrades, no LLM** ([`docs/1-goose-upgrades/`](../1-goose-upgrades/)).
   54 → 79 (the novelty label) → 101 to 112 (`mb_gated_att`), each step
   adopted by a rule written before its run. The return map alone did not
   meet its rule. Then the carry test (registered, FAIL, 13 Nov) and upgrade
   screen 3 (exploratory, 16-17 Nov), whose `SOT` then beat the adopted Goose
   in two registered tests at 5,000 actions (the final ladder, 40 levels
   against 31; its confirm, 62 against 46). In the confirm the same upgrades
   without the extra training (`SO`) made 65, with no rule. Where the gains
   are: section 3.
3. **What the LLM added, and why not.** The judge (at chance), the Coach (21
   hits against 21.2 expected by chance), Rulebook v1 (2 of 8; rules did not
   carry to the next level) and Rulebook v2 (0.0% wrong after re-fitting, but
   2 of 8: too few exact rules). Each stopped at its gate
   ([`docs/2-llm-history/`](../2-llm-history/)). Then Glassbox, G0 to G4
   ([`docs/3-glassbox/`](../3-glassbox/)): G1 and G3 failed offline; online,
   G2 failed, dev sweep 2 passed and G4 passed inside the noise; the carry
   test then found no effect of the guide's LLM-free part. The funnel is the
   diagnosis: seeing is not the main loss; writing exact, trusted rules is.
4. **The planner, a demonstration on tuned games**
   ([`docs/4-knowledge-planner/`](../4-knowledge-planner/)). A groupmate's
   planner (their E20) behind Goose: +18 at 5,000 actions in its registered test, all of it on
   ft09 and lp85, the games it was built on, and +8 with six of the nine
   repairs switched on, four to the planner and two to the explorer (six of
   the levels on lp85, two Goose's level 1, which is chance). The groupmate's
   explorer stayed inside the noise. The held-out games are flat. The final
   ladder repeated it on new seeds: the planner +23 over `SOT` (ft09 +9, lp85
   +10, and +4 of Goose's own where it made no click), the explorer and the
   repairs +3 more.
   On the benchmark's own scale ft09 scores 77.01% and lp85 46.95%, and 0
   under the 5x cut-off (section 9). How the method is named and credited is
   still open (`kp-plan.md` section 2.3).
5. **Limits** (section 7).
6. **What next** ([`future/README.md`](../../future/README.md)). A registered
   test of `SO`, which did as well as `SOT` in the SOT confirm at the adopted
   Goose's speed, and `SO` or `SOT` at 100,000 actions (about 56 GPU-hours for
   `SOT`). The explorer on level 1 in a longer
   run. A planner for games whose pieces move (the groupmate's E22 lost
   levels as it is). Level 1 by planning (in the planner's test, seeds 11 and 12, every
   screen of sb26 and sc25 sat on the slots, and no arm cleared their level 1). An LLM that proposes goal rules
   where no built-in rule fits (the planner's Phase 5). "LLM plays first,
   Goose takes over" (on hold; it needs the instructor's OK). A stronger,
   hosted rule writer (an exception to using only local models).

Two notes for the writing. In this repo **"the explorer" means the
groupmate's E21**. **Whether the Knowledge Planner becomes a fifth part is
still open**; until then the four parts stand (Goose's upgrades,
Glassbox, the previously tried methods, future methods) and the planner is
written up beside them.

## 2. The claims as they hold

Drafts in the report's voice.

**Goose.** With no LLM, two upgrades to Goose's exploration, each adopted by a
rule written before its run, raised the levels completed on the 25 public
games (3 seeds x 100,000 actions a game) from 54 to 79, and then to between
101 and 112. The novelty label (Goose learns whether a move reached a screen
not seen before on the level, not whether the screen changed) made 79 against
54 in one sweep of 17-19 Sep, with the two arms run game by game in turn (23
pairs better, 51 the same, 1 worse). The adopted agent, `mb_gated_att` (the
label, plus a map of the level that walks back to untried places only while
that pays, progress bars masked, and half credit for a screen new within an
attempt), made 112 on 27-28 Sep against those same 79 runs (31 / 36 / 8); no
novelty arm ran beside it. Run again unchanged on 7-8 Nov as G4's control,
the same code made 101. We report it as 101 to 112. Every change to the
agent's code between the two runs was checked move for move on the CPU
([`a0-fresh.md`](../3-glassbox/a0-fresh.md)), GPU runs are not replays, and
two sweeps of one agent differ by about 8 levels (one standard deviation of
the gap between two 75-run arms; [`g4-confirm.md`](../3-glassbox/g4-confirm.md)).
101 still passes the same rule against 79. Paired by game and seed, with 95%
intervals that resample games (`tools/paired_compare.py`, computed 3 Dec;
descriptive, not part of any rule): 54 → 79 is +25 [+12, +39]; 79 → 112 is
+33 [+8, +60]; 54 → 112 is +58 [+26, +94] (38 / 33 / 4); 79 → 101 is +22
[+1, +46] (19 / 49 / 7); 112 → 101 is -11 [-21, -2] (4 / 57 / 14). No game is
worse on every seed in the first four. Games with at least one level went
from 11 to 18 to 22 of 25. The tool was written on 24 Sep, after Plan B's
verdict of 22 Sep, and has printed intervals since 3 Oct. As recorded, 54,
79 and 112 are each one level short (a won lp85 run in each, section 7); no
verdict changes. Two later Goose
upgrades were not adopted: carrying colour no-ops and goal hints between
levels failed its registered test (13 Nov), and screen 3's three upgrades
(`SOT`) passed two registered tests, at 5,000 actions only (below). Pages: [`plan-B-confirm-sweep-results.md`](../1-goose-upgrades/plan-B-confirm-sweep-results.md),
[`upgrade-confirm-results.md`](../1-goose-upgrades/upgrade-confirm-results.md).

**Glassbox.** Glassbox adds a local LLM (Qwen3.8-27B, 4-bit) that writes small
rules about a game from Goose's recordings. Every rule is replayed against
every recorded move, and only rules that pass may steer Goose, through a guide
that skips clicks known to do nothing and favours the colours that vanished
or shrank most before a win. The guided agent passed its pre-registered
confirm: 110 levels against 101 for the same Goose run beside it (12 better,
57 same, 6 worse). The gap is inside the noise: about 1.1 standard
deviations, and the rule passes 36% of the time with no effect. No effect of
the guide on levels was shown, with or without the LLM's rules: its LLM-free
part, tested alone with a registered rule, did not make later levels come
sooner (23 level races against 22). In all, the registered online tests gave
two passes (dev sweep 2, 72 against 67; G4) and two fails (G2, 34 against 37,
where the LLM-free arm made 35; the carry test), all inside the noise. The
offline gates G1 (3 of 8 games, 5 needed) and G3 (0 of 792 template tries)
failed. G4 had no LLM-free arm, and outside the 8 dev games the guide used no
LLM output. The funnel ([`funnel.md`](../3-glassbox/funnel.md), 12 Nov) shows
where it stops. On the 8 dev games the seeing stage describes 83% of a
level's changing cases, a rule the checker admits gets 57% of them right, and
the book gets the whole screen right on 28% (the pooled book, mean over 8
games). On 8 held-out games the three are 78%, 40% and 5%. Seeing is not the
main loss; writing exact, trusted rules is. Online, 92% of the rules
re-fitted to a new level were never demoted, and what steered Goose was
almost all the LLM-free colour rule: the LLM's no-op rules added at most 3.6
points of covered moves (ft09). The 83% is the seeing stage's "explained"
measure, not yet confirmed as the perception number. The G4
wording is still open; this paragraph is the proposed text.

**The planner.** The Knowledge Planner is a Team B groupmate's planner (their
E20), run unedited behind Goose through a small bridge. Goose plays level 1.
At each level clear the planner learns what is clickable, what a click does
and which rule holds only on the solved board, then plans the next level to
that rule. It uses no LLM. In its registered test (25 games x 2 seeds x 5,000
actions, on Goose with screen 3's upgrades) it ended on 62 levels against 44
and 47 for two runs of the same base: +18 against a chance bar of 10. All of
the gain is on ft09 (+9) and lp85 (+10), the two games it was built on, with
those games' source code read. It made no click on any other game, the other
23 games went -1, and the 15 held-out games ended 18 against 17 and 18. On
ft09 it turns later levels from thousands of actions into tens: levels 2 to 6
in 178 actions, against 165 for the human baselines. Nine repairs were made
from outside the groupmate's files; six of them (four to the planner, two to
the explorer), switched on together, passed their own registered test: 67
against 59 and 60 (+8 against a bar of 6). Six of the eight are lp85's, which the
repaired planner now wins at both seeds; the other two are Goose's level 1,
which is chance. The groupmate's explorer (E21) stayed inside the noise (59
against 58 and 57). This is a demonstration on tuned games at 5,000 actions,
not a held-out result. Credit splits three ways: Goose (StochasticGoose, Dries
Smit's agent, with our upgrades) plays level 1; the planning is the
groupmate's E20, and E21 on games with keys; the bridge, the nine repairs,
`SOT` and the tests are ours. In the planner's test 18 of the 62 levels were
cleared by planning and 44 by Goose. With the repairs, lp85's behaviour is no
longer the groupmate's alone. The final ladder (registered, seeds 21 and 22)
ran every step side by side: the planner added 23 levels to `SOT` (ft09 +9
and lp85 +10, with no click on any other game), and the explorer with the
repairs 3 more. Pages: [`kp-results.md`](../4-knowledge-planner/kp-results.md),
[`kp-explorer-results.md`](../4-knowledge-planner/kp-explorer-results.md),
[`kp-fixes-results.md`](../4-knowledge-planner/kp-fixes-results.md),
[`kp-final-results.md`](../4-knowledge-planner/kp-final-results.md).

**`SOT`.** Upgrade screen 3 (16-17 Nov) tried three more Goose upgrades at
5,000 actions: a bandit over five map schedules (S), clicks chosen by shape
(O), and a training step on every action with the 16 newest moves in every
batch (T). All three together, `SOT`, were the best of seven arms at seed 0:
22 levels against 15 and 15 for two runs of the adopted Goose (+7, 95%
interval [+1, +13]). At seeds 11 and 12, which did not choose it, `SOT` led
the adopted Goose 44 to 32 (+12 [+3, +22]; 15 better, 31 same, 4 worse), but
with no rule registered. In the final ladder, registered before its runs
(seeds 21 and 22), `SOT` beat the adopted Goose by the confirm rule: 40
levels against 31 (+9 [+2, +17]; 12 better, 35 same, 3 worse; no game worse
at both seeds). Seven of the nine are first levels, and `SOT` also finished
level 1 sooner: where either arm finished it, `SOT` did so in fewer actions in
27 of 31 cases. Its own confirm, also registered (seeds 23 to 25), passed
too: 62 levels against 46 (+16 [+3, +29]; 19 better, 52 same, 4 worse; no
game worse on all three seeds). In that confirm `SO`, the same agent without
the extra training, made 65 (+19 [+10, +29], no rule); against it `SOT`
reached level 1 sooner but ended 3 levels behind (-3 [-12, +7]; one sweep of
each arm, and at screen 3's seed 0 `SOT` led `SO` 22 to 19). `SOT` takes 2.6 to 2.7
times the adopted Goose's time per action (90 against 34 ms in the confirm,
97 against 36 in the final ladder, four runs at a time); `SO` takes the same
as the adopted Goose. `SOT` is not adopted and has no preset. It has never
been run past 5,000
actions: one 100,000-action run takes about 3 hours, so 25 games x 3 seeds
would take about 56 GPU-hours. Pages:
[`upgrade-screen3-results.md`](../1-goose-upgrades/upgrade-screen3-results.md),
[`kp-ladder.md`](../4-knowledge-planner/kp-ladder.md),
[`kp-final-results.md`](../4-knowledge-planner/kp-final-results.md),
[`sot-confirm-results.md`](../1-goose-upgrades/sot-confirm-results.md).

## 3. What "held out" means, result by result

"Held out" on the pages means the 15 games that `tiers.py` sets aside. The
tiers were drawn and registered on 7 Oct 2026 (Rulebook v2's
pre-registration) for the LLM work, after Goose's upgrades were adopted (22
and 28 Sep):

- **dev (8):** tu93, tr87, dc22, g50t, vc33, ft09, m0r0, cd82;
- **seen (2):** ls20, lp85;
- **held out (15):** A/B-offline (8): ar25, lf52, re86, s5i5, sc25, sp80,
  su15, tn36; and untouched (7): bp35, cn04, ka59, r11l, sb26, sk48, wa30.

The two held-out tiers were drawn at random, with 3 of the 6 games that play
without ACTION7 in each ([`glassbox-prereg.md`](../3-glassbox/glassbox-prereg.md)
section 2). Goose's dev sweeps and screens before 28 Sep used 15 games, and 7
of tiers.py's held-out games were among them (ar25, bp35, cn04, re86, sp80,
su15, wa30). Every confirm ran all 25 games. All 25 are public games: nothing
was run on ARC-AGI-3's semi-private or private sets.

| Result | Chosen or built on | What "held out" means for it | On the games it was not chosen on |
|---|---|---|---|
| The novelty label (registered; adopted 22 Sep; 100,000 actions) | Plan B's dev sweep: dc22, ft09, g50t, lp85, ls20, tu93 x 3 seeds. Its diagnosis read semester 1's sweeps of all 25 games | the 19 games outside its dev sweep | Levels a seed at 100,000 actions: its 6 dev games 7.67 → 11.00 (+43%), the other 19 games 10.33 → 15.33 (+48%). It carried. On tiers.py's 15: 18 → 28 over 3 seeds, +10 [+3, +19] |
| The adopted Goose, `mb_gated_att` (registered; adopted 28 Sep; 100,000 actions) | 15 games: Plan B's 6; + re86, wa30 (the return map's dev test); + ar25, su15, tr87, vc33 (screen round 1); + bp35, cn04, sp80 (screen round 2) | no game is held out; 10 games were in no dev sweep or screen (below) | Novelty → adopted (27 Sep): the 15 swept games 19.33 → 28.33 (+47%); the 10 in no dev sweep or screen 7.00 → 9.00 (+29%; up on ka59, lf52, m0r0, s5i5, down on cd82, sb26). It carried less. On tiers.py's 15: 28 → 39, +11 [+0, +22] |
| Glassbox (G4: ADOPT, 8 Nov, inside the noise; 100,000 actions) | built and tuned on the 8 dev games; the 2 seen games for smoke tests | tiers.py's 15. The 8 A/B-offline games were run offline once (G3), the 7 untouched only inside G4. The book has no rules for them, so the guide used no LLM output there | G4, 3 seeds: 36 against 32 for the same-day Goose (A/B-offline 22 against 19, untouched 14 against 13). The same unguided code made 39 there on 27 Sep. The funnel on the 8 A/B-offline games: 78% / 40% / 5%, against 83% / 57% / 28% on the dev games |
| Screen 3's `SOT` (passed two registered tests, 5 Dec; not adopted; 5,000 actions) | all 25 games at seed 0, the best of seven arms | none: every game was played in the choice (prereg section 11, entry 10) | The final ladder (seeds 21, 22): 18 against 12 on tiers.py's 15, +6 [+0, +12]; 22 against 19 on the 10 dev and seen games. The SOT confirm (seeds 23 to 25): 23 against 17 on tiers.py's 15, +6 [-2, +15] (`SO`: 29, +12 [+5, +20]); 39 against 29 on the 10. At seeds 11 and 12 (no rule): 17 against 11 on tiers.py's 15, +6 [+0, +12] (7 / 22 / 1; with `SOT2` +7 [+1, +13]). Pooled with seed 0, where it was chosen: section 5 |
| The planner (E20), and the six repairs switched on in their test (registered tests, 19 and 21 Nov; 5,000 actions) | the groupmate built E20 on ft09 and lp85, with those games' source code read ([`kp-plan.md`](../4-knowledge-planner/kp-plan.md) section 1.3). The bridge and the repairs were built and checked on the 10 dev and seen games | tiers.py's 15: no run or recording of them was made or read for it before its test (prereg section 11, entry 11) | It made no click on any of the 15. Held-out levels: the planner's test 18 against 17 and 18; the repairs' test 17 against 16 and 16; the final ladder 18 against `SOT`'s 18, then 15 with the explorer and the repairs |
| The explorer, E21 (registered test, 20 Nov; 5,000 actions) | chosen by this project on cd82 and tu93, from 35 recordings | tiers.py's 15, but its author had run it on 5 of them (ar25, bp35, cn04, ka59, lf52) | All 8 of its levels were on cd82 and tu93. Held-out levels 14 against 17 and 15, all of them Goose's (chance): on the 11 held-out games with keys, where E21 plays, every one is a level 1, and r11l's level 2 came once in each arm. In the final ladder it played ar25's level 2 at both seeds and cleared it at neither |

**The 10 games never in a Goose dev sweep or screen** (cd82, ka59, lf52, m0r0, r11l, s5i5,
sb26, sc25, sk48, tn36) are the nearest thing to held-out games for Goose's
upgrades (they were in every confirm, which ran all 25). They are not "held
out", because their recordings
were read while the upgrades were designed. The novelty label's diagnosis
read semester 1's sweeps of all 25 games
([`plan-B-goose-novelty.md`](../1-goose-upgrades/plan-B-goose-novelty.md)
section 1). `bars` was designed from the seed-0 novelty recordings of all 25
games (a bar was found on 12 of them), and its edge guard was set after false
bars on sk48, s5i5 and tr87. `deadclick`, screened but not adopted, was
designed from repeated dead clicks on su15, vc33, tn36, lf52, s5i5 and r11l
([`upgrade-screen.md`](../1-goose-upgrades/upgrade-screen.md)). Levels a seed
at 100,000 actions, these 10 games against the other 15: the baseline 5.0
against 13.0; the adopted Goose of 27 Sep 9.0 against 28.3 (+80% against
+118%); pooled with its 7-8 Nov run, 8.0 against 27.5 (+60% against +112%).
So the upgrades carried to the games they were not swept on, by less.

## 4. Every test in one table

### A. Registered online tests

| Test (date) | Runs | Result | Noise yardstick | Verdict | Page |
|---|---|---|---|---|---|
| Plan B dev sweep (15-17 Sep) | 6 games x 3 seeds x 100,000, 4 arms: 72 runs | the novelty label cleared a level on ls20, tu93 and g50t, which the baseline never had; the tried-action mask added nothing | none: a bar written before the run (a level a dev game never reached) | the label goes to the confirm; the mask is dropped | [`plan-B-dev-sweep-results.md`](../1-goose-upgrades/plan-B-dev-sweep-results.md) |
| Plan B confirm (17-19 Sep) | 25 x 3 x 100,000, 2 arms: 150 runs | the novelty label 79, the baseline 54; 23 / 51 / 1; games with a level 18 and 11 | bootstrap over games, computed 3 Dec: +25 [+12, +39] | ADOPT (22 Sep), by the plan's rule | [`plan-B-confirm-sweep-results.md`](../1-goose-upgrades/plan-B-confirm-sweep-results.md) |
| The return map, dev test (23-24 Sep) | 8 games x 3 seeds x 100,000, 2 arms: 48 runs | 45 against 32 as recorded (47 counting two lp85 wins the old scoring drops; section 7); 6 / 16 / 2; without tu93, 30 against 28 | bootstrap, computed 3 Dec: +13 [-1, +36] | PASS: to the confirm | [`option-1-dev-results.md`](../1-goose-upgrades/option-1-dev-results.md) |
| The return map, confirm (24-25 Sep; stopped by choice after 2 of 3 seeds) | 25 x 2 x 100,000: 50 runs, against the novelty label's | 58 against 50; 11 / 30 / 9; ar25 and tr87 worse on both seeds | bootstrap, computed 3 Dec: +8 [-7, +25] | rule NOT MET: not adopted alone | [`option-1-confirm-results.md`](../1-goose-upgrades/option-1-confirm-results.md) |
| Upgrade confirm (27-28 Sep) | 25 x 3 x 100,000: 75 new runs, against the novelty label's 75 of 17-19 Sep | `mb_gated_att` 112 against 79; 31 / 36 / 8; no game worse on every seed. The same code on 7-8 Nov: 101 | bootstrap, computed 3 Dec: +33 [+8, +60] (101: +22 [+1, +46]). Two sweeps of one agent: SD about 8 levels | ADOPT (28 Sep); 101 passes the same rule | [`upgrade-confirm-results.md`](../1-goose-upgrades/upgrade-confirm-results.md) |
| G2 (18-19 Oct; prereg 5b) | 8 dev games x 2 seeds x 100,000, GB and GB-free: 32 runs, against A0's 27 Sep runs | GB 34 against 37 (1 / 12 / 3); GB-free 35 | the dev rule only. Measured after: SD about 2.6 levels per 16 runs ([`a0-fresh.md`](../3-glassbox/a0-fresh.md)) | FAIL | [`g2-online.md`](../3-glassbox/g2-online.md) |
| Dev sweep 2 (4-5 Nov; prereg 7a) | 8 dev games x seeds 3-6 x 100,000, against a same-day A0: 64 runs | GB 72 against 67 (6 / 24 / 2) | SD about 3.2 levels, so +5 is about 1.6 SD; bootstrap [+1, +10] | PASS (dev rule) | [`dev-sweep-2.md`](../3-glassbox/dev-sweep-2.md) |
| G4 (7-8 Nov; prereg 7) | 25 x 3 x 100,000, against a same-day A0: 150 runs | GB 110 against 101 (12 / 57 / 6); no game worse on all 3 seeds | SD about 8 levels, so +9 is about 1.1 SD; the rule passes 36% of the time with no effect; bootstrap [-1, +19] | ADOPT (confirm rule), inside the noise | [`g4-confirm.md`](../3-glassbox/g4-confirm.md) |
| The carry test (12-13 Nov) | 7 games x seeds 7-10 x 100,000, A6 against A5: 56 runs | level races on levels 2 and up of six click games: 23 against 22 (+1). Levels 87 against 81 (8 / 15 / 5) | the races' 95% interval, [-15, +18], had to be above 0. Level 1, where the arms are the same agent, split 13 against 7 | FAIL (safety met) | [`carry-results.md`](../1-goose-upgrades/carry-results.md) |
| The planner's test (19 Nov) | 25 x seeds 11, 12 x 5,000; `SOT-KP`, `SOT`, `SOT2`: 150 runs | 62 against 44 and 47: ft09 +9, lp85 +10, the other 23 games -1 | chance bar 10 (the 97.5th percentile of the gap between the two control runs); bootstrap [-4, +48] | clears the noise | [`kp-results.md`](../4-knowledge-planner/kp-results.md) |
| The explorer's test (20 Nov) | 25 x seeds 16, 17 x 5,000; `SOT-KP21`, `SOT-KP`, `SOT-KP2`: 150 runs | 59 against 58 and 57; level races +3 | chance bars: 9 for levels, 4 for races | inside the noise on both rules | [`kp-explorer-results.md`](../4-knowledge-planner/kp-explorer-results.md) |
| The repairs' test (21 Nov) | 25 x seeds 18, 19 x 5,000; `SOT-KP21F`, `SOT-KP21`, `SOT-KP21B`: 150 runs | 67 against 59 and 60: lp85 +6, Goose's level 1 +2 | chance bar 6; bootstrap [-3, +23] | clears the noise: a narrow pass on one tuned-tier game | [`kp-fixes-results.md`](../4-knowledge-planner/kp-fixes-results.md) |
| The final ladder (4-5 Dec) | 25 x seeds 21, 22 x 5,000; `goose`, `adopted`, `SOT`, `SOT-KP`, `SOT-KP21F`: 250 runs | `SOT` 40 against the adopted Goose's 31 (12 / 35 / 3; no game worse at both seeds). All five arms: 16, 31, 40, 63 and 66 levels (only `SOT` against `adopted` has a rule) | none: the confirm rule alone (no arm was run twice); bootstrap [+2, +17] | PASS (confirm rule): `SOT` beats the adopted Goose; nothing adopted | [`kp-final-results.md`](../4-knowledge-planner/kp-final-results.md) |
| The SOT confirm (5 Dec) | 25 x seeds 23 to 25 x 5,000; `adopted`, `SO`, `SOT`: 225 runs | `SOT` 62 against the adopted Goose's 46 (19 / 52 / 4; no game worse on all three seeds). `SO`, with no rule: 65 | none: the confirm rule alone; bootstrap [+3, +29] | PASS (confirm rule): `SOT` confirmed; nothing adopted | [`sot-confirm-results.md`](../1-goose-upgrades/sot-confirm-results.md) |

The bootstrap intervals resample games and are descriptive in every row: no
rule uses them. A chance bar is built from the test's own two control runs.

### B. Offline gates: a threshold, not a noise bar

| Gate (date) | What was tested | Threshold | Result | Verdict | Page |
|---|---|---|---|---|---|
| The judge, Probe A (semester 1) | an LLM (Qwen3.5, 2B to 9B) picks the more promising of two screens | criteria written before any model ran: above chance on 596 anchor pairs | at chance: text 0.497 and 0.502 (4B, 9B), pictures 0.508 and 0.515 (2B, 4B) | NO-GO | [`legacy/llm_track/README.md`](../../legacy/llm_track/README.md) |
| The Coach probe (3 Oct) | shown a summary of a stuck or about-to-win screen, the LLM picks the next experiment (100 points) | beat random, one-sided p < 0.05 | 21 hits against 21.24 expected (p = 0.56) | NO-GO | [`coach-probe-results.md`](../2-llm-history/coach-probe-results.md) |
| Rulebook v1: Stage A (4 Oct) and Tier 0a (5-6 Oct) | the LLM writes a game's rules as code, replayed on recorded moves | Stage A: beat both baselines on 2 of 3 games. Tier 0a: 80% coverage on 3 of 8 dev games | 1 of 3; then 2 of 8 (vc33, ft09). v1's ft09 rules were wrong on 58.8% of the next level's changing cases (measured at CP0, the way CP1 measures) | FAIL | [`rulebook-stageA.md`](../2-llm-history/rulebook-stageA.md), [`rulebook-tier0a.md`](../2-llm-history/rulebook-tier0a.md) |
| Rulebook v2, CP1 (14-15 Oct) | rules that take level facts as parameters, re-fitted to the next level without the LLM | beat both baselines on 3 of 8; wrong on at most 5% on every game | 2 of 8 (dc22, ft09); 0.0% wrong on all 8 | FAIL (safety met) | [`rulebook-v2-cp1-results.md`](../2-llm-history/rulebook-v2-cp1-results.md) |
| G1 (17 Oct; prereg 4) | Glassbox's staged rule writing, against G0b | above G0b on 5 of 8 dev games | 3 of 8 (tu93 0% → 59.0%, tr87 0% → 35.5%, dc22 11.8% → 29.3%); safety met | FAIL | [`g1-offline-rules.md`](../3-glassbox/g1-offline-rules.md) |
| G3 (2-3 Nov; prereg 6) | rule templates from the dev games, on 8 held-out games | more trusted rules and more coverage than without templates on 5 of 8 | 0 of 8: none of 792 tries adopted | FAIL, as expected | [`g3-templates.md`](../3-glassbox/g3-templates.md) |

Registered, but not gates: G0 and G0b (16 Oct, diagnostics: m0r0's near-miss
rules came from a gap in the mask, and with bars masked to the screen's edge
its book went from 0% to 53.5% of changed cells), and the offline
counterfactual (18 Oct, prereg 5a: carried no-ops would have covered 60.1% of
vc33's moves and 22.9% of ft09's in each new level's first 2,000 actions, with
at most 0.05% masked).

### C. Exploratory: no adoption rule

| Run (date) | Runs | Result | Page |
|---|---|---|---|
| Upgrade screen, round 1 (25-26 Sep) | 12 arms x 8 games x 2 seeds x 50,000: 192 runs | `map_bars` and `map_gated` 30 levels, the novelty label 14. A ranking written before the runs: a shortlist, not a verdict | [`upgrade-screen-results.md`](../1-goose-upgrades/upgrade-screen-results.md) |
| Upgrade screen, round 2 (26 Sep) | 8 arms x 11 games x 2 seeds x 50,000: 176 runs | `mb_gated_att` 41, `map_bars` 38, the novelty label 23 | [`upgrade-screen2-results.md`](../1-goose-upgrades/upgrade-screen2-results.md) |
| A0 run again (19 Oct) | 8 dev games x 2 seeds x 100,000: 16 runs | the adopted Goose 33 against its own 37 of 27 Sep (1 / 12 / 3): SD about 2.6 levels per 16 runs | [`a0-fresh.md`](../3-glassbox/a0-fresh.md) |
| Time to level (10 Nov; finished runs re-scored) | G4's and dev sweep 2's runs | levels 2 and up finished sooner by the guided arm: 36 against 17 (G4), 23 against 16 (dev sweep 2); two unguided arms 24 against 27. It did not repeat in the registered carry test (23 against 22) | [`time-to-level.md`](../3-glassbox/time-to-level.md) |
| The funnel (12 Nov; finished runs) | the offline runs `g1`, `pool_g0b_g1`, `g3_gb` | 83% / 57% / 28% on the dev games, 78% / 40% / 5% on 8 held-out games; online rule survival 92% | [`funnel.md`](../3-glassbox/funnel.md) |
| Upgrade screen 3 (16-17 Nov) | 9 arms x 25 games x seed 0 x 5,000: 225 runs | `SOT` 22 against 15 and 15, +7 [+1, +13], the best of seven arms. A noise rule written before the runs; one seed | [`upgrade-screen3-results.md`](../1-goose-upgrades/upgrade-screen3-results.md) |
| The planner's dev sweep (19 Nov) | 7 dev and seen games (lp85 the seen one) x seeds 14, 15 x 5,000: 28 runs | 36 against 20: +13 the planner's (ft09, lp85), +3 chance | [`kp-dev-sweep.md`](../4-knowledge-planner/kp-dev-sweep.md) |
| The ladder (20 Nov) | 25 x seeds 11, 12 x 5,000: 100 new runs, beside the planner's test's `SOT` and `SOT-KP` | 8.5, 16.0, 22.0 and 31.0 levels a seed (the baseline, the adopted Goose, `SOT`, `SOT-KP`) | [`kp-ladder.md`](../4-knowledge-planner/kp-ladder.md) |
| The explorer's dev sweep (20 Nov) | 10 dev and seen games x seeds 11, 12 x 5,000: 40 runs | 48 against 46, +2 [+0, +6] | [`kp-explorer.md`](../4-knowledge-planner/kp-explorer.md) |
| The repairs' dev sweep (20-21 Nov) | the same 10 games and seeds: 40 runs | 51 against 48, +3 [-3, +12]; with the explorer on level 1 too, 50 | [`kp-fixes.md`](../4-knowledge-planner/kp-fixes.md) |
| `SOT` paired at new seeds (3 Dec; post hoc) | `SOT` from the planner's test, the adopted Goose from the ladder | seeds 11, 12: 44 against 32, +12 [+3, +22], 15 / 31 / 4 (with `SOT2`: 47, +15 [+6, +24]). Seeds 0, 11, 12 pooled: 66 against 47, +19 [+5, +34]. The same agent twice, `SOT2` against `SOT`: +3 [-5, +13]. The tool prints "ADOPT"; no rule was registered | [`kp-ladder.md`](../4-knowledge-planner/kp-ladder.md) |
| The benchmark's own scale (3 Dec) | the planner's ft09 runs, the repairs' lp85 runs | ft09 77.01%, lp85 46.95%, at both seeds; 0 under the 5x cut-off (section 9) | [`kp-results.md`](../4-knowledge-planner/kp-results.md) |

## 5. By tier

Levels a seed: the mean over the runs read, with each run's own total in
brackets. The lower block is the final ladder (seeds 21 and 22, all five
agents in one sweep). From [`impact_seed_totals.csv`](impact_seed_totals.csv)
and `make_impact_charts.py`'s printout (5 Dec); the figure is
[`impact_tiers.png`](impact_tiers.png) ([PDF](impact_tiers.pdf)), a dot per
run.

| Step | Runs read (one of each game) | 10 dev and seen games | 15 held-out games | All 25 |
|---|---|---|---|---|
| **By 100,000 actions** | | | | |
| Baseline Goose | 3 (17-19 Sep) | 12.0 [14, 11, 11] | 6.0 [6, 6, 6] | 18.0 |
| + novelty label | 3 (17-19 Sep) | 17.0 [15, 17, 19] | 9.3 [9, 9, 10] | 26.3 |
| Adopted Goose | 6 (27 Sep; 7-8 Nov) | 23.7 [26, 27, 20; 22, 25, 22] | 11.8 [14, 12, 13; 13, 10, 9] | 35.5 |
| + Glassbox guide | 3 (7-8 Nov) | 24.7 [25, 26, 23] | 12.0 [11, 10, 15] | 36.7 |
| **By 5,000 actions** (the final ladder) | | | | |
| Baseline Goose | 2 (seeds 21, 22) | 4.5 [4, 5] | 3.5 [5, 2] | 8.0 |
| Adopted Goose | 2 | 9.5 [9, 10] | 6.0 [7, 5] | 15.5 |
| + `SOT` | 2 | 11.0 [11, 11] | 9.0 [8, 10] | 20.0 |
| + planner | 2 | 22.5 [24, 21] | 9.0 [10, 8] | 31.5 |
| + explorer and repairs | 2 | 25.5 [25, 26] | 7.5 [7, 8] | 33.0 |

Paired by tier, levels summed over the test's seeds. The intervals resample
games (`tools/levels_by_budget.py --games ...`, computed 3 Dec; the final
ladder's and the SOT confirm's rows on 5 Dec, in their `verdict.md`;
descriptive).

| Comparison | 15 held-out games | 10 dev and seen games | Page |
|---|---|---|---|
| Plan B: baseline → novelty label (100,000; 3 seeds) | 18 → 28, +10 [+3, +19] | 36 → 51, +15 [+6, +25] | `plan-B-confirm-sweep-results.md` |
| Upgrade confirm: novelty label → adopted Goose of 27 Sep | 28 → 39, +11 [+0, +22] | 51 → 73, +22 [+0, +45] | `upgrade-confirm-results.md` |
| G4: same-day Goose → guided | 32 → 36 (A/B-offline 19 → 22, untouched 13 → 14) | 69 → 74 | `g4-confirm.md` |
| The same unguided code twice: 27 Sep → 7-8 Nov | 39 → 32 | 73 → 69 | `g4-confirm.md` |
| `SOT` (5,000; seeds 11, 12, which did not choose it): the ladder's adopted Goose → the planner's test's `SOT` (`SOT2`) | 11 → 17, +6 [+0, +12], 7 / 22 / 1 (18, +7 [+1, +13]) | 21 → 27, +6 [-1, +14] (29, +8 [+2, +14]) | `kp-ladder.md`; `levels_by_budget.py --budgets 5000` |
| `SOT` (5,000; seeds 0, 11, 12 pooled, seed 0 being where it was chosen): adopted → `SOT` | 16 → 25, +9 [+1, +18] | 31 → 41, +10 [-1, +22] | `kp-ladder.md`, `upgrade-screen3-results.md` |
| The planner's test (seeds 11, 12): `SOT`, `SOT2` → `SOT-KP` | 17, 18 → 18 | 27, 29 → 44 | `kp-results.md` |
| The explorer's test (seeds 16, 17): `SOT-KP`, `SOT-KP2` → `SOT-KP21` | 17, 15 → 14 | 41, 42 → 45 | `kp-explorer-results.md` |
| The repairs' test (seeds 18, 19): `SOT-KP21`, `SOT-KP21B` → `SOT-KP21F` | 16, 16 → 17 | 43, 44 → 50 | `kp-fixes-results.md` |
| The final ladder (seeds 21, 22): baseline → adopted → `SOT` | 7 → 12, +5 [+1, +10]; → 18, +6 [+0, +12] | 9 → 19, +10 [-1, +24]; → 22, +3 [-2, +8] | `kp-final-results.md` |
| The final ladder: `SOT` → `SOT-KP` → `SOT-KP21F` | 18 → 18, +0 [-6, +6]; → 15, -3 [-8, +0] | 22 → 45, +23 [+4, +49]; → 51, +6 [-1, +15] | `kp-final-results.md` |
| The SOT confirm (seeds 23 to 25): adopted → `SO`; adopted → `SOT` | 17 → 29, +12 [+5, +20]; 17 → 23, +6 [-2, +15] | 29 → 36, +7 [+2, +13]; 29 → 39, +10 [+1, +20] | `sot-confirm-results.md` |

**What it shows.** At 5,000 actions the held-out games gain nothing after
`SOT`: in the final ladder 9.0, 9.0 and then 7.5 levels a seed (the explorer
and the repairs -3 [-8, +0]: ar25 -2, sk48 -1), while the dev and seen games
climb from 11.0 to 25.5. `SOT` is the only step after September that raises
them (6.0 → 9.0), and `SOT` was chosen on all 25 games at seed 0. In the SOT
confirm they went from 5.7 levels a seed to 7.7 with `SOT` and 9.7 with `SO`
(17, 23 and 29 over three seeds; `SO` with no rule). At 100,000 actions
Glassbox's guide was +4 on them against its same-day control (36 against 32
over 3 seeds). That is inside the noise: the same unguided code made 39 and
32 there on two dates.

## 6. What each test cost

All on one machine with one RTX 5090 GPU
([`llm-rulebook.md`](../2-llm-history/llm-rulebook.md) section 8).

| Test (date) | Runs x actions | Runs at once | Time | LLM | Page |
|---|---|---|---|---|---|
| Plan B confirm (17-19 Sep) | 150 x 100,000 | 1 | about 29.5 h of running (the runs' file times; 17 Sep 22:44 to 19 Sep 15:11 on the clock, with two breaks) | none | no page states it |
| Upgrade screen, round 1 (25-26 Sep) | 192 x 50,000 | 4 | about 18.5 h (12:13 to about 06:40) | none | `upgrade-screen-results.md` |
| Upgrade screen, round 2 (26 Sep) | 176 x 50,000 | 4 | about 17 h (06:49 to about 23:40) | none | `upgrade-screen2-results.md` |
| Upgrade confirm (27-28 Sep) | 75 x 100,000 | 4 | about 15 h of running (27 Sep 22:19 to about 13:45 on 28 Sep, less a 31-minute pause) | none | `upgrade-confirm-results.md` |
| G2 (18-19 Oct) | 32 x 100,000 | 4 | 6 h 0 min | none online | `g2-online.md` |
| A0 run again (19 Oct) | 16 x 100,000 | 4 | 3 h 1 min | none | `a0-fresh.md` |
| Dev sweep 2 (4-5 Nov) | 64 x 100,000 | 4 | 11 h 29 min of running | none online | `dev-sweep-2.md` |
| G4 (7-8 Nov) | 150 x 100,000 | 4 | 26 h 44 min of running (29 h 40 min on the clock) | none online | `g4-confirm.md` |
| The carry test (12-13 Nov) | 56 x 100,000 | 1 | about 10.5 h of running | none | `carry-results.md` |
| Upgrade screen 3 (16-17 Nov) | 225 x 5,000 | 4 | 4 h 55 min | none | `upgrade-screen3-results.md` |
| The planner's test (19 Nov) | 150 x 5,000 | 4 | 5 h 42 min | none | `kp-results.md` |
| The ladder (20 Nov) | 100 x 5,000 | 4 | 54 min | none | `kp-ladder.md` |
| The explorer's test (20 Nov) | 150 x 5,000 | 4 | 5 h 33 min | none | `kp-explorer-results.md` |
| The repairs' test (21 Nov) | 150 x 5,000 | 4 | 5 h 30 min | none | `kp-fixes-results.md` |
| The final ladder (4-5 Dec) | 250 x 5,000 | 4 | 6 h 25 min | none | `kp-final-results.md` |
| The SOT confirm (5 Dec) | 225 x 5,000 | 4 | 4 h 10 min | none | `sot-confirm-results.md` |

The LLM stages, offline, all with Qwen3.8-27B at 4 bits on the same GPU:

| Stage (date) | Work | Time | Tokens | Page |
|---|---|---|---|---|
| The Coach probe (3 Oct) | 100 answers, 4 at once | 5.0 s an answer | a median of 149 tokens out an answer | `coach-probe-results.md` |
| Rulebook v1, Stage A (4 Oct) | 1,093 candidate rules | 6 h 38 min | not stated | `rulebook-stageA.md` |
| Rulebook v1, Tier 0a (5-6 Oct) | 200 requests, 449 answers | 5 h | 4.66 million | `rulebook-tier0a.md` |
| Rulebook v2, CP0 (7 Oct) | 73 calls | about 2 h | 1.24 million generated | `rulebook-v2-cp0-results.md` |
| Rulebook v2, CP1 (14-15 Oct) | 551 requests, 662 answers | 9 h 4 min | 7.66 million generated | `rulebook-v2-cp1-results.md` |
| G1 (17 Oct) | 245 calls after the first round, 385 candidates | 7 h 42 min | 6.27 million | `g1-offline-rules.md` |
| G3 (2-3 Nov) | 324 requests, 442 candidates | 12 h 28 min (the LLM stage 9 h 37 min) | 7.74 million | `g3-templates.md` |

CP1's 7.66 million is the CP1 page's count; `g1-offline-rules.md` gave 9.66
million until it was corrected on 3 Dec.

**Hours are not one unit.** The budget differs (5,000 or 100,000 actions a
run), so do the runs at once (1 or 4: four at once total about 162 actions a
second against 140 for one), and so does the agent's speed (`SOT`
takes 2.6 to 2.7 times the adopted Goose's time per action; `SO` about the
same as the adopted Goose). The LLM server takes about 90% of the
GPU while it runs.

## 7. Limits

Only the 25 public games were played, and "held out" is the project's own
split (`tiers.py`, 7 Oct), not ARC-AGI-3's semi-private or private sets. The
score is levels completed within a fixed budget on the local engine, not
ARC-AGI-3's action-efficiency score (RHAE), which is about 0 for every arm at
100,000 actions. Everything since 16 Nov (`SOT`, the planner, the explorer,
the repairs) ran at 5,000 actions, 5% of the earlier budget, with two seeds an
arm (screen 3: one; the SOT confirm: three). The adopted Goose alone reaches the repaired agent's
33.0 levels a seed at about 72,000 actions (`make_impact_charts.py` prints
72,444). A GPU seed is not a replay: screen 3's 25 pairs of same-seed runs
first differed at a median of action 482, 7 of the 25 before action 300
(counted 3 Dec from the recordings of `base` and `base2`). The same code on
the same seeds made 112 and then 101 levels (-11), more than G4's +9. The
planner's gains are all on ft09 and lp85, and six of the repairs' eight
levels are on lp85 (the other two are Goose's level 1, chance); both games
were built on with their source code read. `SOT`, the base of every planner
test, passed two registered tests but is not adopted, and it was chosen on
all 25 games at one seed. Six games (ar25, bp35,
lf52, sb26, sk48, su15) are played without ACTION7, which neither the harness
nor Goose can send (`run_local.py` says to disclose this). The scorer's
decoration mask is empty on six games (ft09, ls20, ar25, lp85, dc22, g50t).
That inflates unique-state counts (1.4 times, measured on ft09 only), not
levels: levels come from the game's own level count (`compute_metrics.py`).
Recordings changed on 6 Oct: since then the move that ends an attempt is
recorded, so per-action rates are not comparable across that date. A run's
final move is never recorded, and runs before 3 Oct lack the engine's own
level count that `compute_metrics.py` adds since then, so a September run
that won its game is one level short. Eleven September runs won lp85 and
count 7 of its 8 levels: one in each of 54, 79 and 112 (the run logs say WIN
at actions 90,306, 79,196 and 66,132), six in Plan B's dev sweep and two in
the return map's dev test (its 45 is 47). No verdict and no better / same /
worse count changes, but the 27 Sep total's gaps to the 7-8 Nov runs grow by
one (113 against 101 and 110), and 79 → 101 shrinks by one (80 against 101:
+21). Every LLM result of this semester used one local model
(Qwen3.8-27B, 4-bit); the semester-1 judge used smaller Qwen3.5 models; no
frontier model was used.

## 8. Outside numbers

*Read on 3 Dec 2026 on arcprize.org and arXiv; check them again before
quoting.* The official ARC-AGI-3 leaderboard
([arcprize.org/leaderboard](https://arcprize.org/leaderboard)) scores
frontier models by RHAE ([methodology](https://docs.arcprize.org/methodology))
on the semi-private set, 55 games
([technical report](https://arxiv.org/html/2603.24621v2), Table 1). The
technical report says public-set scores are never reported on the official
leaderboard.

| Board or event | How it is scored | The numbers |
|---|---|---|
| Leaderboard, Standard harness (the model keeps its own notes) | RHAE, semi-private set | Best of each leading provider: Claude Fable 5.2 81.2% (listed 9 Nov), GPT-6.2 Astra 70.3% (17 Nov), Gemini 4 Carbon 65.1% (10 Nov). The two the 10 Nov review read are still listed: GPT-6 Astra 62.7% (2 Sep), Gemini 4 Argon 49.8% (13 Oct) |
| Leaderboard, Provider adapter harness (the provider's own context handling) | RHAE, semi-private set | Seven entries at 96.4% to 100.0%: GPT-6.2 Astra 100.0%, GPT-6 Astra 99.9%, Gemini 4 Carbon 99.1%, GPT-6.2 Sol 98.2%, Claude Fable 5.2 97.7%, Gemini 4 Argon 97.5%, GPT-6.1 Sol 96.4%. [arcprize.org/results](https://arcprize.org/results) shows them as six rows, one per release, at 96.37% to 100.00% |
| Qwen3.8-27B, the model behind every LLM result this semester | | no ARC-AGI-3 score on arcprize.org (a dash) |
| ARC Prize 2026 Kaggle competition ([arcprize.org/competitions/2026](https://arcprize.org/competitions/2026/)): no internet during evaluation, code open-sourced to be eligible | the private set | Opened 25 Mar, closed 2 Nov. Results published 4 Dec ([results and analysis](https://arcprize.org/blog/arc-prize-2026-results-analysis), read 4 Dec): 1st Tufa Labs 72.56%, 2nd Yi-Chia Chen @ Fields Model 71.16%, 3rd NVARC3 59.30%, 4th xz 56.68%, 5th Grigoriy Zatravkin & co 55.67% (private score); 4,923 teams; the $700k Grand Prize was not claimed. The 10 Nov review's 75.56 was a public-leaderboard number read through a search index: drop it |

**What this project measures.** Levels completed on the 25
public games within a fixed budget: 100,000 actions a game over 3 seeds for
Goose's upgrades and Glassbox, 5,000 actions over 2 seeds an arm for `SOT` and
the planner line (screen 3: 1 seed; the SOT confirm: 3 seeds). It uses no LLM (Goose, the planner) or
the local Qwen3.8-27B (Glassbox). At 100,000 actions RHAE is about 0 for every
arm run here, so the two kinds of number are not ranked against each other.

## 9. On the benchmark's own scale

Exploratory, 3 Dec; not part of any registered test. The benchmark's score
(docs.arcprize.org/methodology; `arc_agi/scorecard.py` in the installed
`arc_agi` 0.9.9; arXiv 2603.24621 section 4):

- **A completed level** scores min(115%, (h/a)²): h is the level's human
  baseline (`baseline_actions` in `environment_files/<game>/*/metadata.json`),
  a the agent's actions on that level alone, resets included. A level not
  completed scores 0.
- **A game** scores the mean of its level scores weighted by level number (1,
  2, ...), capped at the weighted share of levels completed. **The benchmark**
  is the mean over games.
- **The 5x cut-off.** The technical report's leaderboard protocol stops an
  agent after 5 times the human count on a level. We read that as: that level
  and every later one score 0 (the report does not say how a stopped run is
  scored). Version 1 of the report capped a level at 100%.

**ft09, the planner's test** (seeds 11 and 12; the same actions at both seeds
from level 2):

| Level | Cleared by | Human h | Actions a | Score |
|---:|---|---:|---:|---:|
| 1 | Goose | 43 | 615 and 585 | 0.49% and 0.54% |
| 2 | the planner | 12 | 23 | 27.22% |
| 3 | the planner | 23 | 37 | 38.64% |
| 4 | the planner | 28 | 34 | 67.82% |
| 5 | the planner | 65 | 47 | 115.00% (capped: (65/47)² is 191%) |
| 6 | the planner | 37 | 37 | 100.00% |
| **The game** | | | | **77.01% at both seeds** |

`SOT` on the same seeds scores 0.04% and 0.05%.

**lp85, the repairs' test** (`SOT-KP21F`, seeds 18 and 19; the same actions at
both seeds from level 2):

| Level | Cleared by | Human h | Actions a | Score |
|---:|---|---:|---:|---:|
| 1 | Goose | 17 | 331 and 262 | 0.26% and 0.42% |
| 2 | the planner | 38 | 104 | 13.35% |
| 3 | the planner | 31 | 45 | 47.46% |
| 4 | the planner | 16 | 227 | 0.50% |
| 5 | the planner | 41 | 73 | 31.54% |
| 6 | the planner | 60 | 56 | 114.80% |
| 7 | the planner | 26 | 71 | 13.41% |
| 8 | the planner | 159 | 187 | 72.30% |
| **The game** | | | | **46.95% at both seeds** |

Without the repairs (`SOT-KP21`, 5 levels of 8) lp85 scores 4.76% and 4.92%.

**Under the 5x cut-off every one of these runs scores 0.** Goose's level 1 is
over the limit in every run: 615 and 585 actions against 5 x 43 = 215 on
ft09, 331 and 262 against 5 x 17 = 85 on lp85. On lp85 the planner's level 4
is over it too (227 against 80). Each of ft09's planned levels is inside its
limit.

**Caveats.**

- ft09 and lp85 are tuned-tier games, built on with their source code read.
- Two games only. The other 23 were not scored this way; Goose's levels, at
  hundreds to thousands of actions against human counts of tens, score near
  0 (`SOT` on ft09: 0.04%).
- Public games on the local engine: the project's own diagnostics, not a
  benchmark result.
- `analyze_curves.py --human-baselines` is not this measure. It divides by
  the actions since the start of the run, with no cap, no weights and no game
  score: on ft09's levels 2 to 6 it prints 0.0004 to 0.008 where the scorer
  gives 0.27 to 1.15; on level 1 the two agree.
- Two counts on the older pages differ from these by one move. `kp-results.md`
  gives level 1 as 616 and 586: those are level-up times, which
  `compute_metrics.py` records one move after the completing move.
  `kp-fixes-results.md` gives lp85's level 8 as 186 actions; the scorer counts
  187, with the winning move.

The method and the ft09 table are in the dated subsection "On the benchmark's
own scale" of [`kp-results.md`](../4-knowledge-planner/kp-results.md), with a
dated bullet for lp85 in
[`kp-fixes-results.md`](../4-knowledge-planner/kp-fixes-results.md). Every
number above: `PYTHONHASHSEED=0 uv run python experiments/kp/rhae_table.py`
([`rhae_table.py`](../../experiments/kp/rhae_table.py); it reads `results/`
and writes nothing).

## 10. Credits

In the report's words:

- **Goose** is StochasticGoose, built for the ARC-AGI-3 Agent Preview
  Competition by Dries Smit (lead developer) at Tufa Labs, with Jack Cole as
  adviser and reviewer:
  [github.com/DriesSmit/ARC3-solution](https://github.com/DriesSmit/ARC3-solution).
  Our repository is a GitHub fork of it, and its first 12 commits (7 Aug 2025
  to 27 Jan 2026) are upstream's. At commit 4d39403, `custom_agents/action.py`
  keeps 377 of upstream's 489 lines, with 112 removed and 421 added
  (`git diff --numstat a6e77bb 4d39403`; a6e77bb is upstream's last commit).
  `custom_agent.py` and `custom_agents/view_utils.py` are unchanged.
- **The harness** in `ARC-AGI-3-Agents/` is ARC Prize's (a git submodule, MIT
  licence), with a two-file patch (`harness_patches.patch`).
- **The planner and the explorer.** `custom_agents/kp_ref/` holds a Team B
  groupmate's E18, E19, E20, E21 and knowledge bank, from their "Working
  Results" report (5 Nov 2026), byte for byte. They are credited as "a Team B
  groupmate" until they say how they want to be named.
- **This project's:** Goose's upgrades, Glassbox, the planner's bridge, the
  nine repairs, `SOT`, the tests and the runs.
- Neither this repository nor upstream has a licence file.

Two questions to the groupmate are still open: may their files stay public
in this repository, and how do they want to be named? The report's naming of the method and of the repaired agents
waits on the second (`kp-plan.md` section 2.3).

## 11. Citing the code

- **Cite a commit permalink**:
  `https://github.com/sauerpatchkid/ARC3-solution/tree/<full hash>`, with the
  full hash of the commit the report describes: the one tagged
  `report-2026-12-07` (below).
- **Each run set records the commit it ran on**, in a `git_info.txt` beside
  every run. The pages since October name it; the September pages do not.

| Run set | Commit its runs recorded |
|---|---|
| Plan B confirm (17-19 Sep) | `27ed884` |
| The return map's dev test (23-24 Sep) | `0438413` |
| The return map's confirm (24-25 Sep) | `cd5760c` |
| Upgrade confirm (27-28 Sep) | `92021fc` |
| G2 (18-19 Oct) | `4174874` (4 runs) and `a2cc3cf` (28 runs; a commit that changed only the working notes) |
| A0 run again (19 Oct) | `2eabedd` |
| Dev sweep 2 (4-5 Nov) | `3386f77` |
| G4 (7-8 Nov) | `11d76cb` |
| The carry test (12-13 Nov) | `57e178c` |
| Upgrade screen 3 (16-17 Nov) | `eefcde8` |
| The planner's test (19 Nov) | `f0a1d3a` |
| The ladder (20 Nov) | `16ce338` |
| The explorer's test (20 Nov) | `041e76f` |
| The repairs' test (21 Nov) | `7c46619` |
| The final ladder (4-5 Dec) and the SOT confirm (5 Dec) | `747fb79` |

- **The tag** `report-2026-12-07` marks the commit the report describes. The
  repo's earlier tags are `upgrade-screen-round1`, `pre-cleanup-2026-10-06`,
  `rulebook-v1` and `rulebook-v2`.
- **Not `main`.** It stopped in July and still holds the July README;
  `glassbox` is GitHub's default branch since 4 Dec.

## Appendix: the review of 3 Dec

An outside review proposed 16 changes before the report. Each was checked
against the repo by two separate passes (its facts recomputed from the runs,
its merit judged against the repo's rules). All 16 are worth doing; 9 needed
a change first (1, 2, 4, 5, 6, 7, 10, 13 and 16), and the others gained a
detail (3, 8, 9, 11, 12, 14, 15). The changes are folded into the sections above. "Done"
means done, committed and pushed on 3 Dec. Most of it was
text; 1, 6, 8, 9, 10, 13 and 15 (the docstrings' AST check) also needed a
short CPU run.

| # | The proposal | What the check changed | State on 3 Dec |
|---|---|---|---|
| 1 | Give the adopted Goose as 101 to 112 | 54 and 79 are one sweep, so only 79 → 112 lacked a same-day control; 101 still passes the same rule against 79 (+22 [+1, +46]); "checked move for move" means each code change, on the CPU | Done: the README, the docs map, custom_agents/README.md, the adoption page |
| 2 | Word Glassbox as a null result, with the funnel as diagnosis | Keep the registered verdict ("passed its rule"); say no effect of the *guide* was shown, with or without the LLM's rules | Done as a proposed sentence (section 2); the wording is still to be confirmed |
| 3 | The planner as a tuned-tier demonstration, and its credit | The repo already framed it so; credit splits three ways | Done (section 2, README); naming waits on the groupmate |
| 4 | Say what "held out" means for each result | The 10 games never in a Goose dev sweep or screen are not held out (their recordings shaped `bars` and the novelty label); "the explorer" means E21 here, so "Goose's upgrades" | Done (section 3, README, the tier figure) |
| 5 | An outline built on the results | Leave glassbox-plan.md section 11 as the 16 Oct record; the September baseline replaces "the level-2/3 ceiling" | Done (section 1; a dated pointer in the plan) |
| 6 | One limits paragraph | The 1.4x is measured on ft09 only; added: 112 then 101 on the same code, games without ACTION7, levels not RHAE, and September's won runs counted one level short (found while checking) | Done (section 7, README) |
| 7 | Refresh the outside numbers after 4 Dec | 4 Dec is the Kaggle competition only; the leaderboard can be dated now, and its 96-100% are the provider-adapter harness | Done (section 8): the leaderboard read on 3 Dec, the competition's results on 4 Dec |
| 8 | The held-out split as the lead figure, with intervals; September's intervals | A dot per seed, no per-column interval (the paired ones are in section 5); the bottom row is held out from Glassbox and the planner, not from Goose | Done: `impact_tiers.png` and a PDF of every figure; the intervals on the two adoption pages |
| 9 | Pool the `SOT` runs that exist | Lead with seeds 11 and 12, which did not choose `SOT`: +12 [+3, +22]; exploratory | Done (kp-ladder.md, section 2) |
| 10 | The planned levels as RHAE | `analyze_curves.py` divides by the actions since the run's start (150 to 740 times too small on ft09's planned levels); scored instead with the official scorer, and 0 under the 5x cut-off | Done: `experiments/kp/rhae_table.py`, section 9, kp-results.md |
| 11 | One evidence table, one cost table | Four README tables, not three; the noise yardstick named per row; `g1-offline-rules.md`'s "CP1: 9.66M" corrected to 7.66M | Done (sections 4 and 6) |
| 12 | Point the report's link at `glassbox`; tag the commit | A commit permalink needs no GitHub change | Section 11 says how; the commit is tagged and `glassbox` is GitHub's default branch (4 Dec) |
| 13 | Put the numbers in git; back up `results/` | The book needs 16 files (4.9 MB), not the whole folder (189 MB) | Done: `runs.csv` (1,488 runs: the 12 registered online tests, the 2 exploratory sets the figures read, and A0 run again), and the rule book in `artifacts/glassbox_book/`, registered 4 Dec. The backup of `results/` is still open |
| 14 | Credit the origin; check the groupmate's files | The files match the groupmate's hand-in byte for byte; no licence is added | Done: the README's Credits, section 10 here. Asking the groupmate is still open |
| 15 | Three places where text and code disagree | `action.py` had two more stale texts, and a test forbids the letters "kp" outside tagged lines; ls20's note lives in `benchmark.py`, which stays untouched | Done: the docstrings (no code token changed, checked by comparing the AST), a README note on the protocols, "current" dropped. The AST check was accepted in place of `cpu_check` (3 Dec) |
| 16 | Run the `SOT` confirm (one night of GPU) | Its gain already repeated at seeds 11-12 (exploratory); the confirm needs a launcher change, a registration and a commit first | Not run on 3 Dec; registered on 4 Dec and run on 5 Dec: `SOT` confirmed, 62 against 46 ([`sot-confirm-results.md`](../1-goose-upgrades/sot-confirm-results.md)). The 100,000-action cost is stated as a limit |

Checks run on 3 Dec after the edits: `pytest tests` 387 passed (and the one
known expected failure), `make check` passed, and the figures and tables
rebuild byte for byte (`impact_efficiency.png` and both CSVs unchanged).
