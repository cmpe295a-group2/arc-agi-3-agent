#!/usr/bin/env python3
"""make_impact_charts.py - four figures of what the project has changed so far, from the baseline to today.

The problem it fixes: every result sits in its own write-up, about one test at one budget. Nothing shows on
one page how far the agent has come, how soon its levels come, on which games, and whether the gains reach
the games the methods were not built on. This reads the finished runs through their manifests and draws:

  impact_levels.png      levels completed with the full budget (100,000 actions a game) and in the first
                         5,000 actions, a column per step of the project and a dot per seed
  impact_efficiency.png  levels completed against actions taken (a log scale), a line per agent
  impact_by_game.png     the same levels game by game: a table with a shade per cell
  impact_tiers.png       impact_levels.png in two rows on one scale: the 10 dev and seen games, which
                         Glassbox and the planner were built and tuned on, and the 15 held-out games (tiers.py)

each also as a PDF beside it, for print (written with no creation date, so drawing it again gives the same
bytes), and the numbers behind them as tables: impact_seed_totals.csv and impact_by_game.csv.

    uv run python docs/reports/make_impact_charts.py [--out docs/reports]

It makes no run and gives no verdict: it draws what the runs' metrics.json files say (levelup_events, on the
actions-taken clock). The runs are under results/, outside git, so it works on the machine that made them.
A column, a line or a cell is the mean over every 25-game run of that agent at that budget; AGENTS below
names those runs. The steps at 5,000 actions all come from one sweep, the final ladder (4-5 Dec, registered:
five agents on seeds 21 and 22), so they share their seeds; the steps at 100,000 come from their own tests.
Colours and marks follow experiments/kp/ladder_chart.py, so an agent keeps its colour from one figure to the
next (checked for colour-blind separation in the order drawn).
"""
import argparse
import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for _p in (ROOT, os.path.join(ROOT, "tools"), os.path.join(ROOT, "experiments", "kp")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import tiers  # noqa: E402
from analyze_curves import read_metrics  # noqa: E402
from ladder_chart import AXIS, GRID, INK, INK2, MUTED, SERIES, SURFACE, rounded_column  # noqa: E402
from manifest import read_manifest  # noqa: E402

LONG, SHORT = 100_000, 5_000        # the full budget of a game, and the short one the newest agents were tested at
GREY, VIOLET = MUTED, "#6250d6"     # a step that is in no other figure; the palette's seventh colour
BLUES = ["#cde2fb", "#b7d3f6", "#9ec5f4", "#86b6ef", "#6da7ec", "#5598e7", "#3987e5", "#2a78d6", "#256abf",
         "#1c5cab", "#184f95", "#104281", "#0d366b"]       # one hue, light to dark: more levels is darker
EMPTY = "#f1f0ec"                   # a cell with no level

PLAN_B = "results/sweeps/sweep_20260917_224431.manifest"            # 17 Sep: the baseline, and the novelty label
CONFIRM = "results/confirm_upgrade/20260927_221915/manifest.tsv"    # 27 Sep: the adopted Goose
G4 = "results/glassbox/g4/online/manifest.tsv"                      # 7-8 Nov: it again, and with Glassbox's guide
FINAL = "results/kp/final/20261204_185507/manifest.tsv"             # 4-5 Dec: the final ladder, every step at 5,000

# key: (name, name on two lines, colour, the runs played to the full budget, the runs read at the short budget).
# The repairs' step keeps its colour from the earlier figures, where the explorer alone had the one before it.
AGENTS = {
    "baseline": ("Baseline Goose", "Baseline\nGoose", SERIES[0], [PLAN_B + ":A0"], [FINAL + ":goose"]),
    "novelty": ("+ novelty label", "+ novelty\nlabel", GREY, [PLAN_B + ":A1"], []),
    "adopted": ("Adopted Goose", "Adopted\nGoose", SERIES[1],
                [CONFIRM + ":mb_gated_att", G4 + ":A0-fresh"], [FINAL + ":adopted"]),
    "glassbox": ("+ Glassbox guide", "+ Glassbox\nguide", VIOLET, [G4 + ":GB"], []),
    "sot": ("+ 3 more upgrades (SOT)", "+ 3 more\nupgrades\n(SOT)", SERIES[2], [], [FINAL + ":SOT"]),
    "planner": ("+ planner (E20)", "+ planner\n(E20)", SERIES[3], [], [FINAL + ":SOT-KP"]),
    "repairs": ("+ explorer (E21) and repairs", "+ explorer\n(E21) and\nrepairs", SERIES[5], [],
                [FINAL + ":SOT-KP21F"]),
}
FULL = ("baseline", "novelty", "adopted", "glassbox")                           # the steps measured at 100,000
FIRST = ("baseline", "adopted", "sot", "planner", "repairs")                    # the steps measured at 5,000
TIER_NAMES = {"dev": "Dev games\n(built on)", "seen": "Seen", "ab_offline": "Held out:\nA/B-offline",
              "untouched": "Held out:\nuntouched"}
# figure 4's two rows: (the games, the levels they hold, the row's title). A game holds a level per human baseline
# in its environment_files/<game>/*/metadata.json; 68 + 115 = the 183 of figure 1.
TIER_ROWS = ((tiers.BUILD_FROM, 68, "The 10 dev and seen games: Glassbox and the planner were built and tuned on "
                                    "these"),
             (tiers.HELD_OUT, 115, "The 15 held-out games (tiers.py, drawn 7 Oct): never used to build Glassbox or "
                                   "the planner"))


# ----------------------------------------------------------------------------------------------- the runs

def runs_of(specs):
    """One entry per 25-game run (an arm at one seed): (where it is from, {game: (level-up actions, actions
    taken, won)}). A game was won if its run says so or, in the recordings older than that field, if the run
    stopped well short of its arm's cap."""
    out = []
    for spec in specs:
        path, arm = spec.rsplit(":", 1)
        found = []
        for row in read_manifest(path, strict=True):
            if row["arm"] == arm:
                d = row["run_dir"] if os.path.isabs(row["run_dir"]) else os.path.join(ROOT, row["run_dir"])
                found.append((row["seed"], row["game"], read_metrics(d)))
        cap = max(m["_budget"] for _, _, m in found)
        by_seed = {}
        for seed, game, m in found:
            ups = [int(a) for a, _ in (m.get("levelup_events") or [])]
            end = m.get("termination")
            won = end == "win" or (end is None and m["_budget"] < 0.99 * cap)
            by_seed.setdefault(seed, {})[game] = (ups, m["_budget"], won)
        for seed, games in sorted(by_seed.items(), key=lambda kv: int(kv[0])):
            if len(games) != 25:
                sys.exit(f"{spec} seed {seed}: {len(games)} games, not 25")
            out.append((f"{path}:{arm} seed {seed}", games))
    return out


def levels(run, budget, game=None):
    """Levels a 25-game run had completed by a budget: over all its games, or on one."""
    games = [run[game]] if game else run.values()
    return sum(sum(1 for a in ups if a <= budget) for ups, _, _ in games)


def levels_on(run, budget, games):
    """Levels a 25-game run had completed by a budget on some of its games (a tier)."""
    return sum(levels(run, budget, g) for g in games)


def mean(values):
    values = list(values)
    return sum(values) / len(values)


def read_all():
    """{agent: {budget: its 25-game runs}} for the two budgets."""
    return {key: {LONG: runs_of(full), SHORT: runs_of(first)} for key, (_, _, _, full, first) in AGENTS.items()}


# ------------------------------------------------------------------------------------------- shared marks

def start(plt):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": INK2,
                         "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": AXIS})


