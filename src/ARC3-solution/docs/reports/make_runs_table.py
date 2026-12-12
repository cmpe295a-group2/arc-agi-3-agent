#!/usr/bin/env python3
"""make_runs_table.py - runs.csv: a row per run of the registered online tests, two exploratory sets and A0 again.

The problem it fixes: the report's numbers live under results/, which git does not hold, and only totals are
typed into the pages. This table puts every run's levels, and the action at which each level came, in git.

    PYTHONHASHSEED=0 uv run python docs/reports/make_runs_table.py [--out docs/reports/runs.csv]

It reads the seventeen run sets in TESTS (1,963 runs): the fourteen registered online tests, from Plan B's dev
sweep (15 Sep) to the SOT confirm (5 Dec); two exploratory sets the figures read before the final ladder
(upgrade screen 3, the 20 Nov ladder); and A0 run again (19 Oct, exploratory: the noise yardstick for G2).
Upgrade screen rounds 1 and 2 and the planner's three dev sweeps are not in it. It reads them as
make_impact_charts.py does, through manifest.read_manifest and analyze_curves.read_metrics, and makes no run
and gives no verdict. It writes nothing, and exits non-zero,
unless every arm's levels add up to its page's total, each arm has one action cap, and the arms of a run set
hold the same games at the same seeds, each run once. Plan B's dev sweep is the one set whose page gives no
totals (it gives levels by game); its arms are checked against the runs' own sums, 25, 32, 27 and 27.

A row is one run; test names its run set (TESTS below gives its page). budget is the run's action cap (its
run_config.json); won is true or false; paths are relative to the repo root. levelup_actions are
compute_metrics.py's level-up times, on the actions-taken clock, space-separated: the first action of the next
level, so one action after the move that completed the level, except a level completed on the run's final move,
which is recorded at that move. So level 1 took the first value minus 1 actions (ft09 in the planner's test:
616 is a level of 615 actions), and experiments/kp/rhae_table.py counts the actions of each level exactly.

A run's final move is never in its recording, and runs before 3 Oct have no run_end.json, the engine's own
level count that compute_metrics.py adds since then (b7f40e9). So a September run that won its game is one
level short. Eleven September runs won lp85 and show 7 of its 8 levels: one in each of Plan B's A0 and A1 and
the upgrade confirm (the run logs say WIN at actions 90,306, 79,196 and 66,132, so 54, 79 and 112 are each one
short), six in Plan B's dev sweep, and two of the return map's A4 runs in its dev test (45 is 47). The pages'
totals count them at 7, and so does this table; no verdict and no better / same / worse count changes. won
comes from run_end.json's termination, so it is empty for the runs before 3 Oct.
"""
import argparse
import csv
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import tiers  # noqa: E402
from analyze_curves import read_metrics  # noqa: E402
from manifest import read_manifest  # noqa: E402

# (test, manifest, {arm: the levels its page gives over all the arm's runs}), oldest first. The pages, in
# docs/1-goose-upgrades/: plan-B-dev-sweep-results (no totals: the runs' own sums), plan-B-confirm-sweep-results,
# option-1-dev-results, option-1-confirm-results, upgrade-confirm-results, carry-results,
# upgrade-screen3-results, sot-confirm-results; docs/3-glassbox/: g2-online, a0-fresh, dev-sweep-2, g4-confirm;
# docs/4-knowledge-planner/: kp-results, kp-ladder, kp-explorer-results, kp-fixes-results, kp-final-results.
TESTS = [
    ("plan-B-dev", "results/sweeps/sweep_20260915_200509.manifest", {"A0": 25, "A1": 32, "A2": 27, "A3": 27}),
    ("plan-B-confirm", "results/sweeps/sweep_20260917_224431.manifest", {"A0": 54, "A1": 79}),
    ("map-dev", "results/sweeps/sweep_20260923_214629.manifest", {"A1": 32, "A4": 45}),
    ("map-confirm", "results/sweeps/sweep_20260924_233007.manifest", {"A4": 58}),
    ("upgrade-confirm", "results/confirm_upgrade/20260927_221915/manifest.tsv", {"mb_gated_att": 112}),
    ("g2", "results/glassbox/g2/online/manifest.tsv", {"GB": 34, "GB-free": 35}),
    ("a0-fresh", "results/glassbox/a0_fresh/online/manifest.tsv", {"A0-fresh": 33}),
    ("dev-sweep-2", "results/glassbox/dev2/online/manifest.tsv", {"A0-fresh": 67, "GB": 72}),
    ("g4-confirm", "results/glassbox/g4/online/manifest.tsv", {"A0-fresh": 101, "GB": 110}),
    ("carry-test", "results/sweeps/sweep_20261112_135205.manifest", {"A5": 81, "A6": 87}),
    ("upgrade-screen3", "results/screen3/20261116_235041/manifest.tsv",
     {"base": 15, "S": 18, "O": 19, "T": 20, "SO": 19, "ST": 21, "OT": 18, "SOT": 22, "base2": 15}),
    ("kp-test", "results/kp/test/20261119_181131/manifest.tsv", {"SOT": 44, "SOT-KP": 62, "SOT2": 47}),
    ("kp-ladder", "results/kp/ladder/20261120_102540/manifest.tsv", {"goose": 17, "adopted": 32}),
    ("kp-explorer-test", "results/kp/test_e21/20261120_134836/manifest.tsv",
     {"SOT-KP": 58, "SOT-KP21": 59, "SOT-KP2": 57}),
    ("kp-fixes-test", "results/kp/test_fix/20261121_003919/manifest.tsv",
     {"SOT-KP21": 59, "SOT-KP21F": 67, "SOT-KP21B": 60}),
    ("kp-final", "results/kp/final/20261204_185507/manifest.tsv",
     {"goose": 16, "adopted": 31, "SOT": 40, "SOT-KP": 63, "SOT-KP21F": 66}),
    ("sot-confirm", "results/kp/sot_confirm/20261205_012113/manifest.tsv", {"adopted": 46, "SO": 65, "SOT": 62}),
]
COLUMNS = ["test", "manifest", "arm", "game", "tier", "seed", "budget", "actions_taken", "levels",
           "levelup_actions", "won", "run_dir"]


