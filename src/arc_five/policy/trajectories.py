"""Ground the endings of successful trajectories in the currently visible scene."""

from __future__ import annotations

from collections import Counter, deque
from dataclasses import dataclass, field

from .navigation import Navigator
from .proposals import Board, Proposal


@dataclass(frozen=True)
class Gesture:
    role: str
    key: str = ""
    color: int = -1
    shape: str = ""


@dataclass(frozen=True)
class Step:
    gesture: Gesture
    region: tuple[int, int]
    cues: frozenset[tuple]
    effect: str


type Routine = tuple[Step, ...]
stepLens = (1, 2, 4, 8, 12)


@dataclass
class Demonstrations:
    successes: Counter[Routine] = field(default_factory=Counter)
    nonwins: Counter[tuple[Gesture, ...]] = field(default_factory=Counter)


def toStep(brd: Board, p: Proposal, nav: Navigator, fx: str = "") -> Step | None:
    h, w = brd.grid.shape
    if p.move.point is None:
        tok = Gesture("key", key=p.conditions[0])
        objs = nav.uniqObjs(brd)
        mot = nav.mvModel(set(range(brd.first_click)), objs, stableTies=True)
        if mot is None:
            return Step(tok, (0, 0), frozenset(), fx)
        _, actor, vecs = mot
        x, y = objs[actor].center
        cues = {("actor", actor[0])}
        dx, dy = vecs.get(p.move.action, (0, 0))
        if (dx or dy) and 0 <= x + dx < w and 0 <= y + dy < h:
            cues.add(("ahead", int(brd.grid[y + dy, x + dx])))
        for sig, obj in objs.items():
            if sig == actor:
                continue
            vx, vy = obj.center[0] - x, obj.center[1] - y
            if max(abs(vx), abs(vy)) <= max(h, w) // 4 and (vx == 0 or vy == 0):
                cues.add(("aligned", sig[0], (vx > 0) - (vx < 0), (vy > 0) - (vy < 0)))
        return Step(tok, (0, 0), frozenset(cues), fx)
    if p.role == "pixel":
        return None
    idx = p.anchor if p.anchor is not None else p.move.action - brd.first_click
    obj = brd.objects[idx]
    tok = Gesture(p.role, color=obj.color, shape=obj.shape)
    x, y = obj.center
    cues = {
        ("touch", brd.objects[b if a == idx else a].color)
        for a, b in brd.contacts
        if a == idx or b == idx
    }
    return Step(tok, (4 * x // w, 4 * y // h), frozenset(cues), fx)


class TrajectoryReplay:
    def __init__(self, lib: Demonstrations) -> None:
        self.lib = lib
        self.tried = Counter()
        self.steps = 0
        self.nStart = 0
        self.resetEp()

    def resetEp(self) -> None:
        self.hist: list[tuple[bytes, Step]] = []
        self.active: tuple[Routine, int] | None = None
        self.offered = None

    def rec(
        self, brd: Board, p: Proposal, outc: str, lay: bytes, nav: Navigator
    ) -> None:
        self.steps += 1
        if self.offered is not None:
            mv, routine, idx = self.offered
            self.active = None
            if p.move == mv:
                if idx == 0:
                    self.tried[routine] += 1
                if idx + 1 < len(routine) and outc == routine[idx].effect:
                    self.active = routine, idx + 1
                else:
                    self.nStart = self.steps + 8
            self.offered = None
        step = toStep(brd, p, nav, outc)
        if step is None or outc == "loss":
            self.hist.clear()
            return

        for idx in range(len(self.hist) - 1, -1, -1):
            if self.hist[idx][0] == lay:
                del self.hist[idx:]
                break
        self.hist.append((lay, step))
        self.hist = self.hist[-max(stepLens) :]
        for n in stepLens:
            if n > len(self.hist):
                break
            suffix = tuple(s for _, s in self.hist[-n:])
            k = tuple(s.gesture for s in suffix)
            if outc == "level_clear":
                self.lib.successes[suffix] += 1
            elif len(self.lib.nonwins) < 8192 or k in self.lib.nonwins:
                self.lib.nonwins[k] += 1

    def offer(
        self,
        brd: Board,
        rProps: list[Proposal],
        nav: Navigator,
        left: int,
    ) -> Proposal | None:
        self.offered = None
        if not self.lib.successes or (self.active is None and self.steps < self.nStart):
            return None
        cands = []
        if self.active is not None:
            routine, idx = self.active
            cands.append((routine, idx))
        else:
            cands.extend(
                (routine, 0)
                for routine, _ in self.lib.successes.most_common(64)
                if self.tried[routine] < 2
                and len(routine) <= left
            )
        descs = {}
        bestSc = float("-inf")
        top = None
        for routine, idx in cands:
            exp = routine[idx]
            for p in rProps:
                if p.role == "pixel" or (p.move.point is None) != (exp.gesture.role == "key"):
                    continue
                if p.role != "control" and p.role != exp.gesture.role:
                    continue
                if p.move not in descs:
                    descs[p.move] = toStep(brd, p, nav)
                got = descs[p.move]
                if got is None or got.gesture != exp.gesture:
                    continue
                common = exp.cues & got.cues
                if exp.cues and not common:
                    continue
                if exp.gesture.role == "key" and not common and len(routine) == 1:
                    continue
                ev = len(common) / max(1, len(exp.cues | got.cues))
                delta = sum(abs(a - b) for a, b in zip(exp.region, got.region, strict=True))
                k = tuple(s.gesture for s in routine)
                wins = self.lib.successes[routine]
                reliability = wins / (1 + wins + self.lib.nonwins[k])
                sc = ev + reliability + 0.04 * min(len(routine), 8) - 0.07 * delta
                if sc > bestSc:
                    bestSc, top = sc, (p, routine, idx)
        if top is None:
            self.active = None
            return None
        p, routine, idx = top
        self.offered = p.move, routine, idx
        return p
