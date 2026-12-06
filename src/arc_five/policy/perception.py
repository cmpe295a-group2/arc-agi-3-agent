from __future__ import annotations

from collections import Counter

import numpy as np

from .exploration import EffectExplorer
from .goose_adapter import GooseExplorer
from .proposals import Board, Proposal


class AnimationCues:
    def __init__(self) -> None:
        self.tried = Counter()
        self.resetEp()

    def resetEp(self) -> None:
        self.points: list[tuple[int, int, int]] = []
        self.offered = None

    def obs(
        self, pre: Board, post: Board | None, p: Proposal, frms, expl: EffectExplorer
    ) -> None:
        if self.offered is not None:
            src, pt = self.offered
            if p.move.point == pt:
                self.tried[src, pt] += 1
        self.resetEp()
        if post is None or len(frms) < 2 or pre.grid.shape != post.grid.shape:
            return
        tempMask = np.zeros(pre.grid.shape, dtype=bool)
        for mid in frms[:-1]:
            lyr = np.asarray(mid)
            if lyr.shape == pre.grid.shape:
                tempMask |= (lyr != pre.grid) & (lyr != post.grid)
        tempMask = expl.mask(tempMask)
        if p.move.point is not None:
            x, y = p.move.point
            rad = max(2, min(tempMask.shape) // 16)
            tempMask[max(0, y - rad) : y + rad + 1, max(0, x - rad) : x + rad + 1] = (
                False
            )
        ys, xs = np.nonzero(tempMask)
        if not 0 < len(xs) <= tempMask.size // 4:
            return
        ids, cnts = np.unique(post.owners[ys, xs], return_counts=True)
        hits = []
        for i, cnt in zip(ids.tolist(), cnts.tolist(), strict=True):
            if i >= 0 and post.state.object_data[i]["area"] <= tempMask.size // 4:
                hits.append((cnt, *post.objects[i].center))
        if not hits:

            x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
            if (x1 - x0 + 1) * (y1 - y0 + 1) <= tempMask.size // 8:
                loc = int(np.argmin(abs(xs - xs.mean()) + abs(ys - ys.mean())))
                hits.append((len(xs), int(xs[loc]), int(ys[loc])))
        self.points = sorted(hits, reverse=True)[:4]

    def offer(
        self, brd: Board, rProps: list[Proposal], expl: EffectExplorer, lay: bytes
    ):
        self.offered = None
        byPos = {p.move.point: p for p in rProps if p.move.point is not None}
        avail = {p.move.action for p in byPos.values()}
        for _, x, y in self.points:
            if self.tried[lay, (x, y)] or expl.moves[lay, ("click", x, y)]:
                continue
            idx = int(brd.owners[y, x])
            act = brd.first_click + idx
            if idx < 0 or act not in avail:
                continue
            p = byPos.get((x, y)) or GooseExplorer.pixProp(brd, act, (x, y))
            self.offered = lay, (x, y)
            return p
        return None