def run_row(test, manifest, row):
    d = row["run_dir"]
    d = os.path.normpath(os.path.relpath(d, ROOT) if os.path.isabs(d) else d)    # G4's manifest: absolute paths
    if d.startswith(".."):
        sys.exit(f"{row['run_dir']}: a run outside the repo")
    m = read_metrics(d)
    with open(os.path.join(d, "run_config.json")) as f:
        cap = json.load(f)["max_actions"]
    ups = [int(a) for a, _ in m.get("levelup_events") or []]
    end = m.get("termination")                                  # absent without run_end.json (before 3 Oct)
    if len(ups) != m["levels_completed"] or end not in (None, "cap", "win"):
        sys.exit(f"{d}: {len(ups)} level-ups against levels_completed {m['levels_completed']}; ended {end!r}")
    return {"test": test, "manifest": manifest, "arm": row["arm"], "game": row["game"],
            "tier": tiers.tier_of(row["game"]), "seed": int(row["seed"]), "budget": cap,
            "actions_taken": m["_budget"], "levels": len(ups), "levelup_actions": " ".join(map(str, ups)),
            "won": "" if end is None else str(end == "win").lower(), "run_dir": d}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="docs/reports/runs.csv", help="the table to write (relative to the repo root)")
    a = ap.parse_args()
    os.chdir(ROOT)
    rows, bad = [], []
    print(f"{'test':<17} {'arm':<13} {'runs':>4} {'games':>5}  {'seeds':<9} {'budget':>7} {'levels':>6} {'page':>5}")
    for test, manifest, expect in TESTS:
        runs = [run_row(test, manifest, r) for r in read_manifest(manifest, strict=True)]
        if {r["arm"] for r in runs} != set(expect):
            bad.append(f"{test}: arms {sorted({r['arm'] for r in runs})}, the page's {sorted(expect)}")
        first = None
        for arm, total in expect.items():
            mine = [r for r in runs if r["arm"] == arm]
            pairs = sorted((r["seed"], r["game"]) for r in mine)
            seeds, games = sorted({s for s, _ in pairs}), sorted({g for _, g in pairs})
            caps, got, first = sorted({r["budget"] for r in mine}), sum(r["levels"] for r in mine), first or pairs
            print(f"{test:<17} {arm:<13} {len(mine):>4} {len(games):>5}  {' '.join(map(str, seeds)):<9} "
                  f"{'/'.join(map(str, caps)):>7} {got:>6} {total:>5}")
            if got != total or len(caps) != 1:
                bad.append(f"{test} {arm}: {got} levels against the page's {total}, action caps {caps}")
            if pairs != [(s, g) for s in seeds for g in games] or pairs != first:
                bad.append(f"{test} {arm}: not each of its games once at each seed, as the run set's first arm")
        rank = {arm: i for i, arm in enumerate(expect)}
        rows += sorted(runs, key=lambda r: (rank.get(r["arm"], len(rank)), r["arm"], r["seed"], r["game"]))
    if bad:
        sys.exit("runs.csv not written:\n  " + "\n  ".join(bad))
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} runs to {a.out}")


if __name__ == "__main__":
    main()
