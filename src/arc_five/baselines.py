from collections import deque
from hashlib import blake2b
from random import Random

import numpy as np
from arcengine import ActionInput


def frmKey(frm):
    dgst = blake2b(digest_size=16)
    for lyr in frm.frame:
        pix = np.ascontiguousarray(lyr)
        dgst.update(str(pix.shape).encode("ascii"))
        dgst.update(pix.dtype.str.encode("ascii"))
        dgst.update(memoryview(pix).cast("B"))
    return dgst.digest()


class RandomAgent:
    def __init__(self, sd):
        self.rng = Random(sd)

    def mkInput(self, cmd):
        data = {}
        if cmd.is_complex():
            data = {"x": self.rng.randint(0, 63), "y": self.rng.randint(0, 63)}
        return ActionInput(id=cmd, data=data)

    def pick(self, avail, _left):
        return self.mkInput(self.rng.choice(avail))

    def obs(self, _obs):
        pass


class ExploreAgent(RandomAgent):
    def __init__(self, sd):
        super().__init__(sd)
        self.state = None
        self.avail = {}
        self.trans = {}

    def obs(self, frm):
        nKey = frmKey(frm)
        if self.state is not None:
            self.trans.setdefault(self.state, {})[frm.action_input.id] = nKey
        self.state = nKey

    def todo(self, st, avail):
        used = self.trans.get(st, {})
        return [cmd for cmd in avail if cmd not in used]

    def frontAct(self):
        q = deque([(self.state, None)])
        seen = {self.state}
        while q:
            st, fAct = q.popleft()
            if fAct is not None and self.todo(st, self.avail.get(st, ())):
                return fAct
            for cmd, nextSt in self.trans.get(st, {}).items():
                if nextSt not in seen:
                    seen.add(nextSt)
                    q.append((nextSt, fAct if fAct is not None else cmd))
        return None

    def pick(self, avail, rem):
        self.avail[self.state] = tuple(avail)
        untried = self.todo(self.state, avail)
        if untried:
            return super().pick(untried, rem)
        fAct = self.frontAct()
        if fAct in avail:
            return self.mkInput(fAct)
        return super().pick(avail, rem)
