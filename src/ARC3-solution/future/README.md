# Future work

Ideas not built or not fully tested yet. Most come from the review of 10 Nov 2026,
[improvement-lists-2026-11-10.md](improvement-lists-2026-11-10.md), which also compares the
project with published work. The rest come from what the planner's tests left open.

## Open ideas

| Idea | Work | What we know so far |
|---|---|---|
| Run `SO` or `SOT` at the full budget (100,000 actions) | about 56 GPU-hours for `SOT` on 25 games x 3 seeds, about a third of that for `SO` | at 5,000 actions `SOT` passed two registered tests, and `SO` (without the extra training) made 65 levels to `SOT`'s 62 in the SOT confirm, with no rule |
| Keep Goose's network across levels | 1 to 2 days | not built; carrying no-op colours and goal hints between levels was built and failed its test ([carry-results.md](../docs/1-goose-upgrades/carry-results.md)) |
| ACTION7 (undo) and a reset watchdog | 1 day, 6 to 7 GPU-hours | the probes found little for either to act on ([input-probes.md](../docs/1-goose-upgrades/input-probes.md)) |
| A stronger rule writer through a hosted model | 0.5 to 1 day | every LLM result so far used a local 27B model; the funnel says writing exact rules is where cases are lost |
| An LLM-written, replay-checked goal test | 2 to 3 days, about 12 GPU-hours | worth it only after a stronger writer |
| The LLM plays first, Goose takes over | 2 to 3 days | on hold: it needs the instructor's agreement |
| The LLM plans at stalls, checked by the game | 3 to 4 days, about 12 GPU-hours | not started |
| A small prior trained on traces of solved levels | 1 to 2 weeks | not started |
| The LLM proposes goal rules where the planner has none | 2 to 3 days | no game yet where it would act: the planner's rules fitted at every clear it reached |
| Level 1 by planning, with Goose as the fallback | not sized | the planner starts only after a level is cleared |
| A planner for games whose pieces move | not sized | the groupmate's E22 learned pieces and moves on four of six games but cleared no level by planning, and cost levels on tu93 |
| The explorer on level 1, in a longer run | built (`kp_fix_l1.toml`), off by default | at 5,000 actions it clears level 1 sooner on tu93 and ls20, gains no level, and lost g50t's level 1 at one seed |
| Two bugs in Goose: the return map marks a first-tried move dead after any game over, and a key can be sent on a frame of the wrong shape | each needs its own switch and test | noted, not fixed |
| Goose's progress-bar mask for the planner | small | by estimate, 73% of dc22's level-1 screens would fit the planner's object slots, against 42% now; the planner needs 95% |
| A clean port of the planner into separate, tested files | 2 to 3 days | worth it only if the planner stays, or for runs much longer than 5,000 actions; it cost 4% per action |

## Notes for building

- **ACTION7.** Six games (`tiers.NO_ACTION7`) play without it, because `run_local.py` drops
  actions the harness cannot name. The action index is fixed everywhere: 0 to 4 are
  ACTION1 to ACTION5 and `5 + 64*y + x` is a click, so a sixth button needs index 4101
  and every "5 or more means a click" test must learn it. Goose's network has 5 button
  outputs, so a sixth changes the network: its own flag, a new preset, and a CPU check
  that `goose` and `mb_gated_att` are unchanged with the flag off.
- **A reset watchdog.** The agent sends RESET only after a game over, and two resets in a
  row restart the whole game, so a watchdog must never fire twice running.
- **The LLM plays first.** The harnesses exist ([Tufa Labs](https://tufalabs.ai/research/duck-harness/),
  [Franzen](https://github.com/da-fr/arc-agi-3-solution)). The work is the relay: cap the
  LLM per game, save its actions, replay them as a prefix in `run_local.py`, then let
  `mb_gated_att` continue.

## How an idea leaves this folder

1. **Before building:** a page here says what changes, behind which flag, and how it will
   be tested (games, seeds, the rule for the verdict).
2. **Built:** the code goes where it belongs, off by default: a Goose upgrade in
   `custom_agents/` behind its own `EVAL_*` flag, a Glassbox stage in `custom_agents/gb/`.
3. **Tested:** the rule is registered before the first run, and the write-up goes in
   `docs/`. If it is adopted it gets a new preset; if not, its code stays off or moves to
   `legacy/`.
