#!/usr/bin/env python3
"""kp_fix_verdict.py - the rule of the repairs' test, and the tables read beside it.

The problem it fixes: the test's rule was written before its runs
(docs/4-knowledge-planner/kp-fixes-test.md). This applies it the same way every
time, from the sweep's manifest, and gives no verdict before every run is in.
It is the explorer's rule file (kp_explorer_verdict.py) again for other arms,
with its first rule only; that file is left as the explorer's test used it.

    FIXTEST=1 uv run python experiments/kp/kp_test.py verdict             the verdict and the tables
    FIXTEST=1 uv run python experiments/kp/kp_fix_verdict.py [--sweep results/kp/test_fix/<stamp>] [--partial]

It writes <sweep>/verdict.md and <sweep>/runs.csv and prints the page.

The arms: SOT-KP21 (Goose with upgrade screen 3's upgrades, the planner and the explorer), SOT-KP21F
(the same with the repairs of custom_agents/kp_fixes.py), SOT-KP21B (SOT-KP21 again).

THE RULE, more levels (the rule of the planner's test and rule A of the explorer's):
  score             an arm's levels completed by 5,000 actions, summed over its runs
  clears the noise  SOT-KP21F's score is above both SOT-KP21's and SOT-KP21B's, AND SOT-KP21F - SOT-KP21
                    is above the 97.5th percentile of the chance gap
  the chance gap    how far two totals of the SAME agent come apart: this test's own differences
                    SOT-KP21B - SOT-KP21, one per game and seed, drawn again with replacement, each with
                    a sign at random, and summed; 10,000 times, seed 0

Everything else is reported and is not part of the rule.
"""
import argparse
import os
import statistics as st
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (ROOT, os.path.join(ROOT, "tools"), os.path.join(ROOT, "custom_agents"), HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import kp_bridge  # noqa: E402  (the settings' hashes)
import kp_explorer_verdict as X  # noqa: E402  (the games with keys, the explorer's rows, the page's writer)
import kp_test as T  # noqa: E402
import kp_verdict as V  # noqa: E402  (the runs, the chance gap, the paired tables)
import levels_by_budget as L  # noqa: E402
import tiers  # noqa: E402

BASE, NEW, AGAIN = "SOT-KP21", "SOT-KP21F", "SOT-KP21B"
PLANNED = ("ft09", "lp85")  # the games on which the planner has planned a level, in every run so far
ANCHOR = (40, 80)           # SOT-KP21 or SOT-KP21B outside this many levels on 50 runs: check the set-up
SEEN_BEFORE = "SOT-KP21 59 levels on seeds 16 and 17 (the explorer's test)"


def rule_levels(runs, pairs):
    """The rule on the (game, seed) pairs every arm has."""
    score = {arm: V.total(runs, arm, pairs) for arm in (BASE, NEW, AGAIN)}
    bar = V.chance_gap([runs[AGAIN][p]["levels"] - runs[BASE][p]["levels"] for p in pairs])
    gap = score[NEW] - score[BASE]
    above_both = score[NEW] > score[BASE] and score[NEW] > score[AGAIN]
    return dict(score=score, gap=gap, bar=bar, above_both=above_both, clears=above_both and gap > bar)


def repair_rows(new_runs):
    """Per game: what the repairs did in the SOT-KP21F runs (the bridge's own counts)."""
    rows = []
    for game in sorted({g for g, _ in new_runs}):
        stats = [r["kp"] for (g, _), r in sorted(new_runs.items()) if g == game and r["kp"]]
        levels = [v for s in stats for v in s.get("levels", [])]
        first = [v for v in levels if v["level"] == 1]
        rows.append([game, tiers.tier_of(game), "yes" if game in X.KEYS else "no", len(stats),
                     sum(s.get("levels_by_planning", 0) for s in stats), sum(s.get("levels_by_explorer", 0) for s in stats),
                     sum(s.get("levels_by_goose", 0) for s in stats),
                     sum(v["ended"] == "cleared by the explorer" for v in first),
                     sum(s.get("clock_lines", 0) for s in stats), sum(s.get("clock_deaths", 0) for s in stats),
                     sum(s.get("game_overs", 0) for s in stats), sum(s.get("kp_errors", 0) for s in stats)])
    return rows


def write(out, partial=False):
    """The verdict page of one sweep. Returns its text."""
    runs, jobs = V.load(out), T.sweep_jobs()
    arms = [a for a in T.ARM_NAMES if a in runs]
    wanted = sorted({(j.game, j.seed) for j in jobs})
    pairs = [p for p in wanted if all(p in runs.get(a, {}) for a in T.ARM_NAMES)]
    missing = len(jobs) - sum(len(runs.get(a, {})) for a in T.ARM_NAMES)
    lines = [f"# {T.NAME[0].upper() + T.NAME[1:]}: the verdict", "",
             f"Sweep `{os.path.relpath(out, V.ROOT)}`. {len(pairs)} of {len(wanted)} game-and-seed pairs have every arm; "
             f"{missing} of {len(jobs)} runs are missing.", ""]
    if not pairs or (missing and not partial):
        lines.append(f"**No verdict and no table: {missing} runs are not in the manifest yet.**"
                     + ("" if not pairs else " (`--partial` shows the tables on the pairs that are complete.)"))
        return X.finish(out, lines, runs)

    # 1. the rule (a verdict only when every run is in)
    a = rule_levels(runs, pairs)
    say = ("CLEARS THE NOISE" if a["clears"] else "INSIDE THE NOISE at this budget") if not missing else \
        "NOT GIVEN: the sweep is not complete"
    lines += ["## The rule: more levels", ""] + V.table(["Arm", "Levels by 5,000 actions"], [[x, a["score"][x]] for x in T.ARM_NAMES])
    lines += [f"- {NEW} above both {BASE} and {AGAIN}: **{'yes' if a['above_both'] else 'no'}** "
              f"({a['score'][NEW]} against {a['score'][BASE]} and {a['score'][AGAIN]}).",
              f"- {NEW} - {BASE} = **{a['gap']:+d}**; the chance gap's 97.5th percentile is **{a['bar']}** levels "
              f"(from the {len(pairs)} differences {AGAIN} - {BASE}, which sum to "
              f"{a['score'][AGAIN] - a['score'][BASE]:+d}): {'above' if a['gap'] > a['bar'] else 'not above'} it.",
              "", f"**The repairs, more levels: {say}.**", ""]
    for arm in (BASE, AGAIN):
        if not ANCHOR[0] <= a["score"][arm] * len(wanted) / len(pairs) <= ANCHOR[1]:
            lines += [f"**Sanity anchor: {arm} ended on {a['score'][arm]} levels, outside {ANCHOR[0]} to {ANCHOR[1]}. "
                      f"Check the set-up (engine mode, flags) before reading anything here.**", ""]
    lines += [f"On other seeds, for scale: {SEEN_BEFORE}.", ""]

    # 2. reported, not part of the rule
    keys = [p for p in pairs if p[0] in X.KEYS]
    groups = [("all games", pairs), ("lp85 and ft09 (the planner plans there)", [p for p in pairs if p[0] in PLANNED]),
              ("games with keys (the explorer may act)", keys),
              ("the five other games with clicks only", [p for p in pairs if p not in keys and p[0] not in PLANNED]),
              ("games with keys: this project's dev and seen", [p for p in keys if p[0] in tiers.BUILD_FROM]),
              ("games with keys: held-out here", [p for p in keys if p[0] not in tiers.BUILD_FROM])]
    groups += [(f"tier: {name}", [p for p in pairs if p[0] in games]) for name, games in V.TIER_GROUPS]
    lines += ["## Reported, not part of the rule", "", "### Levels by budget, and by kind of game", ""]
    lines += V.table(["Games", "Pairs"] + [f"{x} by {t:,}" for t in V.BUDGETS for x in arms],
                     [[name, len(ps)] + [V.total(runs, x, ps, t) for t in V.BUDGETS for x in arms] for name, ps in groups if ps])
    versus = [(NEW, BASE), (NEW, AGAIN), (AGAIN, BASE)]
    rows = []
    for name, ps in (("all games", pairs), ("games with keys", keys), ("held-out tiers", [p for p in pairs
                                                                                           if p[0] not in tiers.BUILD_FROM])):
        for new, base in versus:
            v = V.against(runs, new, base, ps)
            rows.append([name, f"{new} - {base}", f"{v['delta']:+d}", f"[{v['lo']:+.0f}, {v['hi']:+.0f}]",
                         f"{v['better']} / {v['same']} / {v['worse']}", ", ".join(v["worse_on_every_seed"]) or "none"])
    lines += ["### Pair by pair", ""]
    lines += V.table(["Games", "Difference", "Levels", "95% interval, games resampled", "Pairs better / same / worse",
                      "Games worse on every seed"], rows)
    lines += ["### Every game and seed", ""]
    lines += V.table(["Game", "Tier", "Keys", "Seed"] + arms + ["Level-ups at action: " + " ; ".join(arms)],
                     [[g, tiers.tier_of(g), "yes" if g in X.KEYS else "no", s] + [runs[x][g, s]["levels"] for x in arms]
                      + [" ; ".join(" ".join(map(str, runs[x][g, s]["ups"])) or "-" for x in arms)] for g, s in pairs])
    lines += ["### Level races: who finished a level in fewer actions", "",
              "| Levels | Races | Games | New faster | Base faster | Same or undecided | Net | 95% interval | Median ratio |",
              "|---|---|---|---|---|---|---|---|---|"]
    for new, base in versus:
        every, with_keys = V.races(runs, new, base, pairs), V.races(runs, new, base, keys)
        lines += [L.race_row(f"{new} against {base}, all games, level 1", [r for r in every if r[2] == 1]),
                  L.race_row(f"{new} against {base}, games with keys, level 1", [r for r in with_keys if r[2] == 1]),
                  L.race_row(f"{new} against {base}, games with keys, levels 2 and up", [r for r in with_keys if r[2] >= 2])]
    lines.append("")

    # 3. what the planner, the explorer and the repairs did
    by = lambda arm, k: sum((runs[arm][p]["kp"] or {}).get(k, 0) for p in pairs)
    lines += ["### Who cleared the levels", ""]
    lines += V.table(["Arm", "By planning (E20)", "By the explorer (E21)", "All levels"],
                     [[x, by(x, "levels_by_planning"), by(x, "levels_by_explorer"), V.total(runs, x, pairs)] for x in arms])
    lines += [f"### What the repairs did ({NEW} runs)", ""]
    lines += V.table(["Game", "Tier", "Keys", "Runs", "Levels by planning", "Levels by the explorer", "Levels by Goose",
                      "Level 1 cleared by the explorer", "Bar lines taken from Goose", "Game overs not booked (the clock's)",
                      "Game overs", "Errors"], repair_rows({p: runs[NEW][p] for p in pairs}))
    lines += [f"### What the explorer did on the levels after the first, {NEW} and {BASE}", ""]
    for arm in (NEW, BASE):
        lines += [f"{arm}:", ""] + V.table(
            ["Game", "Tier", "Used by E21's author", "Runs", "Runs with a level 1", "Levels entered after the first",
             "Cleared by the explorer", "Cleared by Goose", "The explorer's moves on them", "Goose's moves on them", "Errors"],
            X.explorer_rows({p: runs[arm][p] for p in pairs}))

    # 4. are the runs what they should be
    every = [r for x in arms for r in runs[x].values()]
    wrong = sorted(r["dir"] for r in every if not V.sot_flags(r["cfg"]))
    digest = lambda path: kp_bridge.digest(kp_bridge.load_settings(os.path.join(ROOT, path)))
    hashes = {BASE: digest(T.KP_E21_CONFIG), AGAIN: digest(T.KP_E21_CONFIG), NEW: digest(T.KP_FIX_CONFIG)}
    cfg_wrong = sorted(r["dir"] for x in arms for r in runs[x].values() if r["cfg"].get("kp_config_hash") != hashes[x])
    ms = {x: st.median(1000 * r["seconds"] / r["actions"] for r in runs[x].values()) for x in arms}
    lines += ["### Are the runs what they should be", "",
              f"- Ended at the cap or at a win: {sum(r['end'] in ('cap', 'win') for r in every)} of {len(every)} runs.",
              f"- SOT's flags in run_config.json: {len(every) - len(wrong)} of {len(every)}"
              + (f" (not: {', '.join(wrong[:5])})." if wrong else "."),
              f"- Each arm with its own settings (the explorer's for {BASE} and {AGAIN}, the repairs' for {NEW}): "
              f"{'yes' if not cfg_wrong else 'NO: ' + ', '.join(cfg_wrong[:5])}.",
              f"- Errors inside the planner's files: {sum((r['kp'] or {}).get('kp_errors', 0) for r in every)} "
              f"in {len(every)} runs.",
              "- Median time per action: " + ", ".join(f"{x} {ms[x]:.0f} ms" for x in arms)
              + f"; a run took {st.median(r['seconds'] for r in every) / 60:.1f} minutes at the median.", ""]
    return X.finish(out, lines, runs)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--sweep", default="", help="a sweep folder (default: the current one)")
    ap.add_argument("--partial", action="store_true", help="tables for a sweep that is not complete (never a verdict)")
    a = ap.parse_args()
    if not T.FIXTEST:
        sys.exit("this is the repairs' test's rule: put FIXTEST=1 in front")
    out = os.path.join(ROOT, a.sweep) if a.sweep else T.current()
    print(write(out, a.partial))
    print(f"\nwrote {os.path.relpath(out, ROOT)}/verdict.md and runs.csv")


if __name__ == "__main__":
    main()
