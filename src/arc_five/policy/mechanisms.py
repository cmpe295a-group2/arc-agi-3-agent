"""Compare predictions from observed object, control and sequence features within a level."""

from collections import Counter, defaultdict
from itertools import combinations

import numpy as np

from .proposals import Proposal


class MechanismMemory:
    def __init__(self) -> None:
        self.effects: dict[str, Counter[str]] = defaultdict(Counter)
        self.prev = "start"
        self.steps = 0

    @staticmethod
    def ctrl(prop: Proposal) -> str:
        return prop.role if prop.move.point is not None else prop.conditions[0]

    def conds(self, prop: Proposal) -> tuple[str, ...]:
        control = self.ctrl(prop)
        seq = f"{self.prev} then {control}"
        return tuple(dict.fromkeys((*prop.conditions, control, seq)))

    def rec(self, prop: Proposal, outc: str, chg: np.ndarray | None) -> None:
        pt = prop.move.point
        evt = outc
        if chg is not None and pt is not None and outc in {"changed", "moved"}:
            ys, xs = np.nonzero(chg)
            if len(xs):
                x, y = pt
                near = np.maximum(abs(xs - x), abs(ys - y)) <= 1
                if near.all():
                    evt = "at or beside click"
                elif near.any():
                    evt = "near and away from click"
                else:
                    evt = "away from click"
        for feat in self.conds(prop):
            self.effects[feat][evt] += 1
        self.prev = self.ctrl(prop)
        self.steps += 1
    def prop(self, opts, tries):
        def rateIt(prop):
            ev = [self.effects[feat] for feat in self.conds(prop)
                        if feat in self.effects]
            disagree = 0.0
            for a, b in combinations(ev, 2):
                na, nb = a.total(), b.total()
                dist = sum(abs(a[k] / na - b[k] / nb) for k in a.keys() | b.keys()) / 2
                n = min(na, nb)
                disagree = max(disagree, dist * n / (n + 2))
            return disagree / (1 + tries.get(prop.move, 0))

        return max(opts, key=rateIt)
