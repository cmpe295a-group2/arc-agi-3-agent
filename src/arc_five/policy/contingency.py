"""Test local action effects against alternative actions in the same visual context."""

from __future__ import annotations

import logging
from collections import Counter, deque
from dataclasses import dataclass, field

import numpy as np

from .proposals import Board, Move, Proposal

logger = logging.getLogger(__name__)


def tileId(mat: np.ndarray) -> tuple[bytes, ...]:
    h, w = mat.shape
    dy, dx = (h + 7) // 8, (w + 7) // 8
    padded = np.pad(mat, ((0, -h % dy), (0, -w % dx)), mode="edge")
    rs, cs = padded.shape
    blks = padded.reshape(rs // dy, dy, cs // dx, dx).transpose(0, 2, 1, 3)
    return tuple(blk.tobytes() for blk in blks.reshape(-1, dy * dx))


def gest(brd: Board, mv: Move) -> tuple:
    if mv.point is None:
        return ("key", brd.state.get_action_obj(mv.action).value)
    x, y = mv.point
    h, w = brd.grid.shape
    return "click", 4 * x // w, 4 * y // h, int(brd.grid[y, x])


@dataclass
class Outcomes:
    pooled: Counter = field(default_factory=Counter)
    byGest: dict = field(default_factory=dict)

    def put(self, ctrl, nextSt):
        self.pooled[nextSt] += 1
        if ctrl not in self.byGest:
            self.byGest[ctrl] = Counter()
        self.byGest[ctrl][nextSt] += 1

    def guesses(self, pre, legal):
        if len(self.pooled) < 2 or len(self.byGest) < 2:
            return
        allTr = self.pooled.total()
        for ctrl, cnts in self.byGest.items():
            if ctrl not in legal:
                continue
            after, hits = max(cnts.items(), key=lambda ent: ent[1])
            tries = cnts.total()
            alt = allTr - tries
            if after == pre or hits < 2 or alt < 2 or 4 * hits < 3 * tries:
                continue
            contrast = hits / tries - (self.pooled[after] - hits) / alt
            if contrast >= 0.5:
                yield ctrl, after, contrast


class ContingencySearch:
    """One level of empirical one-step predictions, checked only against paid game moves."""

    def __init__(self):
        self.steps = 0
        self.shape = None
        self.ctxs = {}
        self.controlled = set()
        self.hist = deque(maxlen=96)
        self.pend = None

    def rec(self, pre: Board, after: Board | None, prop: Proposal, *, guid=None):
        pend, self.pend = self.pend, None
        self.steps += 1
        if after is None or pre.grid.shape != after.grid.shape:
            return
        if self.shape != pre.grid.shape:
            self.shape = pre.grid.shape
            self.ctxs.clear()
            self.controlled.clear()
            self.hist.clear()
            pend = None
        beg, end = tileId(pre.grid), tileId(after.grid)
        if pend is not None and prop.move == pend[0]:
            exp = pend[1]
            hits = sum(end[i] == guess for i, guess in exp.items())
            logger.info(
                "[%s] Contingency check regions=%d correct=%d",
                guid or "",
                len(exp),
                hits,
            )
        ctrl = gest(pre, prop.move)
        for i, (old, new) in enumerate(zip(beg, end, strict=True)):
            k = i, old
            if k not in self.ctxs:
                if len(self.ctxs) >= 4096:
                    del self.ctxs[next(iter(self.ctxs))]
                self.ctxs[k] = Outcomes()
            loc = self.ctxs[k]
            loc.put(ctrl, new)
            if i not in self.controlled and any(loc.guesses(old, loc.byGest)):
                self.controlled.add(i)
        if not self.hist or self.hist[-1] != beg:
            self.hist.append(beg)
        self.hist.append(end)

    def offer(self, brd: Board, rProps: list[Proposal]):
        self.pend = None
        if self.steps < 24 or self.steps % 16 >= 4 or self.shape != brd.grid.shape:
            return None
        legal = {}
        for prop in rProps:
            legal.setdefault(gest(brd, prop.move), prop)
        beg = tileId(brd.grid)
        fxs = {}
        for i, value in enumerate(beg):
            loc = self.ctxs.get((i, value))
            if loc is None:
                continue
            for ctrl, nextSt, conf in loc.guesses(value, legal):
                fxs.setdefault(ctrl, {})[i] = nextSt, conf
        if not fxs:
            return None
        idxs = sorted(self.controlled)
        visits = Counter(tuple(frm[i] for i in idxs) for frm in self.hist)
        present = visits[tuple(beg[i] for i in idxs)]
        top = None
        for ctrl, diffs in fxs.items():
            proj = tuple(diffs[i][0] if i in diffs else beg[i] for i in idxs)
            past = visits[proj]
            if past and past >= present:
                continue
            margin = sum(c for _, c in diffs.values()) / len(diffs)
            rank = -past, margin, len(diffs)
            if top is None or rank > top[0]:
                top = rank, legal[ctrl], {i: value for i, (value, _) in diffs.items()}
        if top is None:
            return None
        _, prop, diffs = top
        self.pend = prop.move, diffs
        return prop
