from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from heapq import nsmallest
from typing import TYPE_CHECKING, Any

import numpy as np

if TYPE_CHECKING:
    from third_party.blind_squirrel import State

@dataclass(frozen=True)
class ObservedEffect:
    action: str
    effect: str
    outcome: str
    click: tuple[int, int] | None = None
    color: int | None = None
    maybeMoves: tuple[tuple[int, int, int, int, int], ...] = ()

    def pack(self) -> dict[str, Any]:
        data = {"action": self.action, "outcome": self.outcome, "effect": self.effect}
        if self.click is not None:
            data.update(xy=self.click, color=self.color)
        if self.maybeMoves:
            data["possible_moves"] = self.maybeMoves
        return data


def _shapePos(
    st: State,
) -> dict[tuple[int, int, int, int], dict[tuple[int, int], np.ndarray]]:
    shapes: dict[tuple[int, int, int, int], dict[tuple[int, int], np.ndarray]] = defaultdict(dict)
    for comp in st.object_data:
        rs, cs = comp["slice"]
        msk = comp["mask"]
        shp = comp["colour"], int(comp["area"]), *msk.shape
        shapes[shp][cs.start, rs.start] = msk
    return shapes


def guessMvs(pre: State, post: State) -> tuple[tuple[int, int, int, int, int], ...]:
    old, new = _shapePos(pre), _shapePos(post)
    mvs = []
    for shp in old.keys() & new.keys():
        prev, cur = old[shp], new[shp]
        departed, arrived = prev.keys() - cur.keys(), cur.keys() - prev.keys()
        if len(departed) != 1 or len(arrived) != 1:
            continue
        beg, end = departed.pop(), arrived.pop()
        if np.array_equal(prev[beg], cur[end]):
            clr, a, _, _ = shp
            mvs.append((-a, clr, *beg, *end))
    return tuple((clr, x0, y0, x1, y1) for _, clr, x0, y0, x1, y1 in nsmallest(2, mvs))


def diffText(pre: tuple[tuple[int, ...], ...], post: tuple[tuple[int, ...], ...]) -> str:
    if len(pre) != len(post) or len(pre[0]) != len(post[0]):
        return f"grid resized to {len(post[0])}x{len(post)}"

    chg = [
        (x, y, old, new)
        for y, (pRow, nRow) in enumerate(zip(pre, post, strict=True))
        if pRow != nRow
        for x, (old, new) in enumerate(zip(pRow, nRow, strict=True))
        if old != new
    ]
    if not chg:
        return "no visible change"

    xs, ys, pColors, nColors = zip(*chg, strict=True)
    diffs = Counter(zip(pColors, nColors, strict=True))
    clrs = ", ".join(f"{old}>{new} x{cnt}" for (old, new), cnt in diffs.most_common(3))
    lims = f"({min(xs)},{min(ys)}) to ({max(xs)},{max(ys)})"
    return f"{len(chg)} cells changed in {lims} [{clrs}]"
