"""Short, falsifiable experiments over observed controls, objects and level completions."""

from __future__ import annotations

from collections import Counter, deque
from dataclasses import dataclass, field

import numpy as np

from .exploration import EffectExplorer
from .navigation import Navigator
from .proposals import Board, Move, Proposal

type Signature = tuple[int, str]
type Gesture = tuple[str, int, str]


def gest(brd: Board, prop: Proposal) -> Gesture | None:
    if prop.move.point is None:
        return ("key", prop.move.action, "")
    if prop.role == "pixel":
        return None
    idx = (
        prop.anchor if prop.anchor is not None else prop.move.action - brd.first_click
    )
    obj = brd.objects[idx]
    return prop.role, obj.color, obj.shape


def isMark(brd: Board, idx: int) -> bool:
    if idx < 0:
        return False
    msk = brd.state.object_data[idx]["mask"]
    h, w = brd.grid.shape
    return msk.shape[0] <= h / 2 and msk.shape[1] <= w / 2 and msk.size <= h * w / 8


@dataclass
class ClearMemory:

    contacts: Counter[tuple[Signature, Signature]] = field(default_factory=Counter)
    endings: Counter[tuple[Gesture, Gesture]] = field(default_factory=Counter)


@dataclass(frozen=True)
class Experiment:
    family: str
    proposal: Proposal
    target: tuple | None = None


