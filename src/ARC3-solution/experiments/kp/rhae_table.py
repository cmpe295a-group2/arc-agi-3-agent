#!/usr/bin/env python3
"""rhae_table.py - the planned levels on the benchmark's own scale.

The problem it fixes: analyze_curves.py's --human-baselines divides the human
count by the actions since the start of the run, not by the level's own, and
has no cap, no level weights and no game score. So it cannot put the
planner's levels on the benchmark's scale. This script scores them the
benchmark's way, with the scorer in the installed arc_agi package
(arc_agi/scorecard.py: EnvironmentScoreCalculator's add_level and to_score,
called as they are, not written again here):

  a level     min(115%, (h / a)^2). h is the level's human count (baseline_actions in
              environment_files/<game>/*/metadata.json), a the run's actions on that level
              alone, resets included. A level not completed scores 0
  a game      the mean of its level scores weighted by level number (1, 2, ...), capped at
              the weighted share of levels completed (docs.arcprize.org/methodology)
  5x cut-off  the ARC-AGI-3 technical report's leaderboard protocol (arXiv 2603.24621,
              section 4.3) ends a run after 5 x h actions on a level. The report does not
              say how a stopped run is scored; we read it as: that level and every later
              one are not completed, and score 0

A level's actions are counted as kp_verdict.py counts them. A level the planner
cleared: from the run's kp/kp_stats.json, left_at - entered_at, +1 on a won
game's last level (the bridge does not see the winning move). Every other
level: from the level-ups in metrics.json. compute_metrics.py records a
level-up at the move after the one that completed the level, except a level
completed on the run's final move. Where both counts exist they are compared.

    uv run python experiments/kp/rhae_table.py                   the default runs (below)
    uv run python experiments/kp/rhae_table.py --runs <manifest>:<game>:<arm>[,<arm>...] ...

The default runs: ft09 in the planner's test (SOT-KP, and SOT for contrast,
seeds 11 and 12) and lp85 in the repairs' test (SOT-KP21F, and SOT-KP21 for
contrast, seeds 18 and 19).

It reads finished runs under results/ and writes nothing. It is not part of any
registered test. ARC says public-set scores are not a measure of progress
(analyze_curves.py has the quote): these are the project's own diagnostics.
"""
import argparse
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import manifest as _manifest  # noqa: E402

try:
    from arc_agi.scorecard import EnvironmentScoreCalculator  # noqa: E402  (the benchmark's own scorer)
except ImportError:      # the arc-agi package is installed apart from requirements.txt
    sys.exit("rhae_table.py needs the arc-agi package, which holds the benchmark's scorer (pip install arc-agi)")

DEFAULT_RUNS = ("results/kp/test/20261119_181131/manifest.tsv:ft09:SOT-KP,SOT",
                "results/kp/test_fix/20261121_003919/manifest.tsv:lp85:SOT-KP21F,SOT-KP21")
CUT = 5                  # the report's budget: a run ends after CUT x h actions on a level
WHO = {"cleared by planning": "planner", "cleared by the explorer": "explorer"}


def read_json(run_dir, name):
    path = os.path.join(ROOT, run_dir, name)
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        return json.load(f)


def human_counts(game):
    """The game's human action count for each level (metadata.json's baseline_actions, as kp_verdict.py reads it)."""
    for path in sorted(glob.glob(os.path.join(ROOT, "environment_files", game, "*", "metadata.json"))):
        with open(path) as f:
            return json.load(f).get("baseline_actions") or []
    return []


def levels(run_dir):
    """One run: its completed levels in order as (who, actions, a note when the two counts differ), the actions
    on the level it was still playing at the end (0 after a win), whether it won, and its last action.
    None for a run without metrics.json or run_end.json."""
    m, end, kp = read_json(run_dir, "metrics.json"), read_json(run_dir, "run_end.json"), read_json(run_dir, "kp/kp_stats.json")
    if "levelup_events" not in m or not end:
        return None
    ups = [int(a) for a, _ in m["levelup_events"] or []]
    done = [a - 1 for a in ups]                         # the move that completed each level ...
    if ups and m.get("levels_engine") == m.get("levels_completed_corpus", 0) + 1:
        done[-1] = ups[-1]                              # ... but the run's final move is recorded as it is
    won, last = end.get("termination") == "win", int(end.get("n_actions") or m.get("actions_taken", 0))
    records = kp.get("levels", [])
    by_level = {v["level"]: v for v in records}
    out = []
    for k, at in enumerate(done, start=1):
        a, v, note = at - (done[k - 2] if k > 1 else 0), by_level.get(k, {}), ""
        if v.get("ended") == "cleared by planning":     # kp_verdict.py's count for a planned level
            bridge = v["left_at"] - v["entered_at"] + (won and v is records[-1])
            note = "" if bridge == a else f"CHECK: the bridge counts {bridge}, the level-ups {a}"
            a = bridge
        out.append((WHO.get(v.get("ended"), "Goose"), a, note))
    return out, (0 if won else last - (done[-1] if done else 0)), won, last