def plain(ax, grid="y"):
    ax.set_facecolor(SURFACE)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)
    ax.grid(axis=grid, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def column(ax, i, totals, colour, ymax):
    """One agent's column at x = i: the mean of its runs' totals, a dot per run, and the mean printed above. Call it
    once the axes have their final limits (rounded_column sizes its corners from them)."""
    rounded_column(ax, i, mean(totals), 0.46, colour)
    step = min(0.11, 0.62 / max(1, len(totals) - 1))            # the dots stay inside their column's slot
    xs = [i + (k - (len(totals) - 1) / 2) * step for k in range(len(totals))]
    ax.scatter(xs, sorted(totals), s=34, color=INK, edgecolor=SURFACE, linewidth=1.3, zorder=5)
    ax.text(i, max(max(totals), mean(totals)) + ymax * 0.03, f"{mean(totals):.1f}", ha="center",
            va="bottom", fontsize=11, fontweight="bold", color=INK)


def save_pdf(fig, out, name):
    """The figure again as a PDF beside its PNG, for print. It carries no creation date, so drawing it again gives
    the same bytes."""
    fig.savefig(os.path.join(out, name), facecolor=SURFACE, metadata={"CreationDate": None})


def apart(ys, gap):
    """Heights for labels at the values ys: the same order, no two closer than gap, and a group that had to
    be pushed apart centred on its own values (as ladder_chart's end labels)."""
    order = sorted(range(len(ys)), key=lambda i: ys[i])
    placed = []
    for i in order:
        placed.append(ys[i] if not placed else max(ys[i], placed[-1] + gap))
    first = 0
    while first < len(placed):
        last = first
        while last + 1 < len(placed) and placed[last + 1] > ys[order[last + 1]] + 1e-9:
            last += 1
        shift = (placed[last] - ys[order[last]]) / 2
        if first:
            shift = min(shift, placed[first] - placed[first - 1] - gap)
        for k in range(first, last + 1):
            placed[k] -= shift
        first = last + 1
    out = [0.0] * len(ys)
    for k, i in enumerate(order):
        out[i] = placed[k]
    return out


# ------------------------------------------------------------------------- figure 1: the levels, step by step

def draw_levels(data, out):
    import matplotlib.pyplot as plt
    fig, (left, right) = plt.subplots(1, 2, figsize=(12.4, 5.5), dpi=170, sharey=True,
                                      gridspec_kw={"width_ratios": [len(FULL), len(FIRST)]})
    fig.patch.set_facecolor(SURFACE)
    fig.subplots_adjust(left=0.075, right=0.985, top=0.83, bottom=0.285, wspace=0.07)
    ymax = 46
    panels = ((left, FULL, LONG, "With the full budget: 100,000 actions a game"),
              (right, FIRST, SHORT, "In the first 5,000 actions of a game"))
    for ax, keys, budget, title in panels:
        plain(ax)
        ax.set_ylim(0, ymax)
        ax.set_xlim(-0.6, len(keys) - 0.4)
        ax.set_title(title, loc="left", fontsize=11, color=INK, pad=10)
    for ax, keys, budget, _ in panels:
        for i, key in enumerate(keys):
            column(ax, i, [levels(run, budget) for _, run in data[key][budget]], AGENTS[key][2], ymax)
        ax.set_xticks(range(len(keys)))
        ax.set_xticklabels([AGENTS[key][1] for key in keys], color=INK2, fontsize=9)
    left.set_ylabel("Levels completed in one seed\n(sum over the 25 games, which hold 183)")
    # under the full-budget columns: the totals the write-ups quote, over three seeds
    quoted = {"baseline": "54 in 3 seeds", "novelty": "79 in 3 seeds", "adopted": "112, and 101\nwhen run again",
              "glassbox": "110 in 3 seeds"}
    for i, key in enumerate(FULL):
        left.annotate(quoted[key], xy=(i, 0), xytext=(0, -40), textcoords="offset points", ha="center", va="top",
                      fontsize=8, color=MUTED, annotation_clip=False)
    fig.suptitle("Levels completed on the 25 public games: from the baseline to today", x=0.012, y=0.975,
                 ha="left", fontsize=13, fontweight="bold", color=INK)
    fig.text(0.012, 0.905, "Each step is added to the one on its left. A column is the mean over an agent's "
             "seeds; a dot is one seed (25 games), and a seed run twice is two dots.", ha="left", fontsize=9,
             color=INK2)
    fig.text(0.012, 0.012,
             "Adopted by a registered rule: the novelty label and the adopted Goose. The Glassbox guide passed its "
             "rule inside the noise (G4: 110 levels against 101 for the adopted Goose in the same sweep).\n"
             "SOT beat the adopted Goose in two registered tests: the final ladder (40 levels against 31 at seeds 21 "
             "and 22; the 5,000-action columns are that sweep) and its confirm (62 against 46, seeds 23 to 25).\n"
             "SOT is not adopted, nor are the two steps after it. In their own registered tests the planner's gain was "
             "on ft09 and lp85, the games it was built on, and the explorer alone stayed inside the noise.",
             ha="left", va="bottom", fontsize=8, color=MUTED, linespacing=1.5)
    fig.savefig(os.path.join(out, "impact_levels.png"), facecolor=SURFACE)
    save_pdf(fig, out, "impact_levels.pdf")
    plt.close(fig)


# ---------------------------------------------------------------- figure 2: levels against the actions spent

def curve(runs, end):
    """(actions, mean levels over the runs) on a log grid from 100 actions to the end."""
    ts = sorted({int(round(10 ** (2 + k / 250))) for k in range(751)} | {end})
    ts = [t for t in ts if t <= end]
    return ts, [mean(levels(run, t) for _, run in runs) for t in ts]


def draw_efficiency(data, out):
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(11.5, 5.7), dpi=170)
    fig.patch.set_facecolor(SURFACE)
    fig.subplots_adjust(left=0.07, right=0.945, top=0.82, bottom=0.205)
    plain(ax)
    ymax = 40
    ax.set_xscale("log")
    ax.set_xlim(100, LONG)
    ax.set_ylim(0, ymax)
    ax.axvline(SHORT, color=GRID, linewidth=0.8, zorder=1)
    ends = {}
    for key in FIRST:
        name, _, colour, _, _ = AGENTS[key]
        end = LONG if data[key][LONG] else SHORT
        ts, ys = curve(data[key][end], end)
        ax.plot(ts, ys, color=colour, linewidth=2, solid_capstyle="round", solid_joinstyle="round", label=name,
                zorder=4)
        ax.scatter([end], [ys[-1]], s=46, color=colour, edgecolor=SURFACE, linewidth=1.5, zorder=6, clip_on=False)
        ends[key] = (end, ys[-1])
    for end in (SHORT, LONG):               # a value at each line's end; the legend carries the names
        keys = [k for k in FIRST if ends[k][0] == end]
        heights = apart([ends[k][1] for k in keys], ymax * 0.05)
        for k, h in zip(keys, heights):             # a label that had to move keeps a leader in its line's colour
            moved = abs(h - ends[k][1]) > 1e-9
            ax.annotate(f"{ends[k][1]:.1f}", xy=(end, ends[k][1]), xytext=(end * (1.13 if moved else 1.085), h),
                        va="center", fontsize=9.5, fontweight="bold", color=INK, annotation_clip=False,
                        arrowprops=dict(arrowstyle="-", color=AGENTS[k][2], linewidth=1.4, shrinkA=1, shrinkB=0)
                        if moved else None)
    # the one reading the figure is for: how long the adopted Goose needs for the newest agent's levels
    target = ends["repairs"][1]
    ts, ys = curve(data["adopted"][LONG], LONG)
    reach = next(t for t, y in zip(ts, ys) if y >= target)
    ax.plot([SHORT * 1.5, reach], [target, target], color=INK2, linewidth=0.8, zorder=3)
    ax.scatter([reach], [target], s=30, facecolor=SURFACE, edgecolor=INK2, linewidth=1.2, zorder=7)
    ax.text(SHORT * 1.5, target + ymax * 0.022,
            f"the adopted Goose's mean reaches {target:.1f} levels\nafter about {round(reach, -3):,} actions",
            ha="left", va="bottom", fontsize=9, color=INK2, linespacing=1.35,
            bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1.5), zorder=3)
    ax.set_xticks([100, 1000, SHORT, 10_000, LONG])
    ax.set_xticklabels(["100", "1,000", "5,000", "10,000", "100,000"])
    ax.minorticks_off()
    ax.set_xlabel("Actions taken in a game (log scale)")
    ax.set_ylabel("Levels completed in one seed\n(sum over the 25 games)")
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper left", bbox_to_anchor=(0.012, 0.915), ncol=len(FIRST), frameon=False,
               fontsize=9, labelcolor=INK2, handlelength=1.6, columnspacing=1.6, borderaxespad=0)
    fig.suptitle("How soon the levels come: levels completed against actions spent", x=0.012, y=0.975, ha="left",
                 fontsize=13, fontweight="bold", color=INK)
    n = {k: len(data[k][ends[k][0]]) for k in FIRST}
    kp = mean(levels(run, SHORT, "ft09") + levels(run, SHORT, "lp85") for _, run in data["repairs"][SHORT])
    fig.text(0.012, 0.012,
             f"A line is the mean over an agent's runs of the 25 games ({', '.join(str(n[k]) for k in FIRST)} "
             "of them, in the legend's order).\nThe baseline and the adopted Goose were run to 100,000 actions, "
             "the three agents after them to 5,000 (the final ladder, seeds 21 and 22).\n"
             f"Of the last agent's {target:.1f} levels, {kp:.1f} are ft09 and lp85, the two games the planner was "
             "built on: a result at two seeds, not adopted.",
             ha="left", va="bottom", fontsize=8, color=MUTED, linespacing=1.5)
    fig.savefig(os.path.join(out, "impact_efficiency.png"), facecolor=SURFACE)
    save_pdf(fig, out, "impact_efficiency.pdf")
    plt.close(fig)
    return reach


