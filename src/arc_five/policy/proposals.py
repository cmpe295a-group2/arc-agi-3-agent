from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from hashlib import blake2s
from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from third_party.blind_squirrel import State

menuCap = 6


@dataclass(frozen=True)
class Move:
    action: int
    point: tuple[int, int] | None = None


@dataclass(frozen=True)
class Proposal:
    move: Move
    group: tuple
    conditions: tuple[str, ...]
    role: str
    anchor: int | None = None


@dataclass(frozen=True)
class ObjectShape:
    color: int
    shape: str
    center: tuple[int, int]
    edge: tuple[int, int]


class Board:
    """Frame-local geometry. A click always belongs to the object under its pixel."""

    def __init__(self, st: State):
        self.state = st
        self.first_click = st.first_click
        self.grid = np.asarray(st.frame, dtype=np.uint8)
        self.owners = np.full(self.grid.shape, -1, dtype=int)
        self.objects: list[ObjectShape] = []
        for idx, comp in enumerate(st.object_data):
            rs, cs = comp["slice"]
            msk = comp["mask"]
            self.owners[rs, cs][msk] = idx
            ys, xs = np.nonzero(msk)
            xs += cs.start
            ys += rs.start
            closest = np.argmin((xs - comp["x_centroid"]) ** 2 + (ys - comp["y_centroid"]) ** 2)
            ctr = int(xs[closest]), int(ys[closest])
            far = np.argmax((xs - ctr[0]) ** 2 + (ys - ctr[1]) ** 2)
            edge = int(xs[far]), int(ys[far])
            h, w = msk.shape
            dgst = blake2s(np.packbits(msk).tobytes(), digest_size=4).hexdigest()
            shp = f"{w}x{h}/{dgst}"
            self.objects.append(ObjectShape(int(comp["colour"]), shp, ctr, edge))
        self.contacts: set[tuple[int, int]] = set()
        for left, right in (
            (self.owners[:, :-1], self.owners[:, 1:]),
            (self.owners[:-1, :], self.owners[1:, :]),
        ):
            chg = (left != right) & (left >= 0) & (right >= 0)
            pairs = np.stack((left[chg], right[chg]), axis=1)
            self.contacts.update(map(tuple, np.unique(np.sort(pairs, axis=1), axis=0).tolist()))

    def props(self, avail: Iterable[int]) -> list[Proposal]:
        actions = set(avail)
        res = []
        for act in sorted(a for a in actions if a < self.first_click):
            name = self.state.get_action_obj(act).name
            res.append(Proposal(Move(act), (name,), (name,), "control"))
        seen = set()

        def put(idx: int, pt: tuple[int, int], tag: str, anc: int | None = None) -> None:
            act = self.first_click + idx
            if act not in actions or pt in seen:
                return
            seen.add(pt)
            obj = self.objects[idx]

            ref = self.objects[anc] if anc is not None else obj
            conditions = (f"{tag} color {ref.color}", f"{tag} shape {ref.shape}")
            res.append(
                Proposal(
                    Move(act, pt),
                    (tag, ref.color, ref.shape),
                    conditions,
                    tag,
                    anc,
                )
            )

        clickable = sorted(a - self.first_click for a in actions if a >= self.first_click)
        for idx in clickable:
            put(idx, self.objects[idx].center, "center")
        if not clickable:
            return res
        bg = max(clickable, key=lambda i: self.state.object_data[i]["area"])
        bigBg = self.state.object_data[bg]["area"] >= self.owners.size / 4
        h, w = self.owners.shape
        for idx in clickable:
            obj = self.objects[idx]
            if self.state.object_data[idx]["area"] >= 3:
                put(idx, obj.edge, "edge")
            if not bigBg or idx == bg:
                continue
            rs, cs = self.state.object_data[idx]["slice"]
            x, y = obj.center
            nbrs = ((cs.start - 1, y), (cs.stop, y), (x, rs.start - 1), (x, rs.stop))
            for px, py in nbrs:
                if (px, py) in seen or not (0 <= px < w and 0 <= py < h):
                    continue
                if self.owners[py, px] != bg:
                    continue
                if any(
                    0 <= nx < w and 0 <= ny < h and self.owners[ny, nx] == idx
                    for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1))
                ):
                    put(bg, (px, py), "adjacent", idx)
                    break
        return res


def mixMenu(
    rProps: list[Proposal], lim: int = menuCap, *, reserved: Iterable[Move] = ()
) -> list[Proposal]:
    """Keep the first-ranked move, both input modes, and distinct nominated experiments."""
    if not rProps or lim < 1:
        return []
    opts = [rProps[0]]
    fIsKey = rProps[0].move.point is None
    oKind = next((p for p in rProps if (p.move.point is None) != fIsKey), None)
    if lim > 1 and oKind is not None:
        opts.append(oKind)
    byMove = {p.move: p for p in rProps}
    pick = {p.move for p in opts}
    for mv in reserved:
        if len(opts) == lim:
            break
        if mv in byMove and mv not in pick:
            opts.append(byMove[mv])
            pick.add(mv)
    grps = {p.group for p in opts}
    for prop in rProps:
        if len(opts) >= lim:
            break
        if prop.group not in grps:
            grps.add(prop.group)
            opts.append(prop)
    if lim > 1 and len(opts) == 1 and len(rProps) > 1:
        opts.append(rProps[1])
    return opts
