"""Allocate paid exploration in blocks and give each search policy a chance to finish a sequence."""

from collections import Counter
from math import log, sqrt

from .exploration import EffectExplorer
from .goose_adapter import GooseExplorer
from .motor import Input, MotorSearch, pixAt


class OptionSchedule:
    arms = ("incumbent", "archive", "motor")
    openLen = 160
    blockLen = 48

    def __init__(self, sd: int) -> None:
        self.motor = MotorSearch(sd, "persistent")
        self.steps = 0
        self.blocks = Counter()
        self.samples = Counter()
        self.rwds = Counter()
        self.seen = set()
        self.arm = "incumbent"
        self.lastBlk = -1
        self.offered = None

    def resetEp(self) -> None:
        self.motor.resetEp()
        self.offered = None

    def pickArm(self) -> str:
        if self.steps < self.openLen:
            return "incumbent"
        blk = (self.steps - self.openLen) // self.blockLen
        if blk != self.lastBlk:
            self.lastBlk = blk
            free = [arm for arm in ("archive", "motor", "incumbent") if not self.blocks[arm]]
            if free:
                self.arm = free[0]
            else:
                tot = self.blocks.total()
                self.arm = max(
                    self.arms,
                    key=lambda arm: (
                        self.rwds[arm] / max(1, self.samples[arm])
                        + 0.55 * sqrt(log(1 + tot) / self.blocks[arm])
                    ),
                )
            self.blocks[self.arm] += 1
        return self.arm

    def motorOpt(self, brd, rProps):
        keys = {
            brd.state.get_action_obj(p.move.action).value: p
            for p in rProps
            if p.move.point is None
        }
        taps = {p.move.action for p in rProps if p.move.point is not None}
        legal = tuple(sorted((*keys, 6))) if taps else tuple(sorted(keys))
        if not legal:
            return None
        a = self.motor.pickMv(brd.grid, legal)
        if a.point is None:
            p = keys[a.key]
        else:
            x, y = a.point
            i = int(brd.owners[y, x])
            act = brd.first_click + i
            if i < 0 or act not in taps:
                self.motor.motor.clear()
                return None
            p = next((p for p in rProps if p.move.point == a.point), None)
            if p is None:
                p = GooseExplorer.pixProp(brd, act, a.point)
        return p

    def rec(self, pre, after, p, outc, expl: EffectExplorer):
        self.steps += 1
        act = (
            Input(6, p.move.point)
            if p.move.point is not None
            else Input(pre.state.get_action_obj(p.move.action).value)
        )
        credit = self.offered is not None and self.offered[1] == p.move
        if not credit or self.offered[0] != "motor":
            self.motor.motor.clear()
        dst = after.grid if after is not None else None
        evt = "clear" if outc == "level_clear" else "loss" if outc == "loss" else "play"
        self.motor.obs(pre.grid, act, dst, evt)
        beg = pixAt(expl.mask(pre.grid))
        self.seen.add(beg)
        rew = 0.0
        if dst is not None:
            end = pixAt(expl.mask(dst))
            rew = float(end not in self.seen) + 0.1 * (end != beg)
            self.seen.add(end)
        elif evt != "play":
            rew = 4.0 if evt == "clear" else -0.35
        if credit:
            arm = self.offered[0]
            self.samples[arm] += 1
            self.rwds[arm] += rew
        self.offered = None