# ----------------------------------------------------------------------------- figure 3: the levels, by game

def shade(value, top):
    """The blue for a cell's levels (None for no level), and the ink that reads on it."""
    if value <= 0:
        return EMPTY, MUTED
    k = min(len(BLUES) - 1, int(round(value / top * (len(BLUES) - 1))))
    return BLUES[k], ("#ffffff" if k >= 6 else INK)


def game_table(data):
    """The columns of the by-game figure, and its rows: per game the mean levels in each column, whether every
    run of the column won the game, and the games in the figure's order (tier by tier, most levels first)."""
    cols = [(key, LONG) for key in FULL] + [(key, SHORT) for key in FIRST]
    cell, won = {}, {}
    for key, budget in cols:
        runs = data[key][budget]
        for game in runs[0][1]:
            cell[game, key, budget] = mean(levels(run, budget, game) for _, run in runs)
            won[game, key, budget] = all(run[game][2] and run[game][1] <= budget for _, run in runs)
    order = []
    for tier, games in tiers.TIERS.items():
        ranked = sorted(games, key=lambda g: (-cell[g, "repairs", SHORT], -cell[g, "adopted", LONG], g))
        order.append((tier, ranked))
    return cols, cell, won, order


def draw_by_game(data, out):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    cols, cell, won, order = game_table(data)
    top = max(cell.values())
    xs = [j + (0.7 if budget == SHORT else 0) for j, (_, budget) in enumerate(cols)]       # a gap between the budgets
    rows, y = [], 0.0                                   # (y, label, values or None)
    for tier, games in order:
        for g in games:
            rows.append((y, g, tier))
            y += 1
        y += 0.45
    sums = [("The 10 dev and seen games", tiers.BUILD_FROM), ("The 15 held-out games", tiers.HELD_OUT),
            ("All 25 games", tiers.BUILD_FROM + tiers.HELD_OUT)]
    y += 0.25
    sum_rows = []
    for label, games in sums:
        sum_rows.append((y, label, games))
        y += 1
    height = y
    fig, ax = plt.subplots(figsize=(10.6, 11.3), dpi=170)
    fig.patch.set_facecolor(SURFACE)
    fig.subplots_adjust(left=0.215, right=0.985, top=0.925, bottom=0.07)
    ax.set_facecolor(SURFACE)
    ax.set_xlim(-0.05, xs[-1] + 1.05)
    ax.set_ylim(height, -3.6)                           # room above the first row for the heads of the columns
    ax.axis("off")
    pad = 0.04                                          # the gap between cells, in the surface's colour
    for y0, game, _ in rows:
        ax.text(-0.25, y0 + 0.5, game, ha="right", va="center", fontsize=9, color=INK2)
        for x, (key, budget) in zip(xs, cols):
            v = cell[game, key, budget]
            fill, ink = shade(v, top)
            ax.add_patch(Rectangle((x + pad, y0 + pad), 1 - 2 * pad, 1 - 2 * pad, facecolor=fill, linewidth=0))
            if v > 0:
                text = f"{v:.0f}" if abs(v - round(v)) < 0.05 else f"{v:.1f}"
                ax.text(x + 0.5, y0 + 0.5, text + (" ★" if won[game, key, budget] else ""), ha="center", va="center",
                        fontsize=8.5, color=ink)
    for tier, games in order:                           # the tier's name, beside its block
        ys = [y0 for y0, g, t in rows if t == tier]
        ax.text(-1.35, (ys[0] + ys[-1] + 1) / 2, TIER_NAMES[tier], ha="right", va="center", fontsize=9, color=INK,
                linespacing=1.35)
    ax.plot([-3.0, xs[-1] + 1], [sum_rows[0][0] - 0.12] * 2, color=AXIS, linewidth=0.8, clip_on=False)
    for y0, label, games in sum_rows:
        last = label.startswith("All")
        ax.text(-0.25, y0 + 0.5, label, ha="right", va="center", fontsize=9, color=INK,
                fontweight="bold" if last else "normal")
        for x, (key, budget) in zip(xs, cols):
            total = sum(cell[g, key, budget] for g in games)
            ax.text(x + 0.5, y0 + 0.5, f"{total:.1f}", ha="center", va="center", fontsize=9, color=INK,
                    fontweight="bold" if last else "normal")
    # the head of each column: its budget, its agent, the agent's colour
    for x, (key, budget) in zip(xs, cols):
        ax.text(x + 0.5, -0.62, AGENTS[key][1], ha="center", va="bottom", fontsize=8, color=INK2, linespacing=1.25)
        ax.add_patch(Rectangle((x + 0.2, -0.42), 0.6, 0.16, facecolor=AGENTS[key][2], linewidth=0, clip_on=False))
    for first, last, title in ((0, len(FULL) - 1, "Full budget: 100,000 actions a game"),
                               (len(FULL), len(cols) - 1, "The first 5,000 actions of a game")):
        ax.text(xs[first] + pad, -2.75, title, ha="left", va="bottom", fontsize=10, color=INK)
        ax.plot([xs[first] + pad, xs[last] + 1 - pad], [-2.62, -2.62], color=AXIS, linewidth=0.8, clip_on=False)
    fig.suptitle("Where the levels are: every game, every step", x=0.012, y=0.987, ha="left", fontsize=13,
                 fontweight="bold", color=INK)
    fig.text(0.012, 0.956, "Levels completed in one seed, the mean over an agent's seeds. A darker cell is more "
             "levels; an empty one is none.  ★ = every run won the game.", ha="left", fontsize=9, color=INK2)
    fig.text(0.012, 0.012,
             "Tiers as in tiers.py: Glassbox, the planner and the repairs were built and tuned on the ten dev and "
             "seen games only. Each step is added to the one on its left.\nHeld out: tiers.py's split, for the LLM "
             "work and the planner; 7 of the 15 (ar25 bp35 cn04 re86 sp80 su15 wa30) were in Goose's dev sweeps and "
             "screens.\nThe 5,000-action columns are one sweep, the final ladder (seeds 21 and 22).\nIn it the planner "
             "cleared levels only on ft09 and lp85, the explorer only on tu93, cd82 and m0r0, never a first level; "
             "every other level is Goose's.",
             ha="left", va="bottom", fontsize=8, color=MUTED, linespacing=1.5)
    fig.savefig(os.path.join(out, "impact_by_game.png"), facecolor=SURFACE)
    save_pdf(fig, out, "impact_by_game.pdf")
    plt.close(fig)


