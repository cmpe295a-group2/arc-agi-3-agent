import json
import logging
from collections import Counter, defaultdict

from .observations import scene
from .options import OptionSchedule


logger = logging.getLogger(__name__)


class ReviewedSchedule(OptionSchedule):
    armDesc = {
        "incumbent": "Use the observation-based experiment planner.",
        "archive": "Return to a reachable state observed in this level and explore an untried input there.",
        "motor": "Test short sequences of the same legal physical input.",
    }

    def __init__(self, sd, adv, trace):
        super().__init__(sd)
        self.adv = adv
        self.trace = trace
        self.reviewed = False
        self.effects = defaultdict(Counter)

    def rec(self, pre, after, prop, outc, expl):
        if self.offered is not None and self.offered[1] == prop.move:
            self.effects[self.offered[0]][outc] += 1
        super().rec(pre, after, prop, outc, expl)

    def pickRev(self, brd, recent, left, stall, guid):
        pBlock = self.lastBlk
        default = self.pickArm()
        if (self.reviewed or self.adv is None or not stall or left < self.blockLen
                or self.lastBlk < len(self.arms) or self.lastBlk == pBlock):
            return default
        alts = [arm for arm in self.arms if arm != default and self.samples[arm] >= 8]
        if not alts or self.samples[default] < 8:
            return default
        self.reviewed = True
        choices = {chr(65 + i): arm for i, arm in enumerate(alts)}
        choices["X"] = default
        opts = {label: self.armDesc[arm] for label, arm in choices.items()}
        opts["X"] = "Keep the current controller. " + opts["X"]
        allRes = {
            label: {"paid_moves": self.samples[arm], "effects": dict(self.effects[arm])}
            for label, arm in choices.items()
        }
        lvl = brd.state.score + 1
        st = {"level": lvl, "actions_left": left, "block_actions": self.blockLen,
                 "map": scene(brd.grid), "recent": [evt.pack() for evt in recent],
                 "controller_results_this_level": allRes}
        label, stat = self.adv.sel(st, opts)
        pick = choices.get(label, default)
        if pick != default:
            self.blocks[default] -= 1
            self.blocks[pick] += 1
            self.arm = pick
        if self.trace:
            evt = {"level": lvl, "spent": self.steps, "block": self.lastBlk, "size": self.blockLen,
                     "default": default, "chosen": pick, "choice": label, "choices": choices,
                     "status": stat, "observed": allRes}
            logger.info("[%s] Portfolio review %s", guid, json.dumps(evt, separators=(",", ":")))
        return pick
