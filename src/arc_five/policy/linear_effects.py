"""Infer reversible binary pixel effects and test goals reachable by their combinations."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field

import numpy as np

from .exploration import Control, EffectExplorer
from .goose_adapter import GooseExplorer
from .proposals import Board, Proposal


def bitIx(msk: np.ndarray) -> int:
    return int.from_bytes(np.packbits(msk, bitorder="little").tobytes(), "little")


class BinaryBasis:
    """Row reduction with a record of the actions producing each pivot."""

    def __init__(self, cs: list[int]) -> None:
        self.rows = {}
        self.kernel = []
        for i, value in enumerate(cs):
            actions = 1 << i
            while value:
                pivot = value.bit_length() - 1
                if pivot not in self.rows:
                    self.rows[pivot] = value, actions
                    break
                alt, combo = self.rows[pivot]
                value, actions = value ^ alt, actions ^ combo
            if not value:
                self.kernel.append(actions)

    def fit(self, diff: int) -> int | None:
        actions = 0
        while diff:
            r = self.rows.get(diff.bit_length() - 1)
            if r is None:
                return None
            diff, actions = diff ^ r[0], actions ^ r[1]


        if len(self.kernel) <= 7:
            choices = [actions]
            for alt in self.kernel:
                choices.extend([cand ^ alt for cand in choices])
            return min(choices, key=int.bit_count)
        for alt in self.kernel:
            if (actions ^ alt).bit_count() < actions.bit_count():
                actions ^= alt
        return actions


@dataclass
class Observations:

    trials: int = 0
    counts: Counter = field(default_factory=Counter)
    before: dict = field(default_factory=dict)
    revCells: set = field(default_factory=set)

    def put(self, pair: tuple[int, int], msk: int, high: int) -> None:
        sig = pair, msk
        if len(self.counts) >= 6 and sig not in self.counts:
            return
        self.counts[sig] += 1
        if self.before.setdefault(sig, high) != high:
            self.revCells.add(sig)


class LinearEffects:
    def __init__(self, wins: Counter[str]) -> None:
        self.wins = wins
        self.bands = frozenset()
        self.controls: dict[Control, Observations] = {}
        self.rejected = set()
        self.offered = None

    def resetEp(self) -> None:
        self.offered = None

    def rec(
        self,
        pre: Board,
        after: Board | None,
        p: Proposal,
        outc: str,
        expl: EffectExplorer,
    ) -> None:
        bands = frozenset(expl.learned)
        if bands != self.bands:
            self.controls.clear()
            self.rejected.clear()
            self.offered = None
            self.bands = bands
        ctrl = expl.ctrl(p)
        if self.offered is not None:
            expCtrl, pair, active, goal, typ = self.offered
            if ctrl == expCtrl:
                if outc == "level_clear":
                    self.wins[typ] += 1
                elif after is not None and bitIx(after.grid == pair[1]) & active == goal:
                    self.rejected.add((pair, active, goal))
            self.offered = None
        if (
            after is None
            or pre.grid.shape != after.grid.shape
            or outc in {"loss", "level_clear"}
        ):
            return
        chg = expl.mask(pre.grid != after.grid)
        amount = np.count_nonzero(chg)
        stats = self.controls.get(ctrl)
        if stats is not None:
            stats.trials += 1
        if not 0 < amount <= chg.size // 3:
            return
        left, right = pre.grid[chg], after.grid[chg]
        low, high = sorted((int(left[0]), int(right[0])))
        if not np.all((np.minimum(left, right) == low) & (np.maximum(left, right) == high)):
            return
        if stats is None:
            if len(self.controls) >= 256:
                return
            stats = self.controls[ctrl] = Observations(trials=1)
        stats.put((low, high), bitIx(chg), bitIx(chg & (pre.grid == high)))

    def offer(
        self, brd: Board, rProps: list[Proposal], expl: EffectExplorer, left: int
    ) -> tuple[Proposal, str] | None:
        self.offered = None
        if len(self.controls) < 2:
            return None
        live = {expl.ctrl(p): p for p in rProps}
        keys = {p.move.action for p in rProps}
        bins = defaultdict(list)
        for c, stats in self.controls.items():
            if not stats.counts:
                continue
            (pair, msk), supp = stats.counts.most_common(1)[0]
            if supp < 0.8 * stats.trials:
                continue
            if c not in live and c[0] == "click":
                _, x, y = c
                if not (0 <= y < brd.grid.shape[0] and 0 <= x < brd.grid.shape[1]):
                    continue
                i = int(brd.owners[y, x])
                act = brd.first_click + i
                if i >= 0 and act in keys:
                    live[c] = GooseExplorer.pixProp(brd, act, (x, y))
            if c in live:
                ok = (pair, msk) in stats.revCells
                bins[pair].append((c, msk, supp, ok))
        top, check = None, None
        for pair, recs in bins.items():
            if len({r[1] for r in recs}) < 2:
                continue
            unique = {}
            for c, msk, supp, ok in recs:
                if ok:
                    if msk not in unique or supp > unique[msk][1]:
                        unique[msk] = (c, supp)
                elif supp <= 3 and (check is None or supp < check[0]):
                    check = supp, c
            if len(unique) < 2:
                continue
            cs = list(unique)
            active = 0
            for msk in cs:
                active |= msk
            if active & ~bitIx((brd.grid == pair[0]) | (brd.grid == pair[1])):
                continue
            now = active & bitIx(brd.grid == pair[1])
            basis = BinaryBasis(cs)
            for typ, goal in (("uniform low color", 0), ("uniform high color", active)):
                if goal == now or (pair, active, goal) in self.rejected:
                    continue
                plan = basis.fit(now ^ goal)
                if plan is None or plan.bit_count() > left:
                    continue
                fst = (plan & -plan).bit_length() - 1
                ctrl = unique[cs[fst]][0]
                merit = (self.wins[typ] == 0, plan.bit_count())
                if top is None or merit < top[0]:
                    top = merit, ctrl, pair, active, goal, typ, plan.bit_count()
        if top is not None:
            _, ctrl, pair, active, goal, typ, length = top
            if length == 1:
                self.offered = ctrl, pair, active, goal, typ
            return live[ctrl], "linear plan"
        if check:
            _, c = check
            return live[c], "effect check"
        return None
