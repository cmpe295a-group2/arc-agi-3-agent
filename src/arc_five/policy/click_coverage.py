"""Explore under-sampled screen regions using only clicks actually made in this level."""

import random
from collections import Counter
from math import sqrt

from .goose_adapter import GooseExplorer
from .proposals import Board, Proposal


class ClickCoverage:
    scales = (2, 4, 8)

    def __init__(self, sd: int):
        self.rng = random.Random(sd)
        self.visits = Counter()
        self.onLayout = Counter()
        self.changed = Counter()
        self.responsive = []

    @staticmethod
    def zone(shp, pt, scale):
        h, w = shp
        x, y = pt
        return scale, scale * x // w, scale * y // h

    def rec(self, pre: Board, after: Board | None, prop: Proposal, lay: bytes):
        pt = prop.move.point
        if pt is None:
            return
        x, y = pt
        shp = pre.grid.shape
        self.onLayout[lay, pt] += 1
        locDiff = (
            after is not None
            and after.grid.shape == shp
            and (after.grid[y, x] != pre.grid[y, x])
        )
        for scale in self.scales:
            region = self.zone(shp, pt, scale)
            self.visits[region] += 1
            self.changed[region] += int(locDiff)
        if locDiff and pt not in self.responsive:
            self.responsive.append(pt)

    def offer(self, brd: Board, rProps, lay: bytes, avail, goose: GooseExplorer, steps):

        if steps < 32 or steps % 16 not in (8, 9):
            return None
        legal = set(avail)
        vis = [p for p in rProps if p.move.point is not None and p.move.action in legal]
        if not vis:
            return None
        h, w = brd.grid.shape
        cands = {p.move.point: p for p in self.rng.sample(vis, min(12, len(vis)))}
        points = [(self.rng.randrange(w), self.rng.randrange(h)) for _ in range(16)]
        if self.responsive:
            x, y = self.rng.choice(self.responsive)
            for rad in (1, max(1, min(h, w) // 8)):
                points.extend(
                    (x + dx, y + dy)
                    for dx, dy in ((rad, 0), (-rad, 0), (0, rad), (0, -rad))
                )
        for x, y in points:
            if not (0 <= x < w and 0 <= y < h) or (x, y) in cands:
                continue
            own = int(brd.owners[y, x])
            act = brd.first_click + own
            if own >= 0 and act in legal:
                cands[x, y] = goose.pixProp(brd, act, (x, y))

        def rateIt(p):
            pt = p.move.point
            regs = [self.zone((h, w), pt, scale) for scale in self.scales]
            coverage = sum(1 / sqrt(1 + self.visits[r]) for r in regs) / len(regs)
            r = regs[1]
            locResp = (1 + self.changed[r]) / (2 + self.visits[r])
            resp = goose.probability(brd, lay, p.move.action)
            return (
                -self.onLayout[lay, pt],
                coverage + 0.35 * resp + 0.15 * locResp,
                self.rng.random(),
            )

        return max(cands.values(), key=rateIt)
