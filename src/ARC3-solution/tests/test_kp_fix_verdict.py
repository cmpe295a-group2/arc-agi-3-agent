"""experiments/kp/kp_fix_verdict.py: the repairs' test's rule, on made-up runs."""
import json
import os
import sys

import pytest

pytest.importorskip("arc_agi")      # kp_test's settings hash loads the bridge, which loads the reference

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "experiments", "kp"))
import kp_bridge  # noqa: E402
import kp_fix_verdict as F  # noqa: E402
import kp_test as T  # noqa: E402
import kp_verdict as V  # noqa: E402

ARMS = ("SOT-KP21", "SOT-KP21F", "SOT-KP21B")
GAMES = ("lp85", "tu93", "sp80", "ft09")        # two the planner plans, two with keys (one of them held-out)
SOT_CFG = {"label": "novel", "return_map": True, "train_every": 1, "train_recent": 16,
           "upgrades": "attempt,bars,map_sched,objclick"}
HASH = {arm: kp_bridge.digest(kp_bridge.load_settings(os.path.join(F.ROOT, T.KP_FIX_CONFIG if arm == "SOT-KP21F"
                                                                    else T.KP_E21_CONFIG))) for arm in ARMS}


def sweep(tmp_path, monkeypatch, ups, skip=()):
    """A made-up sweep of four games x two seeds x three arms. ups[arm][game] = (the level-up actions
    at seed 18, at seed 19)."""
    jobs = [T.Job(g, s, a, 5000) for g in GAMES for s in (18, 19) for a in ARMS]
    monkeypatch.setattr(T, "sweep_jobs", lambda: jobs)
    monkeypatch.setattr(T, "ARM_NAMES", ARMS)
    monkeypatch.setattr(T, "NAME", "THE REPAIRS' TEST")
    monkeypatch.setattr(V, "ROOT", str(tmp_path))
    rows = []
    for j in jobs:
        if (j.game, j.seed, j.arm) in skip:
            continue
        mine = list(ups[j.arm][j.game][j.seed - 18])
        d = tmp_path / "runs" / j.arm / f"{j.game}_s{j.seed}"
        (d / "kp").mkdir(parents=True)
        keys, starts = j.game in F.X.KEYS, [0] + mine
        levels = [dict(level=k + 1, entered_at=starts[k], left_at=(mine[k] if k < len(mine) else 5000),
                       ended=("not cleared" if k == len(mine) else "cleared by Goose" if k == 0
                              else "cleared by the explorer" if keys else "cleared by planning"),
                       moves=({"goose": 10} if k == 0 else {"explorer": 20}) if keys else {})
                  for k in range(len(mine) + 1)]
        later = max(0, len(mine) - 1)
        stats = dict(dormant=False, kp_errors=0, levels=levels, explorer="e21", keys=keys, game_overs=4,
                     levels_by_planning=0 if keys else later, levels_by_explorer=later if keys else 0,
                     levels_by_goose=min(1, len(mine)), clock_lines=2 if keys and j.arm == "SOT-KP21F" else 0,
                     clock_deaths=3 if keys and j.arm == "SOT-KP21F" else 0)
        files = {"metrics.json": {"levels_completed": len(mine), "levelup_events": [[a, k + 1] for k, a in enumerate(mine)]},
                 "run_end.json": {"n_actions": 5000, "elapsed_s": 500.0, "termination": "cap"},
                 "run_config.json": dict(SOT_CFG, kp_config_hash=HASH[j.arm]),
                 "train_stats.json": {"train_steps": 4800}, "kp/kp_stats.json": stats}
        for name, content in files.items():
            (d / name).write_text(json.dumps(content))
        rows.append(f"runs/{j.arm}/{j.game}_s{j.seed}\t{j.game}\t{j.seed}\t{j.arm}\n")
    (tmp_path / "manifest.tsv").write_text("".join(rows))
    return str(tmp_path)