class InteractionPlanner:
    def __init__(self, carry: ClearMemory):
        self.carry = carry
        self.tested = Counter()
        self.contacts = Counter()
        self.xferTries = 0
        self.resetEp()

    def resetEp(self) -> None:
        self.pend: tuple[bytes, Experiment] | None = None
        self.lastGest: Gesture | None = None
        self.lastMotion: tuple[int, int, int] | None = None
        self.lastKey: Move | None = None
        self.streak = 0
        self.farDiff: np.ndarray | None = None

    def stash(self, lay: bytes, test: Experiment) -> None:
        self.pend = lay, test

    def obs(
        self,
        pre: Board,
        prop: Proposal,
        outc: str,
        mvs: tuple,
        chg: np.ndarray | None,
        nav: Navigator,
    ) -> None:
        vis = outc in {"changed", "moved"}
        clear = outc == "level_clear"
        if self.pend is not None:
            lay, tr = self.pend
            if prop.move == tr.proposal.move:
                self.tested[lay, EffectExplorer.ctrl(prop), tr.family] += 1
                if tr.target is not None:
                    self.contacts[tr.target] += 1
                if tr.family == "clear sequence":
                    self.xferTries += 1
            self.pend = None

        cur = gest(pre, prop)
        if clear:
            if (
                cur
                and self.lastGest
                and (cur[0] != "key" or self.lastGest[0] != "key")
            ):
                self.carry.endings[self.lastGest, cur] += 1
            self._addTouch(pre, prop.move, nav)
        self.lastGest = cur if vis else None
        self.farDiff = None

        if (vis and prop.move.point is not None and chg is not None
                and 0 < np.count_nonzero(chg) <= chg.size // 4):
            self.farDiff = chg.copy()
            x, y = prop.move.point
            rad = max(2, min(chg.shape) // 16)
            self.farDiff[
                max(0, y - rad) : y + rad + 1, max(0, x - rad) : x + rad + 1
            ] = False
        k = prop.move if vis and prop.move.point is None and mvs else None
        mot = next(((c, x1 - x0, y1 - y0) for c, x0, y0, x1, y1 in mvs), None) if k else None
        self.streak = (
            self.streak + 1 if k and k == self.lastKey and mot == self.lastMotion else 1
        )
        self.lastKey, self.lastMotion = k, mot

    def _addTouch(self, brd: Board, mv: Move, nav: Navigator) -> None:
        if mv.point is not None:
            return
        objs = nav.uniqObjs(brd)
        mdl = nav.mvModel(set(range(brd.first_click)), objs, stableTies=True)
        if mdl is None:
            return
        _, actor, vecs = mdl
        if mv.action not in vecs:
            return
        x, y = objs[actor].center
        dx, dy = vecs[mv.action]
        x, y = x + dx, y + dy
        h, w = brd.grid.shape
        if 0 <= x < w and 0 <= y < h:
            idx = int(brd.owners[y, x])
            if isMark(brd, idx):
                obj = brd.objects[idx]
                tgt = obj.color, obj.shape
                if tgt != actor and obj.color not in nav.floors[actor]:
                    self.carry.contacts[actor, tgt] += 1

    def _touch(
        self, brd: Board, nav: Navigator, props: dict[Move, Proposal], left: int
    ) -> Experiment | None:
        keys = {m.action for m in props if m.point is None}
        if len(keys) < 2:
            return None
        objs = nav.uniqObjs(brd)
        mdl = nav.mvModel(keys, objs, stableTies=True)
        if mdl is None:
            return None
        _, actor, vecs = mdl
        beg = objs[actor].center
        h, w = brd.grid.shape
        seen = {beg}
        q = deque([(beg, None, 0)])
        top = None
        while q and len(seen) <= 384:
            (x, y), fst, d = q.popleft()
            if d >= min(18, left):
                continue
            for k, (dx, dy) in vecs.items():
                tx, ty = x + dx, y + dy
                if not (0 <= tx < w and 0 <= ty < h) or (tx, ty) in seen:
                    continue
                if nav.blocked[actor, (x, y), k]:
                    continue
                act = k if fst is None else fst
                idx = int(brd.owners[ty, tx])
                clr = int(brd.grid[ty, tx])
                ownBody = idx >= 0 and brd.objects[idx] == objs[actor]
                traversed = nav.visits[actor, (tx, ty)]
                if ownBody or clr in nav.floors[actor] or traversed:
                    seen.add((tx, ty))
                    q.append(((tx, ty), act, d + 1))
                elif isMark(brd, idx):
                    obj = brd.objects[idx]
                    sig = obj.color, obj.shape
                    if sig == actor:
                        continue
                    tgt = actor, sig, obj.center
                    if self.contacts[tgt] >= 2:
                        continue
                    known = self.carry.contacts[actor, sig]
                    merit = (-bool(known), self.contacts[tgt], d, ty, tx, act)
                    if top is None or merit < top[0]:
                        top = merit, tgt, act, d + 1
        if top is None:
            return None
        _, tgt, k, dist = top
        return Experiment("object contact", props[Move(k)], tgt if dist == 1 else None)

    def getTests(
        self,
        brd: Board,
        rProps: list[Proposal],
        expl: EffectExplorer,
        lay: bytes,
        nav: Navigator,
        left: int,
    ) -> list[Experiment]:
        opts = []
        byMove = {p.move: p for p in rProps}
        if self.lastGest and self.xferTries < 4:
            for (fst, snd), _ in self.carry.endings.most_common():
                if fst != self.lastGest:
                    continue
                match = next(
                    (
                        p
                        for p in rProps
                        if gest(brd, p) == snd
                        and not expl.moves[lay, expl.ctrl(p)]
                    ),
                    None,
                )
                if match:
                    opts.append(Experiment("clear sequence", match))
                    break
        touch = self._touch(brd, nav, byMove, left)
        if touch is not None:
            opts.append(touch)
        if self.farDiff is not None and self.farDiff.shape == brd.grid.shape:
            chg = self.farDiff
            reactive = set(int(i) for i in np.unique(brd.owners[chg]) if i >= 0)
            p = next(
                (
                    p
                    for p in rProps
                    if p.role == "center"
                    and p.move.action - brd.first_click in reactive
                    and isMark(brd, p.move.action - brd.first_click)
                    and not expl.moves[lay, expl.ctrl(p)]
                ),
                None,
            )
            if p is not None:
                opts.append(Experiment("response click", p))
        if self.lastKey in byMove and self.lastMotion is not None and self.streak < 4:
            p = byMove[self.lastKey]
            if not expl.moves[lay, expl.ctrl(p)]:
                opts.append(Experiment("repeat motion", p))
        return [
            t for t in opts if not self.tested[lay, expl.ctrl(t.proposal), t.family]
        ]
