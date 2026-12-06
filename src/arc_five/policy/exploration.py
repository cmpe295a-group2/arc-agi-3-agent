from __future__ import annotations

from collections import Counter, defaultdict, deque
from dataclasses import dataclass, field
from hashlib import blake2s
from typing import TYPE_CHECKING

import numpy as np

from .proposals import Board, Proposal

if TYPE_CHECKING:
    from third_party.blind_squirrel import State

type Control = tuple[int] | tuple[str, int, int]


@dataclass
class BandEvidence:
    positions: set[int] = field(default_factory=set)
    controls: set[tuple] = field(default_factory=set)
    count: int = 0


class EffectExplorer:
    """Level-local exploration statistics. Exact state/coordinate edges remain authoritative."""

    def __init__(self) -> None:
        self.inHist: deque[tuple[str, str]] = deque(maxlen=64)
        self.bands: dict[tuple[int, int, int], BandEvidence] = defaultdict(BandEvidence)
        self.learned: set[tuple[int, int, int]] = set()
        self.layoutHits: Counter = Counter()
        self.moves: Counter = Counter()
        self.outcomes: dict[tuple, Counter] = defaultdict(Counter)
        self.following: dict[tuple, bytes] = {}
        self.responsive: Counter = Counter()
        self.steps = 0

    @staticmethod
    def ctrl(prop: Proposal) -> Control:
        if prop.move.point is None:
            return (prop.move.action,)
        return ("click", *prop.move.point)

    def mask(self, mat: np.ndarray) -> np.ndarray:
        if not self.learned:
            return mat
        res = mat.copy()
        for axis, lo, hi in self.learned:
            if axis == 0:
                res[lo : hi + 1, :] = 0
            else:
                res[:, lo : hi + 1] = 0
        return res

    def layKey(self, mat: np.ndarray) -> bytes:
        dgst = blake2s(digest_size=12)
        dgst.update(repr(mat.shape).encode())
        dgst.update(self.mask(mat).tobytes())
        return dgst.digest()

    def _addBand(self, diff: np.ndarray, prop: Proposal) -> None:
        ys, xs = np.nonzero(diff)
        if len(xs) == 0 or len(xs) > max(4, diff.size // 64):
            return
        for axis, positions, along in ((0, ys, xs), (1, xs, ys)):
            lo, hi = int(positions.min()), int(positions.max())
            sz = diff.shape[axis]
            if hi - lo + 1 > max(1, sz // 16) or min(lo, sz - hi - 1) >= max(1, sz // 8):
                continue
            pt = prop.move.point
            if pt is not None and lo - 1 <= pt[1 - axis] <= hi + 1:
                continue
            band = axis, lo, hi
            if band in self.learned:
                continue
            ev = self.bands[band]
            ev.count += 1
            ev.positions.add(int(along.min()))
            ev.controls.add(self.ctrl(prop))
            if ev.count >= 4 and len(ev.positions) >= 3 and len(ev.controls) >= 2:
                self.learned.add(band)

                self.layoutHits.clear()
                self.moves.clear()
                self.following.clear()
                self.inHist.clear()

    def rec(self, pre: State, prop: Proposal, after: State | None, outc: str) -> str:
        src = np.asarray(pre.frame, dtype=np.uint8)
        if outc not in {"level_clear", "loss"} and after is not None:
            tgt = np.asarray(after.frame, dtype=np.uint8)
            if tgt.shape == src.shape:
                diff = src != tgt
                self._addBand(diff, prop)
                if diff.any() and not self.mask(diff).any():
                    outc = "counter_only"
        k = self.layKey(src)
        control = self.ctrl(prop)
        self.steps += 1
        self.layoutHits[k] += 1
        self.moves[k, control] += 1
        self.outcomes[control][outc] += 1
        if after is not None and outc not in {"level_clear", "loss"}:
            self.following[k, control] = self.layKey(np.asarray(after.frame, dtype=np.uint8))
        pt = prop.move.point
        typ = "click" if pt is not None else "key"
        res = outc
        if outc in {"moved", "changed"}:
            tKey = self.following.get((k, control))
            res = "new_layout" if tKey is not None and not self.layoutHits[tKey] else "change"
        self.inHist.append((typ, res))
        if pt is not None and outc in {"changed", "moved", "level_clear"}:
            self.responsive[pt] += 1
        return outc

    def inEv(self) -> dict[str, Counter]:
        res = {"click": Counter(), "key": Counter()}
        for typ, outc in self.inHist:
            res[typ][outc] += 1
        return res

    def wantTap(self) -> bool:
        ev = self.inEv()
        vals = {}
        for typ, cnts in ev.items():
            useful = cnts["new_layout"] + cnts["level_clear"] + 0.25 * cnts["change"]
            vals[typ] = (useful + 1) / (cnts.total() + 2)
        share = vals["click"] / (vals["click"] + vals["key"])
        share = min(0.875, max(0.125, share))
        recent = list(self.inHist)[-16:]
        return sum(typ == "click" for typ, _ in recent) + 0.5 < share * (len(recent) + 1)

    def rate(
        self, brd: Board, layout: bytes, prop: Proposal, ruleVal: float, tie: float
    ) -> tuple:
        control = self.ctrl(prop)
        cnts = self.outcomes.get(control, {})
        tot = sum(cnts.values())
        useful = cnts.get("changed", 0) + cnts.get("moved", 0)
        clear = cnts.get("level_clear", 0)
        loss = cnts.get("loss", 0)
        pt = prop.move.point
        if pt is None:
            prior = 0.60
        else:
            obj = brd.state.object_data[prop.move.action - brd.first_click]
            sizeFrac = obj["area"] / brd.owners.size


            prior = {"center": 0.80, "edge": 0.30, "adjacent": 0.22, "pixel": 0.50}[prop.role]
            if sizeFrac >= 0.20:
                prior *= 0.45
        resp = (useful + 2 * prior) / (tot + 2)
        hereTr = self.moves[layout, control]
        nov = 1 / (1 + tot) ** 0.5
        value = resp + 0.35 * nov + 0.55 * ruleVal + (3 * clear - 3 * loss) / (tot + 2)
        if pt is None:
            return hereTr, -value, tie

        if self.responsive and self.steps % 5:
            x, y = pt
            dist = min(abs(x - px) + abs(y - py) for px, py in self.responsive)
            rad = max(1, min(brd.grid.shape) / 8)
            value += 0.4 / (1 + dist / rad)
            value += (useful + clear - cnts.get("no_visible_change", 0)) / (tot + 2)
        dst = self.following.get((layout, control))
        if dst is not None:
            value -= 0.5 if dst == layout else 0.1 * min(5, self.layoutHits[dst])
        value -= min(3, hereTr) * 0.6
        if self.steps % 5 == 0:
            return hereTr, -value, tie
        return 0, -value, tie