def game_score(h, a, rest, cut=False):
    """The scorer's game score and level scores, in %. h: the human count of every level of the game; a: the
    actions of each completed level, in order; rest: the actions on the level the run ended in. With cut, the
    run stops at the first level over CUT x h, and that level and every later one count as not completed.
    The loop is the one in arc_agi's EnvironmentScorecard._calculate_score: every level of the game is
    added, the first one not completed with the actions left over, the later ones with 0."""
    calc, over = EnvironmentScoreCalculator(), False
    for k, hk in enumerate(h, start=1):
        ak = a[k - 1] if k <= len(a) else (rest if k == len(a) + 1 else 0)
        over = over or (cut and ak > CUT * hk)
        calc.add_level(level_index=k, completed=k <= len(a) and not over, actions_taken=ak, baseline_actions=hk)
    s = calc.to_score()
    return s.score, s.level_scores


def pct(x):
    return "<0.01%" if 0 < x < 0.005 else f"{x:.2f}%"


def score_run(row):
    """Print one run's table. Returns its summary row, its levels cleared by the planner, and the
    planned levels where the bridge's count and the level-ups differ."""
    game, h, run = row["game"], human_counts(row["game"]), levels(row["run_dir"])
    if run is None or not h or len(run[0]) > len(h):
        why = "no metrics.json or run_end.json" if run is None else "no human count for every level"
        print(f"### {game}, {row['arm']}, seed {row['seed']}: not scored ({why})\n")
        return None, 0, []
    done, rest, won, last = run
    a = [n for _, n, _ in done]
    score, per_level = game_score(h, a, rest)
    cut_score, _ = game_score(h, a, rest, cut=True)
    over = [(k, n, CUT * hk) for k, (n, hk) in enumerate(zip(a, h), start=1) if n > CUT * hk]
    print(f"### {game}, {row['arm']}, seed {row['seed']}: {len(a)} of {len(h)} levels"
          + (f", won at action {last:,}" if won else f" by action {last:,}") + "\n")
    print("| Level | Cleared by | Human h | Actions a | 5 x h | Score |\n|---:|---|---:|---:|---:|---:|")
    for k, hk in enumerate(h, start=1):
        if k <= len(a):
            who, n, _ = done[k - 1]
            print(f"| {k} | {who} | {hk} | {n:,} | {CUT * hk:,}{' (over)' if n > CUT * hk else ''} | {pct(per_level[k - 1])} |")
        else:
            state, n = ("not completed", f"{rest:,}") if k == len(a) + 1 else ("not reached", "-")
            print(f"| {k} | {state} | {hk} | {n} | {CUT * hk:,} | {pct(per_level[k - 1])} |")
    first = f"stopped at level {over[0][0]}: {over[0][1]:,} actions against {over[0][2]:,}" if over else "no level over 5 x h"
    print(f"\nGame score **{pct(score)}**. Under the 5x cut-off **{pct(cut_score)}** ({first}).")
    print(f"Run: `{row['run_dir']}`\n")
    over_text = "; ".join(f"{k} ({n:,} > {lim:,})" for k, n, lim in over) or "none"
    summary = [game, row["arm"], row["seed"], f"{len(a)} of {len(h)}" + (" (won)" if won else ""),
               pct(score), pct(cut_score), over_text]
    checks = [f"{game} {row['arm']} seed {row['seed']} level {k}: {note}" for k, (_, _, note) in enumerate(done, 1) if note]
    return summary, sum(who == "planner" for who, _, _ in done), checks


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--runs", nargs="+", default=list(DEFAULT_RUNS), metavar="MANIFEST:GAME:ARMS",
                    help="a manifest, a game and its arms (comma-separated); default: " + " ".join(DEFAULT_RUNS))
    args = ap.parse_args()
    rows, checks, planned = [], [], 0
    for spec in args.runs:
        path, game, arms = spec.rsplit(":", 2)
        found = _manifest.read_manifest(os.path.join(ROOT, path))
        for arm in arms.split(","):
            mine = {int(r["seed"]): r for r in found if r["game"] == game and r["arm"] == arm}  # the last row wins, as in kp_verdict.py
            if not mine:
                print(f"(no {arm} run of {game} in {path})\n")
            for seed in sorted(mine):
                summary, n_planned, notes = score_run(mine[seed])
                if summary:
                    rows.append(summary)
                    planned += n_planned
                    checks += notes
    print("## Every run\n")
    print("| Game | Arm | Seed | Levels | Game score | Under the 5x cut-off | Completed levels over 5 x h |")
    print("|---|---|---:|---|---:|---:|---|")
    for r in rows:
        print("| " + " | ".join(str(c) for c in r) + " |")
    if planned:
        print(f"\nThe planner's {planned} levels: the bridge's count and the level-ups "
              + ("agree on every one." if not checks else "differ:\n- " + "\n- ".join(checks)))
    else:
        print("\nNo level in these runs was cleared by the planner.")
    print("Scored by arc_agi's EnvironmentScoreCalculator. Public games, the local engine: "
          "the project's own diagnostics, not a benchmark result.")


if __name__ == "__main__":
    main()
