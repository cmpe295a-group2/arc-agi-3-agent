from __future__ import annotations

from collections import Counter, OrderedDict
from dataclasses import dataclass

from .proposals import Proposal


@dataclass(frozen=True)
class Prediction:
    response: float
    clear: float
    loss: float
    disagreement: float
    trials: float


class EvidenceBook:
    """Counts consequences of executed moves within a single game."""

    def __init__(self) -> None:
        self.counts: OrderedDict[tuple[int, str], Counter[str]] = OrderedDict()

    def rec(self, lvl: int, prop: Proposal, outc: str) -> None:
        for condition in prop.conditions:
            k = lvl, condition
            self.counts.setdefault(k, Counter())[outc] += 1
            self.counts.move_to_end(k)
        while len(self.counts) > 384:
            self.counts.popitem(last=False)

    def pred(self, lvl: int, prop: Proposal) -> Prediction:
        resps, clears, losses, tries = [], [], [], []
        for condition in prop.conditions:
            ev: Counter[str] = Counter()
            for age, wt in enumerate((1.0, 0.25, 0.125)):
                cnts = self.counts.get((lvl - age, condition))
                if cnts:
                    for outc, cnt in cnts.items():
                        ev[outc] += wt * cnt
            tot = ev.total()
            diffs = ev["changed"] + ev["moved"] + ev["level_clear"]
            resps.append((diffs + 1) / (tot + 2))
            clears.append(ev["level_clear"] / (tot + 2))
            losses.append(ev["loss"] / (tot + 2))
            tries.append(tot)
        return Prediction(
            sum(resps) / len(resps),
            max(clears),
            max(losses),
            max(resps) - min(resps),
            min(tries),
        )