# -------------------------------------------------------- figure 4: the games the methods were built on, and the rest

def draw_tiers(data, out):
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 2, figsize=(12.4, 10.3), dpi=170, sharey=True,
                             gridspec_kw={"width_ratios": [len(FULL), len(FIRST)]})
    fig.patch.set_facecolor(SURFACE)
    fig.subplots_adjust(left=0.075, right=0.985, top=0.880, bottom=0.135, wspace=0.07, hspace=0.425)
    panels = ((0, FULL, LONG, "With the full budget: 100,000 actions a game"),
              (1, FIRST, SHORT, "In the first 5,000 actions of a game"))
    totals = {(games, key, budget): [levels_on(run, budget, games) for _, run in data[key][budget]]
              for games, _, _ in TIER_ROWS for _, keys, budget, _ in panels for key in keys}
    ymax = 1.18 * max(max(t) for t in totals.values())     # both rows on one scale: held out as flat as it is
    for (games, hold, title), row in zip(TIER_ROWS, axes):
        for c, keys, budget, head in panels:
            plain(row[c])
            row[c].set_ylim(0, ymax)
            row[c].set_xlim(-0.6, len(keys) - 0.4)
            row[c].set_title(head, loc="left", fontsize=10, color=INK2, pad=8)
        for c, keys, budget, _ in panels:
            for i, key in enumerate(keys):
                column(row[c], i, totals[games, key, budget], AGENTS[key][2], ymax)
            row[c].set_xticks(range(len(keys)))
            row[c].set_xticklabels([AGENTS[key][1] for key in keys], color=INK2, fontsize=9)
        row[0].set_ylabel(f"Levels completed in one seed\n(sum over the {len(games)} games, which hold {hold})")
        fig.text(0.012, row[0].get_position().y1 + 0.39 / fig.get_figheight(), title, ha="left", va="baseline",
                 fontsize=11.5, fontweight="bold", color=INK)
    fig.suptitle("Where the levels are: the games the methods were built on, and the 15 held out", x=0.012,
                 y=0.986, ha="left", fontsize=13, fontweight="bold", color=INK)
    fig.text(0.012, 0.948, "Each step is added to the one on its left. A column is the mean over an agent's runs of "
             "the levels summed over the row's games; a dot is one run (one seed). Both rows share one scale.",
             ha="left", fontsize=9, color=INK2)
    fig.text(0.012, 0.012,
             "The bottom row is held out from Glassbox and the planner only, not from Goose's steps: 7 of the 15 "
             "(ar25 bp35 cn04 re86 sp80 su15 wa30) were in Goose's\nSeptember dev sweeps and screens, the other 8 "
             "were read when its upgrades were designed, and SOT was chosen on all 25 games at seed 0.\nE21's author "
             "had run it on 5 of the 15. The 5,000-action columns are one sweep, the final ladder (seeds 21 and "
             "22).\nThe paired comparisons, with their intervals, are in docs/reports/report-notes.md, section 5.",
             ha="left", va="bottom", fontsize=8, color=MUTED, linespacing=1.5)
    fig.savefig(os.path.join(out, "impact_tiers.png"), facecolor=SURFACE)
    save_pdf(fig, out, "impact_tiers.pdf")
    plt.close(fig)


