"""Test whether an apparently quiet input changes the effect of the next input."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from math import isqrt

from .exploration import Control, EffectExplorer
from .interactions import Experiment
from .proposals import Board, Proposal


@dataclass
class PairContext:
    visits: int = 0
    single: dict[Control, Counter] = field(default_factory=lambda: defaultdict(Counter))
    pairs: dict[tuple[Control, Control], Counter] = field(
        default_factory=lambda: defaultdict(Counter)
    )

    def prio(self, fst, snd):
        seen = self.pairs.get((fst, snd), {})
        tries = sum(seen.values())
        tot = self.single.get(snd, {})
        hits = seen.get("change", 0) + seen.get("clear", 0)
        oHits = tot.get("change", 0) + tot.get("clear", 0) - hits
        oTrials = sum(tot.values()) - tries
        base = (oHits + 1) / (oTrials + 2)

        if tries and (not hits or tries >= 3 or hits / tries - base < 0.25):
            return None
        return int(tries > 0), 1 - base, int(fst != snd)


class PairedProbeSearch:
    def __init__(self):
        self.ctxs: dict[bytes, PairContext] = {}
        self.bands = frozenset()
        self.steps = 0
        self.resetEp()

    def resetEp(self):
        self.lastQuiet = None
        self.pPlan = None
        self.follow = None

    def rec(
        self,
        pre: Board,
        after: Board | None,
        prop: Proposal,
        outc: str,
        expl: EffectExplorer,
    ):
        bands = frozenset(expl.learned)
        if self.bands != bands:
            self.ctxs.clear()
            self.resetEp()
            self.bands = bands
        self.steps += 1
        src = expl.layKey(pre.grid)
        ctrl = expl.ctrl(prop)
        if outc == "level_clear":
            evt = "clear"
        elif after is None or outc == "loss":
            evt = "loss"
        else:
            evt = "same" if src == expl.layKey(after.grid) else "change"
        if src not in self.ctxs:
            self.ctxs[src] = PairContext()
        ctx = self.ctxs[src]
        ctx.visits += 1
        ctx.single[ctrl][evt] += 1
        if self.lastQuiet is not None and self.lastQuiet[0] == src:
            ctx.pairs[self.lastQuiet[1], ctrl][evt] += 1
        self.follow = None
        if evt == "same" and self.pPlan is not None and self.pPlan[:2] == (src, ctrl):
            self.follow = src, self.pPlan[2]
        self.pPlan = None
        self.lastQuiet = (src, ctrl) if evt == "same" else None

    @staticmethod
    def opts(brd, rProps, cap):
        mix, rest, grps = {}, {}, set()
        h, w = brd.grid.shape
        for p in rProps:
            ctrl = EffectExplorer.ctrl(p)
            if ctrl in mix or ctrl in rest:
                continue
            grp = ctrl
            if p.move.point is not None:
                x, y = p.move.point
                grp = "click", int(brd.grid[y, x]), 4 * x // w, 4 * y // h
            if grp in grps:
                rest[ctrl] = p
            else:
                mix[ctrl] = p
                grps.add(grp)
        return dict(list((mix | rest).items())[:cap])

    def offer(self, brd: Board, rProps: list[Proposal], lay: bytes, left: int):
        self.pPlan = None
        if self.follow is not None and self.follow[0] == lay and left >= 1:
            match = next((p for p in rProps if EffectExplorer.ctrl(p) == self.follow[1]), None)
            if match is not None:
                return Experiment("pair probe", match)
        ctx = self.ctxs.get(lay)
        if ctx is None or ctx.visits < 4 or self.steps < 24 or self.steps % 24 >= 4 or left < 1:
            return None
        opts = self.opts(brd, rProps, min(14, 4 + isqrt(ctx.visits)))
        prev = self.lastQuiet[1] if self.lastQuiet and self.lastQuiet[0] == lay else None
        firsts = list(opts)
        if prev is not None and prev not in opts:
            firsts.append(prev)
        top = None
        for fst in firsts:
            hist = ctx.single.get(fst, {})
            if not hist.get("same") or 2 * hist["same"] < sum(hist.values()):
                continue
            ready = fst == prev
            if not ready and left < 2:
                continue
            for snd in opts:
                priority = ctx.prio(fst, snd)
                if priority is None:
                    continue
                rank = priority, ready
                if top is None or rank > top[0]:
                    top = rank, fst, snd, ready
        if top is None:
            return None
        _, fst, snd, ready = top
        if ready:
            return Experiment("pair probe", opts[snd])
        self.pPlan = lay, fst, snd
        return Experiment("pair setup", opts[fst])