# Two runs of one agent: 23 and 21 levels (they differ by a level of tu93 at each seed and two of ft09 at one).
PLAIN = {"lp85": ([300, 400, 450, 700, 1900], [250, 350, 400, 620, 1000]), "tu93": ([1500, 1700, 2600, 4000], [1300, 1500, 2700]),
         "sp80": ([30], [200]), "ft09": ([600, 620, 660, 690, 740, 780], [500, 520, 560, 590, 640, 680])}
AGAIN = {"lp85": ([310, 410, 460, 710, 1200], [260, 360, 410, 630, 2500]), "tu93": ([1600, 1750, 2900], [1200, 1450, 2500, 4300]),
         "sp80": ([30], [250]), "ft09": ([400, 420, 460, 490], [900, 920, 960, 990, 1040, 1080])}
# The repairs: lp85 won at both seeds (8 levels), and a later level of sp80.
WON = [300, 400, 450, 700, 770, 830, 900, 1090]
FIXED = {"lp85": (WON, WON), "tu93": ([1500, 1530, 2100, 2800], [1300, 1330, 1900, 2600]),
         "sp80": ([30, 900], [220, 1500]), "ft09": PLAIN["ft09"]}


def rule(out):
    runs = V.load(out)
    return F.rule_levels(runs, sorted(runs["SOT-KP21"]))


def test_many_more_levels_than_two_controls_differ_clears_the_noise(tmp_path, monkeypatch):
    out = sweep(tmp_path, monkeypatch, {"SOT-KP21": PLAIN, "SOT-KP21B": AGAIN, "SOT-KP21F": FIXED})
    a = rule(out)
    assert a["score"] == {"SOT-KP21": 31, "SOT-KP21F": 40, "SOT-KP21B": 29} and a["gap"] == 9 and a["above_both"]
    assert a["gap"] > a["bar"] and a["clears"]
    text = F.write(out)
    assert "**The repairs, more levels: CLEARS THE NOISE.**" in text
    assert "| lp85 | seen | no | 2 | 14 | 0 | 2 | 0 | 0 | 0 | 8 | 0 |" in text     # 14 levels by planning, nothing for the explorer
    assert "| tu93 | dev | yes | 2 | 0 | 6 | 2 | 0 | 4 | 6 | 8 | 0 |" in text      # the bridge's counts of the two explorer repairs
    assert "| SOT-KP21F | 24 | 8 | 40 |" in text and "Each arm with its own settings" in text and ": yes." in text
    assert os.path.exists(os.path.join(out, "runs.csv")) and os.path.exists(os.path.join(out, "verdict.md"))


def test_a_few_more_levels_stay_inside_the_noise(tmp_path, monkeypatch):
    few = dict(PLAIN, sp80=([30, 900], [200]))                   # one level more than the first control
    out = sweep(tmp_path, monkeypatch, {"SOT-KP21": PLAIN, "SOT-KP21B": AGAIN, "SOT-KP21F": few})
    a = rule(out)
    assert a["gap"] == 1 and a["above_both"] and a["bar"] >= 1 and not a["clears"]
    assert "**The repairs, more levels: INSIDE THE NOISE at this budget.**" in F.write(out)


def test_a_lead_over_one_control_only_does_not_clear(tmp_path, monkeypatch):
    out = sweep(tmp_path, monkeypatch, {"SOT-KP21": PLAIN, "SOT-KP21B": FIXED, "SOT-KP21F": FIXED})
    a = rule(out)
    assert a["gap"] == 9 and not a["above_both"] and not a["clears"]


def test_no_verdict_before_every_run_is_in(tmp_path, monkeypatch):
    out = sweep(tmp_path, monkeypatch, {"SOT-KP21": PLAIN, "SOT-KP21B": AGAIN, "SOT-KP21F": FIXED},
                skip={("tu93", 19, "SOT-KP21B")})
    text = F.write(out)
    assert "No verdict and no table: 1 runs are not in the manifest yet" in text and "CLEARS" not in text
    partial = F.write(out, partial=True)
    assert "NOT GIVEN: the sweep is not complete" in partial and "CLEARS" not in partial
