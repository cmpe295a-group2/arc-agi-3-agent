from third_party.stochastic_goose import ResponseSampler

from .exploration import EffectExplorer
from .proposals import Board, Move, Proposal


class GooseExplorer(ResponseSampler):
    @staticmethod
    def pixProp(brd: Board, act: int, pt: tuple[int, int]) -> Proposal:
        obj = brd.objects[act - brd.first_click]
        return Proposal(
            Move(act, pt), ("pixel", obj.color, obj.shape),
            (f"pixel color {obj.color}", f"pixel shape {obj.shape}"), "pixel",
        )

    def rec(self, brd: Board, lay: bytes, prop: Proposal, outc: str) -> None:
        mv = prop.move
        chg = outc in {"changed", "moved", "level_clear"}
        self.observe(brd, lay, mv.action, mv.point, EffectExplorer.ctrl(prop), chg)

    def recall(self, brd: Board, lay: bytes, avail: tuple[int, ...],
                   seen: set[Move]) -> list[Proposal]:
        return [
            self.pixProp(brd, act, pt)
            for act, pt in self.remembered_clicks(brd, lay, avail)
            if Move(act, pt) not in seen
        ]

    def draw(self, brd: Board, lay: bytes, avail: tuple[int, ...],
               byMove: dict[Move, Proposal]) -> Proposal:
        act, pt = self.choose(brd, lay, avail)
        mv = Move(act, pt)
        if pt is None:
            return byMove[mv]
        return byMove.get(mv) or self.pixProp(brd, act, pt)
