# Glassbox: pre-registration

*The plan is `docs/3-glassbox/glassbox-plan.md`; this file is the part of it
that results are judged against. The commit that marks a section **registered**
in the table below is its timestamp: a gate counts only if its section was
registered before the run it judges.*

**How to use this file.** A run is judged by the text here, not by the plan's
prose and not by what the numbers turn out to suggest. Nothing in a registered
section is edited after its run starts. Corrections go in section 11 with a date
and a reason. Items marked OPEN are not binding until settled, in this file,
before the run they affect.

| Section | Covers | Status |
|---|---|---|
| 1 | Rulebook v2 is closed | **REGISTERED 7 Nov 2026** (Matt, 7 Nov: "lets go with what you said ... you can push everything and start the run now"), with section 7; text unchanged since 16 Oct |
| 2 | Game tiers | **REGISTERED 7 Nov 2026**, with section 7; copied unchanged from v2 (the lists drawn 7 Oct, `tiers.py`) |
| 3 | G0: guard rescue (a diagnostic) | **REGISTERED 16 Oct 2026** (Matt), before any G0 run: the as-built procedure, config hash `44a9ce1b5ebe03ad`, code `c051e50`. **Run 16 Oct** (`341ebec`); result: `g0-guard-rescue.md` |
| 3b | G0b: the bar mask (a diagnostic) | **REGISTERED 16 Oct 2026** (Matt), before any G0b run: config hash `2f789d8dca149dfe`, code `78c461c`; its control equals CP1 on all 8 games. **Run 16 Oct** (`763d253`); result: `g0b-bar-mask.md` |
| 4 | G1: the offline rule test | **REGISTERED 17 Oct 2026** (Matt), before any G1 run: mask on, judged against G0b; config hash `5b7a7b2684e37ce5`, code `bd0552b`, vocabulary `glassbox_vocab_v1`. **Run 17 Oct** (`af208c7`): FAIL, 3 of 8, safety met; result: `g1-offline-rules.md` |
| 5 | The offline counterfactual and G2 | **5a REGISTERED 18 Oct 2026** (Matt: "go with your recommendations ... register 5a and run it"), before any replay of a dev game: book `pool_g0b_g1`, config hash `6c5d95983cf6fa97`, code `d111172`. **Run 18 Oct** (`d9a6c80`): waste met on ft09 (22.9%) and vc33 (60.1%), not on m0r0 (5.4%); masking <= 0.05%; result: `cf-counterfactual.md`. **5b REGISTERED 18 Oct 2026** (Matt: "register 5b and start G2"), before any G2 run: book `pool_g0b_g1`, config hash `6c5d95983cf6fa97`, code `d111172`. **Run 18-19 Oct** (`4174874`): **FAIL**, GB 34 levels vs A0 37 (1 / 12 / 3), no game worse on both seeds; GB-free 35; result: `g2-online.md` |
| 6 | G3: templates on held-out games | **REGISTERED 2 Nov 2026** (Matt: "Register now and push"), before any G3 run: code `734600b`, config hash `6c5d95983cf6fa97`, catalog `glassbox_templates_v1` (registry hash `0ba3d961eda68c23`; the file's sha256 `c263262ecffd8d75`), one answer cache (`G3_SHARE=1`, SETTLED (a)). **Run 2-3 Nov** (`ebba7e1`): **FAIL**, 0 of 8 (no template adopted: 0 of 792 tries); wrong and overrun equal; result: `g3-templates.md` |
| 7 | G4: the confirm | **REGISTERED 7 Nov 2026** (Matt, 7 Nov: "lets go with what you said ... you can push everything and start the run now"), before any G4 run: code `9b1ac79`, config hash `8c8e1cb023c827d2`, book `pool_g0b_g1`, S5 VERSION 2; GB vs a same-day A0 arm on all 25 games x seeds 0-2 x 100k, the confirm rule, held-out per-game rows sealed. **Run 7-8 Nov** (`11d76cb`; paused 08:29-11:25 on 8 Nov at Matt's request, section 11 entry 9): **ADOPT**, GB 110 levels vs A0-fresh 101 (12 / 57 / 6), no game worse on all 3 seeds; beside it, A0's 27 Sep runs 112 (GB 10 / 53 / 12); sealed rows opened after the verdict; result: `g4-confirm.md` |
| 7a | Dev sweep 2: GB vs the same-day A0 (G4's precondition) | **REGISTERED 4 Nov 2026** (Matt: "register 7a and start"), before any dev sweep 2 run: code `ecae24b`, config hash `8c8e1cb023c827d2`, book `pool_g0b_g1`, S5 VERSION 2, seeds 3-6. **Run 4-5 Nov** (`3386f77`; paused 08:03-12:41 at Matt's request, section 11 entry 8): **PASS**, GB 72 levels vs A0-fresh 67 (6 / 24 / 2), no game worse on all 4 seeds; result: `dev-sweep-2.md` |
| 8 | Honesty rules | **REGISTERED 7 Nov 2026**, with section 7; text unchanged since 16 Oct: v2's, plus one new rule |
| 9 | Failure taxonomy | **REGISTERED 7 Nov 2026**, with section 7; text unchanged since 16 Oct |
| 10 | Frontier showcase limits | **NOT USED**: the showcase was cut on 3 Nov (plan §7.4 item 16); the text stays as drafted on 16 Oct |
| 11 | Changes after registration | entries 1-9 |

---

## 1. Rulebook v2 is closed

Recorded in v2's pre-registration, section 10, on 16 Oct 2026
(`docs/2-llm-history/rulebook-v2-prereg.md`, commit `8c067fa`):

> CP0 (7 Oct) and CP1 (15 Oct; gate FAIL, primary 2 of 8, safety met on all 8)
> are final and will never be re-scored. CP2–CP5 were not run. Sections 5–7 of
> that file are withdrawn unrun: no result will be judged by them. The successor
> plan is Glassbox, motivated by CP1's diagnosis (rule-writing yield, not the
> form of the rules, now limits the result). Its gates are registered here before
> any Glassbox run. The tier lists and the honesty rules carry over unchanged.

v2's code as run is git tag `rulebook-v2`; it is frozen in `legacy/rulebook/`.
Its registered results (`rulebook_v1_results`, `rulebook_v2_cp0_nearmiss`,
`rulebook_v2_cp1_tier0a` in `artifacts/registry.json`) are never rewritten.

## 2. Game tiers

Copied unchanged from v2's section 2 (registered 7 Oct 2026). **The lists are
what counts.** They are in code as `tiers.py` (moved from
`custom_agents/wm/tiers.py` on 16 Oct, lists unchanged; `tests/test_tiers_registry.py`
pins them).

| Tier | Games | Use in Glassbox |
|---|---|---|
| Dev (8) | tu93, tr87, dc22, g50t, vc33, ft09, m0r0, cd82 | building, tuning, G0, G1, G2, dev sweep 2 |
| Seen (2) | ls20, lp85 | smoke tests (including H3's smoke test); reported separately |
| A/B-offline (8) | ar25, lf52, re86, s5i5, sc25, sp80, su15, tn36 | G3 (offline held-out A/B of the templates); otherwise only inside G4 |
| Untouched (7) | bp35, cn04, ka59, r11l, sb26, sk48, wa30 | only ever run inside G4 |

The two held-out tiers were drawn so that each gets 3 of the 6 games that play
without ACTION7: Python 3.12, `random.Random(2026)`, `sample` 3 of the sorted
six (ar25, bp35, lf52, sb26, sk48, su15), then 5 of the sorted other nine.
Cross-game artifacts (H1's vocabulary, H3's templates) may be built from dev and
seen games only (`tiers.BUILD_FROM`).

## 3. G0: guard rescue (a diagnostic, not a gate)

*REGISTERED 16 Oct 2026 (Matt), before any G0 run: the commit that marks this
section registered in the table above is its timestamp. The code it judges was
built and tested on synthetic games only; it has never run on CP1's candidates.*

**Question.** CP1 left rules that are right on almost every move but never
exact. Can S3's guard fitter, with S1's relation features and no LLM, learn the
condition under which such a rule fails, and so make it trusted?

**What runs.** No LLM, no GPU. `make gb-guards RUN=cp1_import G0=1`, once,
with a clean tree, on a commit where the code G0 runs is unchanged since commit
`c051e50` (`git diff c051e50 -- custom_agents/gb tools/gb_offline.py
experiments/glassbox` prints nothing): `custom_agents/gb/s3_guards.py` VERSION
1, `s1_see.py` VERSION 3, `h1_vocab.py`, `gb/core`. The run's manifest records
the commit. Its inputs are CP1's registered candidates and evidence splits
(`results/rulebook/v2/tier0a_v2/`, read only) as imported into
`results/glassbox/cp1_import/` by `make gb-import-cp1` (437 of 437 recomputed
numbers equal CP1's), for the 8 dev games:

1. **S1** (VERSION 3) on the training level's cases: its feature bits and the
   level's mover. (VERSION 3, 16 Oct: on a tie, an object sits on the
   background; before, a tie went to the lower colour number. On the 8 games
   this changed the feature bits of 398 of 109,402 cases: dc22 88 of 1,069
   training cases, vc33 4 of 2,890, ft09 2 of 581, and some of their transfer
   cases; m0r0's are unchanged. "Explained" is unchanged. See
   `tests/test_gb_vocab.py`.)
2. **Scope:** every **admitted-but-not-trusted** rule, as re-graded on the
   training level with CP1's binding (`s3_check/<game>/rules.jsonl`): v2's
   admission bar met (≥ 20 moves, ≥ 95% claimed-exact, gain > 0, ≥ 20 changed
   cells right, ≤ 5 ms per move) and not trusted.
3. **The guard.** R = the distinct applicable cases with every claimed cell
   right, W = the others; fewer than 3 W cases: no guard. W and R are each
   sorted by case number and shuffled by one `random.Random(0)`, W first; the
   first 30% of each (rounded half up) is held out. A literal is one of S1's
   facts or its negation; a guard is one literal or two joined by AND, and fits
   if it is true on every fit W case and false on every fit R case. The guards
   that fit are tried in order (fewer literals; geometry, then the subject and
   the action, then colour, by the worse literal and then the sum; then S1's
   order of the facts, a fact before its negation), and the first that also
   separates the held-out cases is the guard. Directions are the screen's. The
   mover and any colour in a guard are PARAMS slots: the rule's own `Colour()`
   slot when it is bound to that colour, else a new one.
4. **Two new rules** per guard, as source wrapping the original: the
   **narrowed** rule (base ∧ ¬guard) and the **exception** (base ∧ guard,
   predicting that the base's claimed cells stay as they are; `PRIORITY = 1`).
5. **Replay.** Each new rule is graded on every case of the training level with
   CP1's binding plus the new slots' values (`bind.run_rule`, `book.trust`). A
   rule **becomes trusted** when its narrowed rule is v2-trusted there. An
   exception claims no changed cell, so v2's bar (gain > 0) never admits it; it
   is reported as **exact** when it is exact on ≥ 20 moves with no conflicting
   case (v1's known-no-op bar).
6. **The book**, composed as CP1 composed it (`cp1_import.py`: group order,
   lint, gain, order; `book.compose` selecting): before, from the trusted rules;
   after, from those plus every narrowed rule that becomes trusted.
7. **T1.** The rules of CP1's book keep CP1's T1 bindings. A new rule in the
   book after is re-bound on the transfer level's fit split as CP1 re-bound its
   rules (`bind.search` preferring the training binding, `bind.choose`; in T1 if
   trusted on both levels and lint-clean). Both books are scored on the score
   split with the registered interval (2,000 resamples, seed 0).

**Settings.** `experiments/glassbox/glassbox.toml` config hash
`44a9ce1b5ebe03ad`; `[see]` `a31392fb68e47122`; `[check]` `635ce93f9ee63cd1`
(`guard_max_literals = 2`, `guard_holdout = 0.30`, `guard_min_wrong = 3`,
`guard_seed = 0`, `guard_colour_features = "params"`, `auto_exception = true`).

**Void.** A game's G0 numbers are void if its "before" (the book's numbers on
the training level, and T1) differs from what the import recorded (the run's
summary's `before_matches_import`: neither may be false; a game without a
transfer level has no T1 to compare), or if the run's code,
inputs or settings differ from the above. A void game is rerun after the cause
is found, and the rerun is entered in section 11.

**Reported per game** (from `s3_check/<game>_L<k>.guards.json` and its two
`.jsonl` files). The rules looked at; every guard found, in words, with its R
and W counts, and why none for the rest; the rules that become trusted, each
with its claimed exactness and moves before and after and whether it is in the
book and in T1; the exact exceptions; the composed book's cell coverage and
case coverage on the training level, before and after; T1 on the transfer level
(the per-move rate, the differences from "nothing" and "memory" with their
intervals, and the wrong share), before and after; each new rule's T1
re-binding and its outcome (a guard that fails on the next level is flagged
"guard overfit", section 9).

**Expectation, written before running.** m0r0 gains at least one trusted rule
(it has 11 admitted rules, the best at 99.8% claimed-exact). tu93 is not
expected to change: CP1 admitted no rule there (its best was 77%), so it is
outside G0's scope.

**What it decides.** Nothing is passed or failed. It steers week 1: no rescues
means the features are the problem (S1 gets the remaining time); many rescues
means guards are central (the exception prompts get it).

**Settled (Matt, 16 Oct, before any G0 code or run).** 3a: the scope stays
"admitted-but-not-trusted" and tu93 is dropped from the expectation (the plan's
draft named "tu93 or m0r0", but no tu93 rule meets the admission bar). 3b: the
hold-out seed is 0, as written in step 3. 3c (at registration): S1's tie rule
is fixed before G0 (step 1); the as-built details of the fitter (steps 3–7)
are registered as written here.

## 3b. G0b: the bar mask (a diagnostic, not a gate)

*REGISTERED 16 Oct 2026 (Matt: "follow your recommendation"), before any G0b
run: the commit that marks this section registered in the table above is its
timestamp. It follows from G0's result (section 3; `g0-guard-rescue.md`).*

**Question.** G0 found that m0r0's 11 near-miss rules are right on every case
they apply to and miss trust only because some cases were seen to end two ways,
and traced those to the decoration mask stopping 6 cells short of m0r0's
move-budget bar. If S0 runs each bar in the mask to the screen's edges, and
nothing else changes, do those rules become trusted, and what do the book and
T1 become?

**Known before registration** (evidence only: no rule has been run on S0's
evidence). With S0 on, per game (training / fit / score split): conflicting
cases m0r0 13 → 0 / 0 / 758 → 0; tu93 11 → 0 / 0 / 96 → 0; ft09 0 / 0 / 33 → 0;
g50t 93 / 10 / 1,826, unchanged; dc22, vc33, cd82, tr87 none either way. Mask
cells on the training level: m0r0 122 → 128, tu93 60 → 64, vc33, cd82, tr87
63 → 64; dc22, g50t 64 and ft09 0 unchanged. Cases on the training level:
m0r0 1,385 → 1,275, tu93 124 → 112, the others unchanged.

**The control, run before registration** (`make gb-g0b-control`, code
`78c461c`). With S0's bars off, S0 → S3 → S4 gives CP1's book members and
numbers, T0, T1 and every T1 re-binding (found again by S4's own search) on
all 8 dev games, and S0 rebuilds CP1's evidence array for array. So whatever
G0b changes, the mask changed.

**What runs.** No LLM, no GPU. `make gb-g0b`, once, on a commit where the code
it runs is unchanged since `78c461c` (`git diff 78c461c -- custom_agents/gb
tools/gb_offline.py experiments/glassbox` prints nothing), into
`results/glassbox/g0b_bars/`, for the 8 dev games:

1. **S0** (`s0_mask.py` VERSION 1): each game's evidence rebuilt from the
   recording CP1 used, at CP1's training and transfer levels and splits (the
   transfer level's first 300 moves are its fit split), with each bar in the
   decoration mask run to the screen's edges: a run of at least 8 masked cells
   along a row within 4 cells of the top or bottom edge (or a column within 4
   of the left or right) is masked in full. The candidates are CP1's, as
   imported (`cp1_import/s2_write/`), unchanged.
2. **S1** (VERSION 3) on every split.
3. **S3 grading** (`s3_check.py` VERSION 1): every candidate replayed on the
   training level with the binding CP1 gave it, graded by v2's trust; the book
   composed as CP1 composed it.
4. **S4** (`s4_carry.py` VERSION 1): each book rule re-bound on the fit split by
   CP1's procedure (`bind.search`, `bind.choose`; in T1 if trusted on both
   levels and lint-clean); T0 and T1 on the score split, per move, with the
   registered interval (2,000 resamples, seed 0).
5. **The guard fitter**, section 3's procedure unchanged, on the rules that are
   still admitted but not trusted.

**Settings.** `experiments/glassbox/glassbox.toml` config hash
`2f789d8dca149dfe`; `[mask]` `5561d138585be439` (`complete_bars = true`,
`bar_min_length = 8`, `band = 4`, `fit_moves = 300`); `[see]`
`a31392fb68e47122`; `[check]` `635ce93f9ee63cd1`.

**Reported per game, beside CP1's numbers** (section 3's "before"). S0's report
(mask cells, cases and conflicting cases per split); the admitted and trusted
rules, naming which of m0r0's 11 near-misses become trusted, with claimed
exactness and moves; the book's members, cell coverage and case coverage on
the training level; T0 and T1 (the per-move rate, the differences from
"nothing" and "memory" with their intervals, the wrong share); each book rule's
re-binding and flag; the guard fitter's result. S0 masks more cells for every
arm, so "nothing" and "memory" are scored on the same evidence: within G0b the
book is compared with them; CP1's T1 is shown beside, with its own baselines.

**Expectation, written before running.** m0r0: all 11 near-miss rules become
trusted, and its book's cell coverage on the training level rises above 0%
(it is 0% in CP1); its T1 is uncertain (the fit split is 300 moves). tu93: no
newly trusted rule (CP1 admitted none; its best was 77%, which conflicting
cases did not cause). The other six: the same books as CP1 and T1 within 1
percentage point. No game's T1 wrong share above 0%.

**Void.** The run is void if the control does not give CP1's results at the
run's commit (`make gb-g0b-control` prints "ALL EQUAL TO CP1"), or if the run's
code, inputs or settings differ from the above.

**What it decides.** Nothing passes or fails. It informs whether G1 runs with
S0 on, which section 4 decides before G1, naming the mask as a difference from
CP1 if it does.

## 4. G1: the offline rule test

*REGISTERED 17 Oct 2026 (Matt: "run G1 with the mask on and judge it against
G0b"), before any G1 run: the commit that marks this section registered in the
table above is its timestamp. S2 was built and tested with a mock LLM and on
one seen game (lp85, the smoke test below); it has not written a rule for a dev
game.*

**Question.** With S1's facts in the prompt, H1's vocabulary, one mechanism per
rule and the guard fitter, does the local LLM write rules that explain more of
each game's training level than CP1's rules did on the same evidence?

**The baseline is G0b, not CP1** (Matt, 17 Oct). G1 runs with S0 on. G0b
(section 3b) is CP1's candidates on that same evidence, so it already holds the
mask's effect (m0r0: 0% to 53.5% of changed cells). Judged against G0b, a gain
is the new rule writing's, not the mask's.

**Held equal to CP1** (and so to G0b): the 8 dev games; the seed-0 recordings
of A0's confirm (CP1's corpora); the same training level (the first with
>= 500 moves), transfer level (the next with >= 50 distinct cases) and fit split
(the transfer level's first 300 moves); the same model
(`cyankiwi/Qwen3.8-27B-AWQ-INT4`, served as `rulebook`) with thinking on,
20,480-token answers, one code-only retry and one repair, Qwen's sampling and
CP1's seeds (1 for the first round, 100 + step for later calls, + 50 for a
retry); 4 first-round candidates and up to 8 more calls per group, chosen by
CP0's bandit on claimed-cell exactness, residual prompts once a group has a
trusted lint-clean rule; at most 12 groups per game, those whose moves ever
change the board (under S0 m0r0's ACTION5 and orange-click groups change only
bar cells, so they get no calls); every candidate's PARAMS fitted by
`bind.search` and graded by v2's trust; the book composed as CP1 composed it;
T1 by CP1's re-binding (S4 v0, shown to reproduce CP1 exactly).

**What is new in G1** (what it tests): S2 v1 (`gb/s2_write.py`): S1's facts
under every move shown, H1's card in the instructions (`glassbox_vocab_v1`,
registered with this section), the one-mechanism instruction, and the guard
fitter tried once on a near-miss (>= 95% claimed-exact) before a call is spent
on it. After S2, the guard fitter (section 3's procedure) runs once more on the
rules still admitted but not trusted. **Not in G1** (the plan's cut lines):
exception prompts, two-level prompts and T2, priority composition, trust tiers.

**What runs.** `make gb-g1`, once, with the server up
(`experiments/llm/serve.sh`), on a commit where the code it runs is unchanged
since `bd0552b` (`git diff bd0552b -- custom_agents/gb tools/gb_offline.py
tools/gb_gate.py experiments/glassbox` prints nothing), into
`results/glassbox/g1/`: S0 (`--from cp1`) -> S1 -> S2 -> S3 grading -> S4 ->
the guard fitter -> `tools/gb_gate.py g1 --run g1 --base g0b_bars`. Answers are
cached (`s2_write/llm_cache.jsonl`); if the run stops (a power cut, a server
crash), it is restarted with the same command and the cached answers are
reused, so it continues where it stopped. A group that fails for a machine or
server reason is rerun the same way before the verdict; one that fails for its
rules' own reasons is a result.

**Settings.** `experiments/glassbox/glassbox.toml` config hash `5b7a7b2684e37ce5`;
`[write]` `75d996c8d133b7a9`; `[mask]` `5561d138585be439`; `[see]`
`a31392fb68e47122`; `[check]` `635ce93f9ee63cd1`; `[vocab]` `7ec1234e7b9c566b`.

**The smoke test, run before registration** (lp85, a seen game, 17 Oct; code
`bd0552b`; `results/glassbox/smoke_lp85/`). S0 -> S1 -> S2 -> S3 -> S4 -> the
guard fitter ran end to end on lp85's 2 groups with the server: 24 candidates,
2 trusted, a book of 1 rule explaining 45.9% of the training level's changed
cells, T1 34.0% per move (equal to "nothing"), 0% wrong; 391,501 tokens in about
45 minutes. 6 of the 8 first-round answers finished (the code-only retry wrote
the other 2), and every answer called an H1 primitive.

**Primary.** On at least 5 of the 8 dev games, the training level's composed
book (S3's book from S2's candidates plus every narrowed rule the guard fitter
rescues) has a **higher cell coverage than G0b's** (`g0b_bars`, its guard
fitter's "after" book; G0b's write-up, per game: tu93 0.0%, tr87 0.0%, dc22
11.8%, g50t 17.7%, vc33 10.6%, ft09 97.7%, m0r0 53.5%, cd82 5.2%). Higher means
strictly, at the 4 decimals stored.

**Safety.** On every one of the 8 games, T1 (the same book re-bound on the fit
split, scored on the score split) is wrong on at most 5% of the score split's
changing cases.

**Pass = primary and safety.** `tools/gb_gate.py` computes both and writes
`g1/g1_verdict.{json,md}`.

**Reported, not gating.** CP1's own criterion per game (T1 beats "nothing" and
"memory" with both 95% intervals above zero; G0b: dc22 and ft09); case
coverage; trusted rules per game; T1 per move beside G0b's; LLM calls, tokens,
answers that ran out of room; H1 use (the share of graded candidates that call a
primitive, and of trusted rules); guard rescues, in the loop and after.

**Ablations** (reported later, cannot change the verdict): GB−facts and
GB−vocab (first-round calls only), and GB−guards (re-scored from the cache),
run after G1 if GPU time allows.

**Expectation, written before running.** Per game, against G0b: tu93 gains a
trusted movement rule and coverage above 0% (likely); g50t and cd82 gain a
little (likely); dc22, ft09 and m0r0 stay about where they are (ft09 at 97.7%
and m0r0 at 53.5% leave little room; strictly higher is uncertain); tr87 may
stay at 0%; vc33 is uncertain. So the primary is uncertain: about 45% (the
plan's 55% was against CP1, before G0b gave m0r0 its 53.5%). Safety is expected
to hold, with m0r0 the risk (4.3% wrong in G0b).

**Void.** If the model, the code or the settings differ from the above, or if
the verdict is computed while a group's failure for a machine or server reason
has not been rerun.

**What it decides.** Pass: G1's book goes on to G2 (the online gate). Fail: as
the plan's §6.3 says, M2 still goes ahead with whatever trusted rules exist, and
G1 is reported as a diagnosis with its funnel.

## 5. The offline counterfactual and G2

*Written 18 Oct 2026 before either runs. **5a and 5b are REGISTERED** (18 Oct,
5a before the counterfactual, 5b before G2; the commit that marks each so in
the table above is its timestamp). 5b's OPEN items were settled by Matt on 18
Oct ("go with your recommendations"), recorded below as SETTLED.*

**What is built (18 Oct).** S5 ACT v1 (`custom_agents/gb/s5_act.py`): PRUNE
(carried colour no-ops, no LLM; the book's no-op rules, re-bound on every level
after S4's online wait), goal HINTS, and GbMap (buttons a re-bound no-op rule
covers count as tried). The hook is `EVAL_GB=1` in `custom_agents/action.py`
(16 lines tagged `# [gb]`; `sed -i '/\[gb\]/d'` restores the file byte for
byte), and `EVAL_GB_BOOK=<run>` names the book. With `EVAL_GB` unset the agent
is unchanged: `tools/cpu_check.py`, 2,000 CPU moves before and after, for
`goose` (ft09) and `mb_gated_att` (tu93): **identical on every move** (1,970
and 1,960 recorded moves; 18 Oct, `bde037e` against the hook as committed). **Not
built:** PROBE (matrix and disagreement probes), IMAGINE, contact goals, H2
(online LLM calls), H3. So in v1 the book steers Goose **only through its
no-op rules**; its changing rules (tu93's 59%, tr87's 35.5%) are not used
online until probes or IMAGINE exist. This is stated with every result.

### 5a. The offline counterfactual (no GPU, no LLM)

*REGISTERED 18 Oct 2026 (Matt), before any replay of a dev game. The replay was
built and tested on synthetic boards and on lp85 (a seen game) only.*

**Question.** On A0's own recordings, how many of the moves Goose made in the
first actions of each new level would S5's carried no-ops have covered, and how
many of those did nothing (avoidable waste) against something (masking risk)?

**What runs.** `make gb-cf BOOK=pool_g0b_g1 CF=1`, once, on a quiet machine
(the re-binding search works to a time budget), on a commit where the code it
runs is unchanged since `d111172` (`git diff d111172 -- custom_agents/gb
tools/gb_offline.py experiments/glassbox` prints nothing). That is
`tools/gb_offline.py --stage replay --run cf_gb --book pool_g0b_g1 --games <the
8 dev games> --seeds 0,1,2 --cf`, then the same with `--run cf_free` and no
`--book` (the GB-free arm), on the 24 recordings of A0's
confirm (`results/confirm_upgrade/20260927_221915/manifest.tsv`, arm
`mb_gated_att`; all 24 are logged). For each recording, level by level, the
guide sees every recorded move in order (`s5_act.replay`): colour no-ops carried
at each level-up (>= 20 clicks on the level, none changing anything), the
book's no-op rules re-bound on each level's own moves once S4's wait ends
(>= 10 distinct changing cases of the rule's family, or 1,000 moves), goal
hints. "Changed" is judged under the level's decoration mask as S0 builds it.

**Measured** (Rulebook v2's definitions, kept): in the first 2,000 actions of
each level from level 2 up (action numbers counted from the level's first
recorded move), AVOIDABLE WASTE = covered moves that changed nothing, MASKING
RISK = covered moves that changed something, each as a share of the window's
recorded moves, pooled over seeds and levels per game; also what covered them
(colour or rule) and the guide's events (carried, dropped, re-bound).

**Expectation, kept from v2 (plan §6.2), written before running.** Avoidable
waste >= 10% on the games with carried click no-ops (ft09, vc33, m0r0), and
masking risk <= 1% on every game, for the GB arm. Also expected: GB-free covers
most of what GB covers (the book's no-op rules are mostly "clicking colour X
does nothing", which the colour rule finds without the LLM).

**Known before registration.** The replay was smoke-tested on lp85 (a seen
game) with the lp85 smoke run's book, seed 0: levels 2-6, 9,902 moves in the
windows, 1,066 covered (10.8%), all avoidable waste, masking 0, all from colour
no-ops; its one no-op rule was re-bound on levels 1 and 3. No dev game has been
replayed; the tool refuses dev games without `--cf`. Also run before
registration, online and not a replay: two ft09 smoke runs (`EVAL_GB=1
EVAL_GB_BOOK=pool_g0b_g1 --agent mb_gated_att`, seed 0, 20,000 actions, GPU;
`results/runs/20261018_125714/` and `20261018_130128/`): no errors; the
guide changed 21.5% and 13.3% of Goose's moves (covered no-ops and goal
hints); no contradiction; the first run showed a re-binding refused for too few
cases and never retried, fixed before the second (retry at twice the moves, up
to 4,000). Then g50t and cd82 (same settings; `20261018_133244/`,
`20261018_133536/`): the button path works (g50t's ACTION4 no-op rule re-bound
on level 2; GbMap counted 802 no-op buttons; cd82's two rules re-bound after
928 and 1,056 moves). They showed two flaws in goal hints, fixed before
registration: a hint could be the background colour, which touches every
change and so is never dropped (cd82: a hint from a 9-move level 1 boosted
clicks all run, and the guide changed 37.7% of moves); and a boost was applied
on screens with no hint-coloured click to make (g50t), drawing again for
nothing. Now the first board's background is never a hint, and the boost
applies only where such a click is possible. Finally `tools/gb_sweep.py` was
smoke-tested on lp85 (2 arms x 2,000 actions; `results/glassbox/g2_smoke/`):
runs, scoring, manifests and the three verdicts work (the one against A0 is
BLOCKED there, as it should be: the action caps differ). Their levels are not
evidence of anything (one GPU run each).

**What it decides.** Nothing passes or fails. It is reported before G2, and
no S5 setting is changed after it (alpha, the 20-click rule, the wait and the
2,000-action window are fixed above).

**SETTLED (a): the book is `pool_g0b_g1`** (Matt, 18 Oct): G0b's (CP1's) and
G1's candidates pooled on their shared evidence, chosen and carried by CP1's
procedure (`docs/3-glassbox/pool-g0b-g1.md`; exploratory, not a gate). The plan's
text said "G1's books"; the pool holds every trusted rule G1 found and CP1's
too. Its no-op rules, per group the known no-op with the most moves on the
training level: dc22 #67 (red click) and #122 (blue click), ft09 #0 (blue) and
#5 (red), m0r0 #60 (orange), cd82 #30 (ACTION4) and #72 (orange), g50t #74
(ACTION4), vc33 #13 (blue); none on tu93 and tr87 (there, GB = GB-free).

**Settings.** `experiments/glassbox/glassbox.toml` config hash
`6c5d95983cf6fa97`; S5 reads from `[act]` (`f6ce02211dee2c82`) prune = on,
hints = on, alpha = 0.1, gamma = 1.0, hint_drop_moves = 2,000 (v1 does not read
its other keys), and from `[carry]` (`893dcab4f6e33df8`) noop_min_clicks = 20,
online_min_cases = 10, online_max_wait = 1,000; in the code (`s5_act.DEFAULTS`,
VERSION 1): noop_rule_min_cases = 10, waste window 2,000 actions, 2 hints, a
re-binding retried at twice the moves up to 4,000, the background never a hint.
The manifest is `[run]` (`203487a6ac045797`).

**Void.** If the code, the book or the settings differ from the above; if a
replay stops on an error (it is then rerun whole for that game, before the
summary is read).

### 5b. G2: the online dev gate

*REGISTERED 18 Oct 2026 (Matt), before any G2 run, after 5a's result
(`cf-counterfactual.md`). S5 was smoke-tested online on ft09 (twice), g50t,
cd82 and lp85 (20,000 or 2,000 actions each; listed under "Known before
registration" in 5a); no G2 run has started.*

**Question.** Does Goose guided by S5 complete at least as many levels as A0
on the dev games?

**Arms.** A0: `mb_gated_att`'s 16 confirm runs on the 8 dev games, seeds 0-1,
reused (manifest above; 37 levels in total: tu93 4+4, tr87 1+1, dc22 3+3, g50t
1+1, vc33 4+4, ft09 2+2, m0r0 2+2, cd82 2+1). GB: `EVAL_GB=1
EVAL_GB_BOOK=pool_g0b_g1 --agent mb_gated_att`, 8 dev games x seeds 0-1 x
100,000 actions. GB-free: the same with `EVAL_GB_BOOK` unset (no LLM anywhere:
colour no-ops, goal hints).

**What runs.** `make gb-g2 BOOK=pool_g0b_g1 G2=1` (`tools/gb_sweep.py --run g2
--games dev --seeds 0,1 --cap 100000 --book pool_g0b_g1 --g2`), once, on a
commit where the code it runs is unchanged since `d111172` (`git diff d111172 --
custom_agents tools experiments/glassbox run_local.py compute_metrics.py`
prints nothing), the PC on AC power: the 32 runs, 4 at a
time on the GPU, each scored by `compute_metrics.py` and added to
`results/glassbox/g2/online/manifest.tsv` as it finishes (pause and resume
keep finished runs). A0's 16 rows are copied from its confirm manifest into
`g2/online/a0.manifest.tsv` (same run folders), because `--expect 16` needs
exactly 16 runs on each side (A0's manifest holds all 75).

**Pass** (v2's dev rule, as the plan's §6.3): GB levels >= A0's; 16 of 16 GB
runs complete; paired wins >= losses; no game worse on both seeds.
`uv run python tools/paired_compare.py --base g2/online/a0.manifest.tsv:mb_gated_att
--new g2/online/manifest.tsv:GB --rule dev --expect 16` (`gb_sweep.py` runs it
at the end, with GB-free against A0 and GB against GB-free beside it).

**Reported, not gating.** GB against GB-free (a tie is reported plainly as "the
book adds nothing at this stage"); GB-free against A0; avoidable waste and
masking risk online (from `s5_stats.json` and `events.jsonl`); colour no-ops
dropped and rules demoted (rule survival); moves the guide changed; levels 2
and up; actions per second against A0's.

**Caveats, stated with the result.** A0's runs are from 27-28 Sep and GPU runs
are not reproducible past the first training step, so the comparison is of
distributions (CLAUDE.md); A0's recordings are the older kind (levels are
unaffected). The book was written from A0's seed-0 recordings of these same
games: G2 is a dev-game result, labelled as tuned.

**SETTLED (b): no LLM calls online in G2** (Matt, 18 Oct). H2 is not built;
the book is fixed before the run, built offline from A0's seed-0 recordings, so
GB runs share the GPU 4 at a time (about 6 h for GB and GB-free together).
Building H2 first (online S2 calls, plan §5.8; GB one at a time beside the
server, 12-20 h) would have moved G2 past 29 Oct.

**SETTLED (c): S5 as built** (Matt, 18 Oct): S5's online re-binding does not
use S4's role tie-break (`[carry] roles_in_bind` stays off). Its exploratory
test (`pool-g0b-g1.md`, tuned on dev games): m0r0's G1 rules 6.8% → 26.5% at
T1, the pooled book unchanged.

**SETTLED (d): G2 runs S5 v1 as built** (prune, hints, map; Matt, 18 Oct).
Probes, which the plan's cut line keeps with prune and hints, are added for
dev sweep 2, so G2 stays on its dates.

**Settings.** As 5a: `glassbox.toml` config hash `6c5d95983cf6fa97`, `[act]`
`f6ce02211dee2c82`, `[carry]` `893dcab4f6e33df8`, S5 VERSION 1 with the code
defaults listed in 5a; the agent's own settings are `mb_gated_att`'s
(`presets.py`), unchanged.

**Expectation, written before running.** On tu93 and tr87 the book has no no-op
rule and Goose does not click, so GB and GB-free play as A0 does (their runs
are, in effect, A0 run again: a measure of seed-to-seed noise). The guide's
effect should show on vc33 and ft09 (the counterfactual's 60.1% and 22.9%),
where fewer dead clicks could mean levels sooner; little elsewhere. GB and
GB-free within 2 levels of each other in total (the LLM's no-op rules added at
most 3.6 points in the counterfactual). The pass is uncertain: about 40%. With
2 seeds a game, "no game worse on both seeds" can fail on noise alone.

**Void.** If a GB run uses a different book, code or settings than registered;
if `cpu_check` with `EVAL_GB` unset does not match move for move; if a run
ends on an error and is not rerun before the verdict.

## 6. G3: templates on held-out games

*REGISTERED 2 Nov 2026 (Matt), before any G3 run, with the catalog
(`tools/artifacts.py add glassbox_templates_v1 artifacts/glassbox_templates_v1.jsonl
--games dev,seen`): the commit that marks this section registered in the table
above is its timestamp. H3 v1 was built and tested on synthetic data and on the
seen games only; no Glassbox stage has touched an A/B-offline game (only their
recordings' format was checked, as plan §6.3 asks).*

**What is built (2 Nov, code `734600b`).** H3 TEMPLATES v1
(`custom_agents/gb/h3_templates.py`):

- **The catalog**, `artifacts/glassbox_templates_v1.jsonl` (`make gb-catalog`,
  rebuilt byte for byte; sha256 `c263262ecffd8d75...`): 40 templates (16 button,
  24 click), every rule trusted on its training level, lint-clean and with
  PARAMS, of `pool_g0b_g1` (the 8 dev games: G0b's and G1's candidates) and
  `smoke_lp85` (lp85, a seen game). bind() removed from 1 (ft09 #31: coordinate
  literals). No duplicates: none by code, and the behaviour check could compare
  only 4 of the 40 (the others apply to fewer than 20 of its synthetic bank's
  1,800 moves). Report: `results/glassbox/h3_catalog/h3_templates/catalog_report.md`.
- **Try**: on a game's training level, for each group S2 would call, every
  template of the group's family re-bound by `bind.search` with no binding
  preferred, the group's `[templates] search_budget_s` = 240 s (the plan's 4
  minutes) shared among them; adopted only if trusted there (v2's trust).
- **Use**: in GB+T, S2 starts each group from its adopted templates; a group
  whose template carries skips the first round and gets residual prompts within
  the same 8 calls (`s2_write`, TEMPLATES).
- **Guards**: every offline stage refuses the untouched tier; an A/B-offline
  game needs `--g3`, and the catalog is used on one only if it matches its
  registry entry.

**Known before registration.** v1's try on the seen games (2 Nov,
`results/glassbox/h3v1_smoke/`): ls20, which gave the catalog no rule, 4 groups,
64 tries, 0 adopted (nearest: m0r0's ACTION1 rule, 98.9% claimed-exact on 1,802
moves, with no gain); lp85 adopted only its own rule (template 13, both click
groups). Version 0 (18 Oct) adopted 0 of 21 on both. The A/B-offline games' A0
seed-0 recordings are logged like the dev games' (the same arrays; 93,887 to
99,413 moves each).

**Question.** On games no Glassbox artifact was built from, do rules learned on
the dev and seen games, carried by re-binding, give the book more trusted rules
and more coverage than the LLM writes alone, at the same LLM budget?

**Games and evidence.** The A/B-offline tier (section 2): ar25, lf52, re86,
s5i5, sc25, sp80, su15, tn36; A0's seed-0 recordings (the `[run]` manifest), with
CP1's level rule (training level: the first with >= 500 moves; transfer level:
the next with >= 50 distinct cases; fit split: its first 300 moves) and S0 on,
as in G1.

**Arms.**
- **GB**: S0 -> S1 -> S2 -> S3 -> S4 -> the guard fitter, G1's procedure and
  settings (section 4): the same model with thinking on, 20,480-token answers,
  one code-only retry and one repair, 4 first-round candidates and up to 8 more
  calls per group, at most 12 groups per game. No templates.
- **GB+T**: the same, with H3's try after S1 and S2 started from what it adopts
  (`--set templates.enabled=true` on S2's command only).

**What runs.** `make gb-g3 G3=1 G3_SHARE=1` (SETTLED (a)), once, with the server up (`experiments/llm/serve.sh`), the PC on AC power,
on a commit where the code it runs is unchanged since `734600b` (`git diff
734600b -- custom_agents/gb tools/gb_offline.py tools/gb_gate.py experiments/glassbox
artifacts/glassbox_templates_v1.jsonl` prints nothing): GB (run `g3_gb`), then
GB+T (`g3_gbt`), then `tools/gb_gate.py g3 --run g3_gbt --base g3_gb`, which
writes `g3_gbt/g3_verdict.{json,md}`. If a run stops (a power cut, a server
crash), the same command is rerun and S2's cached answers are reused; a group
that fails for a machine or server reason is rerun before the verdict, and one
that fails for its rules' own reasons is a result.

**Pass** (plan §6.3), as `tools/gb_gate.py g3` computes it:
- **Primary**: on >= 5 of the 8 games, GB+T has MORE trusted rules than GB AND a
  HIGHER training-level cell coverage, both strictly. Trusted rules: v2-trusted
  in S3's grading plus the guard fitter's rescues (G1's count); cell coverage:
  the composed book after the guard fitter (G1's primary).
- **Wrong**: T1's wrong cases, pooled over the games with a transfer level (each
  game's wrong share times its changing cases, so to about one case), no higher
  for GB+T than for GB.
- **Overrun**: answers that ran out of room, pooled over the LLM's answers (first
  round, refinement, residual and retry answers; templates and guard-narrowed
  rules are not answers), no higher for GB+T.
- **Pass = all three.**

**Reported, not gating.** Per game: templates tried, adopted, in the book and
carried to T1; distinct templates reused; the share of GB+T's trusted rules that
are templates; LLM requests saved (GB's minus GB+T's); negative transfer (a game
where GB+T's cell coverage or T1 is below GB's); template coincidence (a
template in the book that S4 does not carry to the transfer level, with S4's
reason). GB's numbers are also the first held-out test of S1-S4: G1's table for
these 8 games.

**Settings.** `experiments/glassbox/glassbox.toml` config hash `6c5d95983cf6fa97`
(as G2's): `[write]` `75d996c8d133b7a9` (G1's), `[mask]` `5561d138585be439`,
`[see]` `a31392fb68e47122`, `[check]` `635ce93f9ee63cd1`, `[carry]`
`893dcab4f6e33df8`, `[templates]` `8b696760c638c342` (`enabled = false` in the
file, true only on GB+T's S2 command); vocabulary `glassbox_vocab_v1`; catalog
`glassbox_templates_v1` (registry hash `0ba3d961eda68c23`; the file's sha256 `c263262ecffd8d75`); model
`cyankiwi/Qwen3.8-27B-AWQ-INT4`, served as `rulebook`.

**Expectation, written before running.** Few templates will be adopted: on the
seen games v1's try adopted none on the game that gave the catalog no rule
(ls20), and version 0 none of 21 on either. So GB+T should equal or nearly equal
GB on most games, and the primary is expected to fail: pass about 10% (the plan's
35-40% was written before either smoke test). The wrong and overrun conditions
are expected to hold, since the arms differ only where a template is adopted
(one answer cache, SETTLED (a)). GB's
own cell coverage is expected below G1's on the dev games: S1, H1 and S2 were
built on the dev games, and these games were never looked at.

**SETTLED (a): one answer cache** (Matt, 2 Nov: "Share it, G3_SHARE=1"). Section 8 (v2's honesty rules)
says answer caches are never shared between scored runs. Wherever no template is
adopted, GB+T asks exactly GB's questions (the same evidence, prompts and seeds:
the cache key is the whole request), but a fresh call need not repeat its answer
(sampling on the GPU is not bit-reproducible), so with two caches part of any
difference between the arms is the LLM's own noise. *Recommendation:* GB+T's S2
starts from a copy of GB's answer cache (`G3_SHARE=1`, copied after GB's S2 and
before GB+T's), so an identical question gets the identical answer and the arms
differ only where a template changed what was asked; it also saves about 7 h of
GPU. Nothing is learned between the arms (an answer is reused only for the
byte-identical request), but it departs from the rule's letter, so it is stated
here and in section 11. (The alternative, two caches as section 8 reads, about
15 h, was not chosen.)

**Void.** If the code, the catalog, the model or the settings differ from the
above; if the verdict is computed while a group that failed for a machine or
server reason has not been rerun.

**What it decides** (plan §6.3). Pass: the confirm's configuration is GB+T.
Fail: templates are not adopted, the confirm runs GB, and G3 is reported as a
result in its own right (reuse is a finding either way).

## 7. G4: the confirm

*REGISTERED 7 Nov 2026 (Matt: "lets go with what you said ... you can push
everything and start the run now"), before any G4 run; the commit that marks
this section registered in the table above is its timestamp. Written 5 Nov,
after section 7a's verdict (PASS, 5 Nov: GB 72 levels vs A0-fresh 67, 6 / 24 /
2; `dev-sweep-2.md`). Comparator settled by Matt on 5 Nov: a same-day A0 arm on
all 75 runs. Pausing added on 7 Nov, before registration, at Matt's request ("I
wont be able to run the full 27 hours straight, so lets make sure that
everything is able to be paused"). No OPEN item.*

**Question.** On all 25 games, does Goose guided by S5 v2 complete more levels
than the adopted Goose run beside it?

**Why this design (a change from plan §6.3, made before registration).** The
plan judged G4 against A0's 75 confirm runs of 27 Sep (112 levels). The
unchanged A0, run again on 19 Oct, completed 33 levels on 16 of those runs
where 27 Sep had 37 (`a0-fresh.md`), and dev sweep 2 was judged against a
same-day A0 for that reason. So G4's comparator is A0 run in the same sweep,
arms interleaved; the 27 Sep runs are reported beside it.

**Arms.** A0-fresh: `--agent mb_gated_att`, `EVAL_GB` unset (the adopted Goose,
unchanged). GB: `EVAL_GB=1 EVAL_GB_BOOK=pool_g0b_g1 --agent mb_gated_att`, S5
VERSION 2 as in 7a (`colour_judge = "level_end"`, `mask_bars = true`). 25 games
× seeds 0, 1, 2 × 100,000 actions = 75 runs per arm, 150 in all. Seeds 0-2 are
A0's confirm seeds, so the 27 Sep runs pair with both arms. What GB is on each
tier: on the 8 dev games, the book's no-op rules plus colour no-ops and goal
hints (tuned on these games: G2, dev sweep 2); on the other 17 the book has no
rules (`s5_act.noop_rules` finds none), so GB is colour no-ops and goal hints
only, with no LLM output: the same as GB-free. The LLM's rules can reach levels
only on the dev games.

**What runs.** `make gb-g4 BOOK=pool_g0b_g1 G4=1` (`tools/gb_sweep.py --run g4
--arms A0-fresh,GB --games all --seeds 0,1,2 --cap 100000 --book pool_g0b_g1
--g4`), once, the PC on AC power, on a commit where the code it runs is
unchanged since `9b1ac79` (`git diff 9b1ac79 -- custom_agents tools
experiments/glassbox run_local.py compute_metrics.py` prints nothing): 150 runs
in the order seed, game (dev, seen, A/B-offline, untouched, each in `tiers.py`'s
order), arm (A0-fresh, then GB), 4 at a time on the GPU, each scored by
`compute_metrics.py` and added to `results/glassbox/g4/online/manifest.tsv` as
it finishes. `--g4` refuses any other arms, games, seeds or cap, so G4 cannot
run in part. About 27-30 h of running (dev sweep 2: 64 runs in 11 h 29 min of
running; A0's 75-run confirm about 15 h), **in as many parts as needed**: `make
gb-pause` (no new run starts; the sweep stops when the runs in progress finish)
or `make gb-stop` (the sweep and its runs in progress are killed now) or a
reboot each keep every finished run, and `make gb-g4 BOOK=pool_g0b_g1 G4=1
RESUME=1` continues. A run enters the manifest only when it ends normally, so a
run cut by a stop or a reboot is in no manifest and is rerun whole (its partial
folder stays where it is). The PC is never put to sleep with a run in progress
(S5's rule process has a 5 s timeout); it is stopped or paused first. `make
gb-status` shows runs done, runs in progress and the time left, and no levels.
The sweep's log never shows a held-out game's levels
(`done ... levels=sealed`); the run folders and per-run logs hold them, and
nobody reads a held-out game's levels there before the verdict (watching the
run means the sweep's log and error checks only).

**Adopt** (the plan's confirm rule, §6.3): GB's levels strictly more than
A0-fresh's; paired wins > losses; no game worse on all 3 seeds; 75 of 75 runs of
each arm complete (`--expect 75`: one run per game and seed, the same cap, none
ended on an error). `uv run python tools/paired_compare.py --base
g4/online/manifest.tsv:A0-fresh --new g4/online/manifest.tsv:GB --rule confirm
--expect 75 --seal g4/online/verdict_gb_vs_a0_fresh.sealed` (paths under
`results/glassbox/`; `gb_sweep.py --g4` runs it once every run is in and writes
`verdict_gb_vs_a0_fresh.md`). The verdict is computed on all 25 games; the
held-out tiers' per-game rows go to the sealed file and each held-out tier shows
as one subtotal row. BLOCKED means a run is missing or ended on an error: it is
rerun (`RESUME=1`) before any verdict is read.

**Reported, not gating.** Levels by tier (dev, seen, A/B-offline, untouched;
the untouched tier is the clean held-out number); GB against A0's 27 Sep runs
(112 levels) under the same rule, and A0-fresh against them (drift since 27 Sep),
each with its own sealed file (`gb_vs_a0.md`, `a0_fresh_vs_a0.md`); games with
at least one level; levels of 2 and above; per-game rows for the dev and seen
games; S5 online: moves the guide changed, colours carried and dropped, rules
re-bound and demoted, actions per second of each arm. S5's numbers on held-out
games are given by tier until their rows are opened (a colour is carried only
at a level-up, so per-game counts would show levels). Held-out per-game rows
are sealed (section 8) and opened only after the verdict, on Matt's word, with
`paired_compare --open-sealed <file> --reason "..."` (logged in
`artifacts/registry.json`).

**Caveats, stated with the result.** On the dev games S5 v2 and the book are
tuned (labelled so). GPU runs are not reproducible past the first training
step: arms are compared as distributions over seeds. The dev games' seeds 0-1
were played before (G2, A0 run again) and their seed 0 recordings wrote the
book; that reuses seeds, not runs. A0's 27 Sep recordings are the older kind
(levels unaffected). lp85 is noisy: by chance alone, its 3-run gap falls within
±8 levels 90% of the time (below).

**Known before registration.** 7a's verdict (PASS: GB 72 vs A0-fresh 67 on the
8 dev games, seeds 3-6; every win and loss on vc33, dc22, cd82); 7a's last
reported item (5 Nov evening, CPU): replayed with the agent's own mask, dev
sweep 2's 32 GB recordings carry exactly the colours those runs carried online,
each at the same level (87 of 87; `dev-sweep-2.md`); S5 v2's offline check and
online smoke (`s5-v2.md`); the seen-game smoke (5 Nov, code
`0edd38c`, `results/glassbox/g4_smoke/`: `gb_sweep.py` with G4's two arms on
ls20 and lp85, seed 0, 20,000 actions, one run each, not evidence of levels): no
errors, all 4 runs at the cap; GB's runs record S5 VERSION 2 with `level_end`
and `mask_bars` and no rules (the book has none for these games); on lp85 the
guide changed 12.4% of moves, carried 5 colours and dropped 1 (one covered
click changed a live cell), on ls20 (no clicks) it changed none; GB 44.4 vs
A0-fresh 44.5 act/s on lp85, 36.0 vs 36.0 on ls20; levels lp85 5 and 5, ls20 1
and 1; the pausing check (7 Nov, `results/glassbox/pause_test/`: a seen-game
sweep launched as `make gb-g4` launches, 2 arms x ls20, lp85 x seeds 0-1 x
2,000 actions): a stop mid-run took 1 s and left no process running; resumed,
then paused mid-run (the 4 runs in progress finished and were kept), then
resumed to the end: every run in the manifest once, the cut runs in none. From
`0edd38c` (the smoke's code) to `9b1ac79` only `gb_sweep.py`'s `--status`,
`--pause` and `--stop` were added; no run's play differs. A0's own 27 Sep
results on all 25 games (published 28 Sep,
`upgrade-confirm-results.md`) were used for the noise estimate below
(`results/glassbox/g4_noise/`). No G4 run, and no online S5 run on a held-out
game, has been made.

**Expectation, written before running.** GB within noise of A0-fresh. The
guide prunes dead clicks on click games (the counterfactual: vc33 60.1%, ft09
22.9%); on the 17 games without a book it has only colour no-ops and goal hints.
The noise was estimated by drawing each arm's runs, with replacement, from each
game's measured unguided runs (A0's 27 Sep seeds on every game; on the dev games
also A0 run again and dev sweep 2's A0-fresh): with no effect anywhere, the gap
between the two arms' 75-run totals falls within ±11 levels 90% of the time
(lp85 alone, on which A0 completed 5, 7 and 2 levels, ±8), and the confirm rule
passes 36% of the time by chance; if dev sweep 2's gain on the dev games is real
(GB's dev-game runs drawn from its dev sweep 2 runs) and nothing changes
elsewhere, it passes 54%. So the verdict will say little on its own, either
way: read it with the tier totals and with whether the dev tier repeats dev
sweep 2. Adoption: about 45% (rough).

**Settings.** `experiments/glassbox/glassbox.toml` config hash
`8c8e1cb023c827d2`, `[act]` `bcf6c0c0e4c8bd94`, `[carry]` `893dcab4f6e33df8`
(as 7a); S5 VERSION 2 with 7a's settings; the agent's settings are
`mb_gated_att`'s (`presets.py`), unchanged.

**Void.** If a GB run uses a different book, code or settings than above; if a
run ends on an error and is not rerun before the verdict; if the PC sleeps or
reboots and the interrupted runs are not rerun whole; if a sealed file is opened
before the verdict.

### 7a. Dev sweep 2: GB against the same-day A0 (G4's precondition)

*REGISTERED 4 Nov 2026 (Matt: "register 7a and start"), before any dev sweep 2
run; written 3 Nov. Design settled by Matt on 2 Nov (a same-day A0 arm, 4 seeds
per arm) and 3 Nov (seeds 3-6, no GB-free arm, S5 v2 as the candidate,
registered as 7a). No OPEN item.*

**Question.** On the 8 dev games, does Goose guided by S5 v2 complete at least
as many levels as the adopted Goose run beside it, on the same days?

**Why this design (what G2 taught).** G2 compared GB with A0's 27 Sep runs.
The unchanged A0, run again on 19 Oct on the same 16 runs, completed 33 levels
where the 27 Sep runs completed 37 (`a0-fresh.md`): seed noise is about ±2.6
levels per 16-run total, and a gap against runs made weeks earlier cannot be
told from drift. So the comparator here is A0 run in the same sweep, arms
interleaved, with twice G2's seeds.

**Arms.** A0-fresh: `--agent mb_gated_att`, `EVAL_GB` unset (the adopted
Goose, unchanged). GB: `EVAL_GB=1 EVAL_GB_BOOK=pool_g0b_g1 --agent
mb_gated_att`, S5 VERSION 2 with `[act] colour_judge = "level_end"` and
`mask_bars = true` (below).
8 dev games x seeds 3, 4, 5, 6 x 100,000 actions = 32 runs per arm. No run so
far has used seeds 3-6 (A0's confirm 0-2; G2 and A0 run again 0-1). No GB-free
arm: G2 (GB 34, GB-free 35) and the counterfactual (the LLM's no-op rules add
<= 3.6 points of cover) already answer what the book adds, and at 4 seeds a
difference of that size would still be inside the noise.

**What runs.** `make gb-dev2 BOOK=pool_g0b_g1 DEV2=1` (`tools/gb_sweep.py
--run dev2 --arms A0-fresh,GB --games dev --seeds 3,4,5,6 --cap 100000 --book
pool_g0b_g1 --dev2`), once, the PC on AC power, on a commit where the code it
runs is unchanged since `ecae24b` (`git diff ecae24b --
custom_agents tools experiments/glassbox run_local.py compute_metrics.py`
prints nothing): 64 runs, 4 at a time on the GPU, in the order seed, game, arm
(each game and seed runs A0-fresh, then GB), each scored by
`compute_metrics.py` and added to `results/glassbox/dev2/online/manifest.tsv`
as it finishes (a pause or reboot keeps finished runs; `--resume` continues).
About 12 h (G2's 32 runs took 6 h).

**Pass** (v2's dev rule, as G2's): GB levels >= A0-fresh's; 32 of 32 runs of
each arm complete; paired wins >= losses; no game worse on all 4 seeds.
`uv run python tools/paired_compare.py --base dev2/online/manifest.tsv:A0-fresh
--new dev2/online/manifest.tsv:GB --rule dev --expect 32` (`gb_sweep.py
--dev2` runs it at the end and writes `verdict_gb_vs_a0_fresh.md`).

**What it decides** (plan §6.3). Pass: G4 runs, with GB (S5 v2, book
`pool_g0b_g1`; not GB+T, since G3 failed) as its configuration, registered in
section 7 before it starts. Fail: G4 does not run; the report covers G1-G3,
the counterfactual, G2, this sweep and the funnel, and says where it stopped.

**Reported, not gating.** Levels per game and seed for both arms; levels of 2
and above; A0-fresh's spread across its 4 seeds beside A0 run again's
(seeds 0-1, 19 Oct) as a noise measure; moves the guide changed; colours
carried and dropped online, against S5 v2's replay of the same recordings with
the agent's mask (`replay_mask = "agent"`), as in `s5-v2.md`; rules re-bound
and demoted; actions per second of each arm. No comparison with A0's 27 Sep
runs (different seeds).

**Caveats, stated with the result.** S5 v2 was designed and checked on dev-game
recordings (G2's), so this is a dev-game result, labelled as tuned; the book
was written from A0's seed-0 recordings of these games. GPU runs are not
reproducible past the first training step, so the arms are compared as
distributions over seeds (CLAUDE.md). On tu93 and tr87 the book has no no-op
rule and Goose does not click, so there GB plays as A0 does: those 16 pairs
measure noise. In v2, as in v1, the book steers Goose only through its no-op
rules (no probes, no IMAGINE).

**Known before registration.** S5 v2's offline check (`s5-v2.md`, 3 Nov, CPU,
no game run): a replay that rebuilds the agent's own mask from a recording
reproduces what G2's GB-free runs carried online with v1 (9 of 10 recordings
colour for colour), and with v2 carries the counterfactual's colours on all 10
(m0r0 7 and 3 instead of 1 and 0, cd82 3 instead of 0, vc33 a level earlier);
on A0's 24 dev recordings with the pooled book it gives 5a's numbers exactly
(avoidable waste vc33 60.1%, ft09 22.9%, dc22 8.4%, cd82 6.3%, m0r0 5.4%;
masking <= 0.05%). `mask_bars` was added after the first pass showed every
remaining online drop came from a bar's last cell on row 63. The online smoke
(vc33 and m0r0, seed 0, 20,000 actions, GPU, 3 Nov, `ecae24b`): no errors, 71-75
act/s two at once; online the guide carried exactly the colours the agent's-mask
replay of the same recordings carries (vc33 6 of 6, m0r0 2 of 2, each at the
same level), none dropped; it changed 39.8% of vc33's moves and 2.8% of m0r0's.
vc33 reached level 4 at action 18,666 (one run, not evidence of levels). No dev sweep 2
run, and no run with seeds 3-6, has been made.

**Expectation, written before running.** GB within noise of A0-fresh: the
guide's effect should show on vc33 and ft09 (the counterfactual's 60.1% and
22.9% avoidable waste) and, with v2, a little on m0r0 and cd82; nothing on tu93
and tr87. The noise on a 32-run total is about ±3.7 levels (G2's ±2.6 per 16
runs, times the square root of 2), larger than any effect G2 or the
counterfactual suggests, so the verdict mostly measures noise: pass about 50%
(a tie passes "levels >=", and "no game worse on all 4 seeds" is rarely failed
by noise alone).

**Settings.** `experiments/glassbox/glassbox.toml` config hash
`8c8e1cb023c827d2`; S5 reads from `[act]` (`bcf6c0c0e4c8bd94`) prune = on, hints = on,
alpha = 0.1, gamma = 1.0, hint_drop_moves = 2,000, colour_judge = "level_end",
mask_bars = true (replay_mask is replay-only), and from `[carry]` (`893dcab4f6e33df8`)
noop_min_clicks = 20, online_min_cases = 10, online_max_wait = 1,000; in the code
(`s5_act.DEFAULTS`, VERSION 2) as in 5a: noop_rule_min_cases = 10, 2 hints, a
re-binding retried at twice the moves up to 4,000, the background never a hint.
The agent's own settings are `mb_gated_att`'s (`presets.py`), unchanged.

**Void.** If a GB run uses a different book, code or settings than above; if a
run ends on an error and is not rerun before the verdict; if the PC sleeps or
reboots and the interrupted runs are not rerun whole.

## 8. Honesty rules

Kept from v1 and v2 (v2's section 8, registered 7 Oct 2026): pre-registration
before each run; anything tuned on dev games is labelled as such; the "off" path
is checked for isolation (`tools/cpu_check.py`, for `goose` and `mb_gated_att`);
the world model uses its own random stream; answer caches make offline reruns
exact and are never shared between scored runs; `paired_compare --expect`
blocks a verdict when runs are missing; cross-game artifacts come only from the
dev and seen games and are frozen and hashed in the registry before any
held-out use; the tiers of section 2, with the untouched tier run only inside
the confirm; sealed per-game held-out results in the confirm; **no learning
between scored runs** (frozen, declared artifacts built beforehand are allowed
and listed in the registry).

New in Glassbox: v2 is closed formally (section 1). CP0 and CP1 are final; the
replacement is motivated by CP1's diagnosis; every Glassbox gate is registered
here before any Glassbox run it judges.

## 9. Failure taxonomy

v1's flags stand (logging failure; unsupported action; no rules admitted; low
coverage; observation aliasing; no cleared level; completion test failed to fit;
completion test didn't transfer; search limit or watchdog; plan mismatch;
intervention budget exhausted), and so do v2's (level-bound rule; binding
ambiguous; binding failed; claim too narrow; schema mismatch; negative
transfer). Glassbox adds:

| Flag | Means |
|---|---|
| perception gap | S1 explains fewer than 50% of a game's changing cases (draft revised 16 Oct: the plan's "closure" cannot fail as written, so the flag uses S1's "explained"; plan §5.1 step 3) |
| guard overfit | a fitted guard fails its hold-out, or fails on the next level |
| imagined mismatch | an imagined step (S5 IMAGINE) differs from the real screen when walked |
| template coincidence | a template is trusted on a held-out game's training level but wrong at T1 |

## 10. Frontier showcase limits

*Not used (marked 7 Nov 2026, with section 7's registration): the showcase was cut
on 3 Nov (plan §7.4 item 16). The text below stays as drafted on 16 Oct; it
would bind only if the showcase came back.*

Copied unchanged from v2's section 7.2 (registered 13 Oct 2026). Read its
"sections 3 to 6" as this file's sections 3 to 7, and "the playbook or CP5's
training data" as any Glassbox artifact (H1's vocabulary, H3's templates).

> The design (model, games, budget, the table to be reported) is added here
> before it runs. Whatever the design, these limits hold:
>
> - It is **descriptive only**. It is not a gate, it cannot change any verdict in
>   sections 3 to 6 or any adoption decision, and its levels are never added to
>   the totals of our own arms.
> - **Nothing flows back.** Frontier-written rules, helpers or lessons do not
>   enter any registered artifact, the playbook or CP5's training data, and no
>   setting of our own system is changed after seeing its results.
> - It uses **dev and seen games only**. The A/B-offline and untouched tiers are
>   not shown to a frontier model.
> - Only the rule writer changes: the same recordings, prompts, checker, trust
>   rules, measuring tools and budgets in calls and tokens as the local run it is
>   compared with. A hard spend cap is set before it starts.
> - It is reported apart from every other result, with the caveat that a frontier
>   model may have seen these public games.

## 11. Changes after registration

*(Each entry: date, section, what changed, why, and whether any run had
started.)*

1. **16 Oct 2026, section 3, after G0 ran (no change to its text or numbers).**
   The run's manifest records `341ebec+dirty`. The only difference from a
   clean tree was the `ARC-AGI-3-Agents` submodule's local edits
   (`agents/__init__.py`, `agents/structs.py`, the game harness), present
   before this session and not imported by anything G0 runs; G0's code was
   unchanged since `c051e50` as required. Recorded so "with a clean tree" is
   not read as met to the letter.
2. **16 Oct 2026, section 3, after G0 ran.** The run's summary has no T1 for
   tu93: `s3_guards.py` looked for the transfer level as the training level
   + 1 (tu93: 2), but CP1's transfer level for tu93 is 3. No rule of tu93's
   was in scope, so its book is the same before and after, and its T1 before
   and after is the import's (3.6% per move; equal to CP1's registered
   number). Fixed after the run (the code now takes the first later level
   with a fit split; `tests/test_gb_guards.py` uses level 2). G0 was not
   rerun: no G0 number depends on it.
3. **16 Oct 2026, section 3b, after G0b ran (no change to its text or
   numbers).** As in entry 1, the manifest records `763d253+dirty` only because
   of the `ARC-AGI-3-Agents` submodule's local edits; the control was rerun at
   `763d253` just before G0b and printed "ALL EQUAL TO CP1".
4. **19 Oct 2026, section 5b, after G2 ran (no change to its text or
   numbers).** G2 started at `4174874`; 28 of its 32 runs record `a2cc3cf`,
   a commit made after the start that changed only `CLAUDE.md` (`git diff
   --stat 4174874 a2cc3cf`: 1 file, CLAUDE.md), so every run used the
   registered code. As before, the manifests say `+dirty` only because of the
   `ARC-AGI-3-Agents` submodule's local edits.
5. **2 Nov 2026, sections 6 and 8, before any G3 run.** For G3 only, GB+T's S2
   starts from a copy of GB's answer cache (section 6, SETTLED (a); Matt: "Share
   it, G3_SHARE=1"), where section 8 says answer caches are never shared between
   scored runs. An answer is reused only for a byte-identical request (the cache
   key is the whole request), so nothing is learned between the arms; the arms
   then differ only where a template changed what S2 asked.
6. **2 Nov 2026, section 6, after registration and before any G3 run started.**
   The registered launcher could not run: in `make gb-g3` (gb.mk at `734600b`) a
   line inside `$(if $(G3_SHARE),...)` ended in `\)`, which ends make's line
   continuation, so the shell got an unterminated quote (21:47) and ran nothing:
   no run folder was made, and `results/glassbox/g3/` held only the server's
   log. Those two lines were fixed (the copy step on one line, `G3_CACHE` for
   its path) and the generated command checked with `sh -n` before running: it
   is section 6's sequence, the copy just before GB+T's S2. Nothing else
   differs from `734600b`: `git diff 734600b -- custom_agents/gb tools/gb_offline.py
   tools/gb_gate.py experiments/glassbox artifacts/glassbox_templates_v1.jsonl`
   shows only these lines of `experiments/glassbox/gb.mk`. G3 runs from the
   commit that records this entry.
7. **3 Nov 2026, section 6, after G3 ran (no change to its text or numbers).**
   Both runs record `ebba7e1+dirty`, as in entry 1 only because of the
   `ARC-AGI-3-Agents` submodule's local edits. In entry 6, "(21:47)" is when
   the run that worked started (21:46:57); the launch that failed was at
   21:45. GB+T's S2 sent no request to the server (every answer came from the
   copy of GB's cache); on sc25 the binding search's time budget gave one
   unadmitted first-round rule a different grade (`g3-templates.md`, "One
   cache"), which changes no number section 6 gates on or reports.
8. **5 Nov 2026, section 7a, after dev sweep 2 ran (no change to its text or
   numbers).** The sweep was paused at 08:03 at Matt's request (he needed the
   GPU) with its STOP file, so the 4 runs in progress finished and none was cut
   short (52 of 64 done); it was resumed at 12:41 with `--resume`, after checking
   that the code was unchanged since `ecae24b`, the config hash was
   `8c8e1cb023c827d2` and the PC was on AC power. Section 7a allows a pause
   ("a pause or reboot keeps finished runs"). All 64 runs record `3386f77+dirty`,
   as in entry 1 only because of the `ARC-AGI-3-Agents` submodule's local edits.
9. **8 Nov 2026, section 7, after G4 ran (no change to its text or
   numbers).** The sweep was paused at Matt's request with `make gb-pause`
   (asked Sun 8 Nov 08:09): the 4 runs in progress finished and were kept, so
   none was cut short (130 of 150 done at 08:29). It was resumed at 11:25 with
   `RESUME=1`, after checking that the code was unchanged since `9b1ac79`
   (`git diff 9b1ac79 -- custom_agents tools experiments/glassbox run_local.py
   compute_metrics.py` printed nothing), HEAD was still `11d76cb`, the config
   hash was `8c8e1cb023c827d2`, the PC was on AC power and the GPU was idle.
   Section 7 allows this. The PC neither slept nor rebooted during the sweep
   (up since 7 Nov 09:04), and no rules process was switched off. All 150 runs
   record `11d76cb+dirty`, as in entry 1 only because of the `ARC-AGI-3-Agents`
   submodule's local edits. The three sealed files were opened after the
   verdict (8 Nov, logged in `artifacts/registry.json`), as Matt asked on
   7 Nov (plan §7.4 item 19).
10. **16 Nov 2026, sections 2 and 7 (no change to a registered text or
    number), written before any run of it.** An exploratory Goose screen at
    Matt's request (his brief of 16 Nov, "upgrade screen 3";
    `docs/1-goose-upgrades/upgrade-screen3.md`): 9 arms of the adopted Goose,
    with and without three new Goose upgrades (`map_sched`, `objclick`,
    `EVAL_TRAIN_EVERY` / `EVAL_TRAIN_RECENT`), on all 25 games x seed 0 x 5,000
    actions, 225 runs. It plays the A/B-offline and untouched tiers outside a
    confirm, which section 2 keeps for G3 and G4. That is allowed now because
    every Glassbox gate has been run (the last, G4, on 7-8 Nov), so no
    registered test is still to come on those games. The screen uses no
    Glassbox code (`EVAL_GB` unset), no LLM and no cross-game artifact; no
    upgrade is changed after its results are seen, and nothing is adopted from
    it. No registered text or number is changed. Its results are reported by
    tier (dev and seen, A/B-offline, untouched). After it, the held-out games
    are no longer unseen for these three upgrades: a later test of them there
    is a repeat on new seeds, not a held-out test.
11. **19 Nov 2026, sections 2 and 7 (no change to a registered text or
    number), written before any run of it.** A test at Matt's request (his
    decisions of 19 Nov; `docs/4-knowledge-planner/kp-plan.md`, and the test's
    own page, `kp-test.md`, which holds its rule): Goose with upgrade screen
    3's three upgrades (`SOT`), the same with the Knowledge Planner (a
    groupmate's planner, run unedited through `custom_agents/kp_bridge.py`,
    `EVAL_KP=1`), and `SOT` again, on all 25 games x seeds 11 and 12 x 5,000
    actions, 150 runs. It plays the A/B-offline and untouched tiers outside a
    confirm, which section 2 keeps for G3 and G4. As for entry 10, that is
    allowed because every Glassbox gate has been run. The planner was built
    and checked on dev and seen games only (`kp-phase0.md`,
    `kp-offline-dev.md`, `kp-dev-sweep.md`). Its tools refuse the other 15
    games outside the test, and no run or recording of them was made or read
    for it; the list of games that offer no click, which names re86 and wa30,
    is from the engine probe's table of 10 Nov. The test uses no Glassbox
    code (`EVAL_GB` unset; the two are refused together), no LLM and no
    cross-game artifact: every run starts with an empty knowledge store.
    Nothing is changed after its results are seen, nothing is adopted from it
    and no preset is created. No registered text or number is changed. Its
    results are reported by tier. After it, the held-out games are no longer
    unseen for the planner. For `SOT` they were already played at seed 0
    (entry 10): the test's two baseline arms are a repeat on new seeds.
12. **20 Nov 2026, sections 2 and 7 (no change to a registered text or
    number), written before any run of it.** A test at Matt's request (20
    Nov: "commit and push, then run the registered test on all 25 games"; the
    test's own page, `docs/4-knowledge-planner/kp-explorer-test.md`, holds its
    two rules): `SOT-KP` (Goose with upgrade screen 3's three upgrades and the
    Knowledge Planner), the same with a groupmate's explorer for games with
    keys (their agent E21, run unedited through `custom_agents/kp_bridge.py`,
    `[explore] keys = "e21"`), and `SOT-KP` again, on all 25 games x seeds 16
    and 17 x 5,000 actions, 150 runs. It plays the A/B-offline and untouched
    tiers outside a confirm, which section 2 keeps for G3 and G4. As for
    entries 10 and 11, that is allowed because every Glassbox gate has been
    run. The explorer was chosen and checked by this project on dev and seen
    games only (`kp-explorer.md`): its probe and the offline tool refuse the
    other 15 games outside a registered test, and no run or recording of them
    was made or read for it. Its author, the groupmate, ran E21 on eight games
    of their own while building it, and five of those are held-out here (ar25,
    lf52, bp35, cn04, ka59); the test reports those five apart. The list of
    the 18 games on which Goose can send a key is read from the moves Goose
    made in the planner's test (entry 11), whose runs are finished. The test
    uses no Glassbox code (`EVAL_GB` unset), no LLM and no cross-game
    artifact: every run starts with an empty knowledge store. Nothing is
    changed after its results are seen, nothing is adopted from it and no
    preset is created. No registered text or number is changed. Its results
    are reported by tier. After it, the held-out games are no longer unseen
    for the explorer. For `SOT-KP` they were already played at seeds 11 and 12
    (entry 11): the test's two control arms are a repeat on new seeds.
13. **21 Nov 2026, sections 2 and 7 (no change to a registered text or
    number), written before any run of it.** A test at Matt's word (20 Nov,
    evening, asked which GPU runs the night may hold: first the ten dev and
    seen games, then all 25 games on new seeds if the repairs gain on
    recordings and in that sweep; the test's own page,
    `docs/4-knowledge-planner/kp-fixes-test.md`, holds its rule): `SOT-KP21`
    (Goose with upgrade screen 3's three upgrades, the Knowledge Planner and
    the groupmate's explorer E21, entry 12's arm), the same with six repairs
    to the planner and the explorer (`custom_agents/kp_fixes.py`, switched on
    by `experiments/kp/kp_fix.toml`; the groupmate's files are not edited),
    and `SOT-KP21` again, on all 25 games x seeds 18 and 19 x 5,000 actions,
    150 runs. It plays the A/B-offline and untouched tiers outside a confirm,
    which section 2 keeps for G3 and G4. As for entries 10 to 12, that is
    allowed because every Glassbox gate has been run. The repairs were found
    and checked on dev and seen games only (`kp-fixes.md`): from the
    recordings of those ten games, with the offline tool, which refuses the
    other 15 games outside a registered test. No recording of a held-out game
    was read for them, and no held-out game's source. What was read of the
    held-out games is the results page of entry 12's test (its levels per
    game, and that the explorer cleared no later level on ten games), which
    is what prompted the look at the recordings of the dev and seen games.
    The test uses no Glassbox code (`EVAL_GB` unset), no LLM and no
    cross-game artifact: every run starts with an empty knowledge store.
    Nothing is changed after its results are seen, nothing is adopted from it
    and no preset is created. No registered text or number is changed. Its
    results are reported by tier. For `SOT-KP21` the held-out games were
    already played at seeds 16 and 17 (entry 12): the test's two control arms
    are a repeat on new seeds. After it, the held-out games are no longer
    unseen for the repairs.
14. **4 Dec 2026, sections 2 and 7 (no change to a registered text or
    number), written before any run of it.** The final ladder, at Matt's word
    (4 Dec: one last run for the report, the shorter option of two seeds;
    its page, `docs/4-knowledge-planner/kp-final-test.md`, holds its rule):
    `goose`, `adopted`, `SOT`, `SOT-KP` and `SOT-KP21F` (each the agent an
    earlier entry ran under that name) on all 25 games x seeds 21 and 22 x
    5,000 actions, 250 runs. Its one rule is `SOT` against `adopted`, the
    confirm rule of `tools/paired_compare.py`. It plays the A/B-offline and
    untouched tiers outside a confirm, allowed as for entries 10 to 13 because
    every Glassbox gate has been run. It uses no Glassbox code, no LLM and no
    cross-game artifact. Nothing is changed after its results are seen,
    nothing is adopted from it and no preset is created. Results are reported
    by tier.
15. **4 Dec 2026, sections 2 and 7 (no change to a registered text or
    number), written before any run of it.** The SOT confirm, at Matt's word
    (4 Dec; its page, `docs/1-goose-upgrades/sot-confirm-test.md`, holds its
    rule): `adopted`, `SO` and `SOT` (upgrade screen 3's `base`, `SO` and
    `SOT`) on all 25 games x seeds 23, 24 and 25 x 5,000 actions, 225 runs,
    after entry 14's runs. It is the confirm screen 3's results page proposed
    on 17 Nov, moved from seeds 1 to 3 (used by G4 and dev sweep 2) to seeds no
    earlier run used. Its rule is the confirm rule for `SOT` against
    `adopted`. As for entry 14: the held-out tiers outside a confirm, no
    Glassbox code, no LLM, nothing changed after its results are seen. A pass
    creates no preset; adopting `SOT` is Matt's decision.
