"""Explore an observed transition graph using physically executable actions."""

from __future__ import annotations

from collections import Counter, deque
from dataclasses import dataclass, field
from math import sqrt

from .exploration import Control, EffectExplorer
from .proposals import Board, Proposal


@dataclass
class Place:
    visits: int = 0
    novelty: float = 0

    menu: dict[Control, float] = field(default_factory=dict)
    outcomes: dict[Control, set[bytes | None]] = field(default_factory=dict)


class ReachabilityArchive:
    def __init__(self) -> None:
        self.places: dict[bytes, Place] = {}
        self.facts = Counter()
        self.uses = Counter()
        self.changed = Counter()
        self.bands = frozenset()

    def _sync(self, expl: EffectExplorer) -> None:
        bands = frozenset(expl.learned)
        if bands != self.bands:
            self.places.clear()
            self.facts.clear()
            self.bands = bands

    def _mkPlace(self, lay: bytes, brd: Board) -> Place:
        if lay in self.places:
            return self.places[lay]
        h, w = brd.grid.shape
        facts = set()
        pop = Counter(obj.color for obj in brd.objects)
        for obj, part in zip(brd.objects, brd.state.object_data, strict=True):
            if part["area"] > h * w // 4 or pop[obj.color] > 20:
                continue
            x, y = obj.center
            facts.add((obj.color, obj.shape, 6 * x // w, 6 * y // h))
            facts.add((obj.color, min(pop[obj.color], 8)))
        rarity = sorted((1 / sqrt(1 + self.facts[f]) for f in facts), reverse=True)[:4]
        self.facts.update(facts)
        place = Place(novelty=sum(rarity) / max(1, len(rarity)))
        self.places[lay] = place
        return place

    def rec(
        self,
        pre: Board,
        after: Board | None,
        prop: Proposal,
        outc: str,
        expl: EffectExplorer,
    ) -> None:
        self._sync(expl)
        src = expl.layKey(pre.grid)
        place = self._mkPlace(src, pre)
        ctrl = expl.ctrl(prop)
        nextSt = None
        if after is not None and outc not in {"loss", "level_clear"}:
            nextSt = expl.layKey(after.grid)
            self._mkPlace(nextSt, after)
        place.outcomes.setdefault(ctrl, set()).add(nextSt)
        place.visits += 1
        self.uses[ctrl] += 1
        if outc == "level_clear" or (nextSt is not None and nextSt != src):
            self.changed[ctrl] += 1

    def _mkMenu(self, place: Place, rProps: list[Proposal], expl: EffectExplorer) -> None:


        w = min(40, 5 + int(2 * sqrt(place.visits + 1)))
        ctrs = []
        alt = []
        grps = set()
        for p in rProps:
            c = expl.ctrl(p)
            if p.move.point is None:
                place.menu[c] = 0.85
            elif p.role == "center" and p.group not in grps:
                ctrs.append((p, c))
                grps.add(p.group)
            else:
                alt.append((p, c))
        cands = [*ctrs, *alt]
        for rank, (p, c) in enumerate(cands[:w]):
            prior = 0.85 if p.role == "center" else 0.45
            place.menu[c] = max(place.menu.get(c, 0), prior / (1 + 0.035 * rank))

    def offer(
        self, brd: Board, rProps: list[Proposal], expl: EffectExplorer, left: int
    ) -> Proposal | None:
        self._sync(expl)
        lay = expl.layKey(brd.grid)
        here = self._mkPlace(lay, brd)
        self._mkMenu(here, rProps, expl)
        live = {expl.ctrl(p): p for p in rProps}
        q = deque([(lay, None, 0)])
        seen = {lay}
        bestSc = float("-inf")
        top = None
        while q:
            k, fst, d = q.popleft()
            place = self.places[k]
            for c, prior in place.menu.items():
                init = fst or c
                if c in place.outcomes or init not in live:
                    continue
                fx = (1 + self.changed[c]) / (2 + self.uses[c])
                sc = (
                    prior
                    + 1.1 * fx
                    + 0.4 / sqrt(1 + self.uses[c])
                    + 0.35 * place.novelty
                    + 0.2 / sqrt(1 + place.visits)
                    - 0.14 * d
                )
                if sc > bestSc:
                    bestSc, top = sc, init
            if d >= min(18, left - 1) or len(seen) >= 256:
                continue
            for c, targets in place.outcomes.items():
                if len(targets) != 1 or (fst is None and c not in live):
                    continue
                tgt = next(iter(targets))
                if tgt is not None and tgt not in seen:
                    seen.add(tgt)
                    q.append((tgt, fst or c, d + 1))
        return live.get(top)