# ------------------------------------------------------------------------------------------------ the tables

def write_tables(data, out):
    marks = (1000, 2000, 5000, 10_000, 30_000, 100_000)
    with open(os.path.join(out, "impact_seed_totals.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["agent", "runs_read_at", "run"] + [f"levels_by_{t}" for t in marks])
        for key, (name, _, _, _, _) in AGENTS.items():
            for budget in (LONG, SHORT):
                for where, run in data[key][budget]:
                    w.writerow([name, budget, where] + [levels(run, t) if t <= budget else "" for t in marks])
    cols, cell, won, order = game_table(data)
    with open(os.path.join(out, "impact_by_game.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tier", "game"] + [f"{AGENTS[key][0]} @ {budget}" for key, budget in cols])
        for tier, games in order:
            for g in games:
                w.writerow([tier, g] + [f"{cell[g, key, budget]:.2f}" + ("*" if won[g, key, budget] else "")
                                        for key, budget in cols])
        w.writerow(["", "all 25"] + [f"{sum(cell[g, key, budget] for _, gs in order for g in gs):.2f}"
                                     for key, budget in cols])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="docs/reports", help="the folder the figures and tables are written to")
    a = ap.parse_args()
    os.chdir(ROOT)
    os.makedirs(a.out, exist_ok=True)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    start(plt)
    data = read_all()
    draw_levels(data, a.out)
    reach = draw_efficiency(data, a.out)
    draw_by_game(data, a.out)
    draw_tiers(data, a.out)
    write_tables(data, a.out)
    print(f"wrote impact_levels, impact_efficiency, impact_by_game and impact_tiers (each .png and .pdf) and two "
          f"tables to {a.out}/")
    for budget, keys in ((LONG, FULL), (SHORT, FIRST)):
        print(f"  by {budget:,} actions, levels a seed on 25 games:")
        for key in keys:
            totals = [levels(run, budget) for _, run in data[key][budget]]
            print(f"    {AGENTS[key][0]:<26} {mean(totals):5.1f}   {totals}")
    print(f"  the adopted Goose's mean reaches the last agent's levels at action {reach:,}")
    for budget, keys in ((LONG, FULL), (SHORT, FIRST)):
        print(f"  by {budget:,} actions, levels a seed on the 10 dev and seen games | on the 15 held-out games:")
        for key in keys:
            built, held = [[levels_on(run, budget, games) for _, run in data[key][budget]]
                           for games, _, _ in TIER_ROWS]
            print(f"    {AGENTS[key][0]:<26} {mean(built):5.1f}   {str(built):<28} | {mean(held):5.1f}   {held}")


if __name__ == "__main__":
    main()
