from dataclasses import dataclass

import numpy as np
from arcengine import ActionInput, GameAction, GameState
from third_party.blind_squirrel import intern_state

from .policy.adaptive import AdaptiveRouter


@dataclass
class Frame:
    frame: list
    score: int
    state: GameState
    aIn: ActionInput
    aActs: tuple
    guid: str
    fullRst: bool


class RoutedAgent:
    def __init__(self, sd, adv, *, enhanced):
        np.random.seed(sd % 2**32)
        self.rtr = AdaptiveRouter(sd, adv, enhanced=enhanced)
        self.states = {}
        self.curState = None
        self.route = None

    def obs(self, raw):
        frm = Frame(raw.frame, raw.levels_completed, raw.state, raw.action_input,
                      tuple(GameAction.from_id(int(getattr(cmd, "value", cmd))) for cmd in raw.available_actions),
                      raw.guid, raw.full_reset)
        if frm.state in (GameState.NOT_FINISHED, GameState.WIN):
            self.curState = intern_state(frm, self.states)
        self.frame = frm
        self.rtr.obs(self.curState, frm)

    def pick(self, avail, rem):
        idx = self.rtr.pickAct(self.curState, self.frame, rem)
        self.route = self.rtr.lastRt
        if idx is None:
            return ActionInput(id=GameAction.RESET)
        cmd = self.curState.get_action_obj(idx)
        if cmd not in avail:
            raise ValueError(f"Selected unavailable input {cmd.name}.")
        if cmd is not GameAction.ACTION6:
            return ActionInput(id=cmd)
        comp = self.curState.object_data[idx - self.curState.first_click]
        pos = np.random.choice(comp["area"])
        pt = self.rtr.cPos
        if pt is None:
            y, x = np.argwhere(comp["mask"])[pos]
            rs, cs = comp["slice"]
            pt = int(x) + cs.start, int(y) + rs.start
        x, y = pt
        return ActionInput(id=cmd, data=dict(x=x, y=y))
