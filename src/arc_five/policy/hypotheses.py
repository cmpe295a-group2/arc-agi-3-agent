"""Conditional predictions authored from two observed outcomes and tested on fresh views."""

import json
import logging
from collections import OrderedDict, deque
from dataclasses import dataclass, field
from hashlib import blake2s
from random import Random

import numpy as np

from .goose_adapter import GooseExplorer
from .q3xl_observation_lab import ObjectEvidence

logger = logging.getLogger(__name__)
fxMap = {
    "no_visible_change": "still",
    "counter_only": "still",
    "moved": "motion",
    "changed": "change",
    "level_clear": "clear",
    "loss": "loss",
}


def hypPrompt(ev):
    feats = list(ev["before"])
    fxs = sorted(ev["after"])
    ask = (
        "Infer one falsifiable rule for a grid game from two real observations of exactly "
        "the same input. Each before field contains its value in observation A, then B. "
        "After gives the observed effect in that order. nK counts pixels of color K. "
        "xK and yK locate their mean column and row in bins 0..7, or -1 if absent. "
        "hitK marks the clicked color and nearK counts its four neighbors of color K. "
        + (
        "Object changes are ordered A then B. Each region is [color,x,y,width,height,area]. "
        "same_shape links equal visible shapes. before and after denote ambiguous or unpaired regions. "
        "Use changes to distinguish effects on game objects from changes to background or counters. "
        if "object_changes_A_B" in ev else "")
        +         "Compose your own rule predicting the next effect of this same input on a new board. "
        "Choose a visible feature and an integer cut. Predict low if its value <= cut, "
        "high otherwise. Both observations must fit. Use feature skip to abstain. "
        "Output JSON with feature, cut, low and high.\n"
        + json.dumps(ev, separators=(",", ":"))
    )
    spec = {
        "type": "object",
        "properties": {
            "feature": {"type": "string", "enum": [*feats, "skip"]},
            "cut": {"type": "integer"},
            "low": {"type": "string", "enum": fxs},
            "high": {"type": "string", "enum": fxs},
        },
        "required": ["feature", "cut", "low", "high"],
        "additionalProperties": False,
    }
    return ask, spec


def phys(brd, prop):
    pt = prop.move.point
    return (
        (6, *pt)
        if pt is not None
        else (brd.state.get_action_obj(prop.move.action).value,)
    )


def obsData(brd, ctrl):
    mat = brd.grid
    h, w = mat.shape
    flat = mat.ravel()
    cnts = np.bincount(flat, minlength=16)
    xs = np.bincount(flat, weights=np.broadcast_to(np.arange(w), (h, w)).ravel(), minlength=16)
    ys = np.bincount(
        flat, weights=np.broadcast_to(np.arange(h)[:, None], (h, w)).ravel(), minlength=16
    )
    facts = {}
    for c, n in enumerate(cnts):
        facts[f"n{c}"] = int(n)
        facts[f"x{c}"] = min(7, int(8 * xs[c] / (n * w))) if n else -1
        facts[f"y{c}"] = min(7, int(8 * ys[c] / (n * h))) if n else -1
    if len(ctrl) == 3:
        _, x, y = ctrl
        nearby = [
            int(mat[b, a])
            for a, b in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            if 0 <= a < w and 0 <= b < h
        ]
        for c in range(len(cnts)):
            facts[f"hit{c}"] = int(mat[y, x] == c)
            facts[f"near{c}"] = nearby.count(c)
    dgst = blake2s(str((h, w)).encode() + flat.tobytes(), digest_size=12).hexdigest()
    return dgst, facts


def okProp(brd, ctrl, rProps):
    for opt in rProps:
        if phys(brd, opt) == ctrl:
            return opt
    if len(ctrl) == 3:
        _, x, y = ctrl
        h, w = brd.grid.shape
        if 0 <= x < w and 0 <= y < h:
            own = int(brd.owners[y, x])
            act = brd.first_click + own
            if own >= 0 and any(
                p.move.point is not None and p.move.action == act for p in rProps
            ):
                return GooseExplorer.pixProp(brd, act, (x, y))
    return None


@dataclass
class Example:
    view: str
    facts: dict
    effect: str


@dataclass(frozen=True)
class Law:
    control: tuple
    feature: str
    cut: int
    low: str
    high: str

    def lawPred(self, value):
        return self.low if value <= self.cut else self.high


@dataclass
class Trial:
    number: int
    law: Law
    seen: set
    sides: set = field(default_factory=set)
    checks: int = 0

    @property
    def ok(self):
        return len(self.sides) == 2


class HypothesisSearch:
    def __init__(self, adv, sd, trace=False, *, enhanced=False):
        self.adv = adv
        self.rng = Random(sd)
        self.trace = trace
        self.active = []
        self.serial = 0
        self.lab = ObjectEvidence() if enhanced else None
        self.newLvl()

    def newLvl(self):
        if self.lab is not None:
            self.lab.resetLvl()

        self.active = [Trial(t.number, t.law, set(t.seen)) for t in self.active if t.ok][-1:]
        self.exs = OrderedDict()
        self.pairs = deque(maxlen=8)
        self.asked = set()
        self.rejected = set()
        self.calls = self.nCall = self.nTest = self.uses = 0
        self.pend = None

    def emit(self, guid, lvl, evt, **info):
        if self.trace:
            data = {"level": lvl, "event": evt, **info}
            logger.info("[%s] Hypothesis %s", guid, json.dumps(data, separators=(",", ":")))

    def rec(self, brd, opt, res, guid, *, after=None):
        ctrl = phys(brd, opt)
        view, facts = obsData(brd, ctrl)
        fx = fxMap[res]
        lvl = brd.state.score + 1
        if self.pend is not None:
            tr, src, br, guess, mode = self.pend
            self.pend = None
            if src == view and ctrl == tr.law.control:
                hit = guess == fx
                hadSupport = tr.ok
                if hit:
                    tr.sides.add(br)
                else:
                    self.active.remove(tr)
                    self.rejected.add(tr.law)
                self.emit(
                    guid,
                    lvl,
                    "result",
                    rule=tr.number,
                    mode=mode,
                    view=view,
                    branch=br,
                    predicted=guess,
                    actual=fx,
                    hit=hit,
                    newly_supported=hit and tr.ok and not hadSupport,
                )
        if self.calls >= 2:
            return
        if self.lab is not None:
            self.lab.rec(ctrl, view, fx, brd, after, res)
        old = self.exs.setdefault(ctrl, {})
        for alt in old.values():
            if alt.effect != fx and alt.view != view:
                diff = {
                    k: [v, facts[k]] for k, v in alt.facts.items() if k in facts and facts[k] != v
                }
                if diff:
                    key = (ctrl, *sorted((alt.view, view)))
                    if key not in self.asked:
                        ev = {
                            "input": ctrl,
                            "before": diff,
                            "after": [alt.effect, fx],
                        }
                        self.pairs.append((key, (alt.view, view), ev))
        old[fx] = Example(view, facts, fx)
        self.exs.move_to_end(ctrl)
        if len(self.exs) > 256:
            self.exs.popitem(last=False)

    def prop(self, guid, lvl, used):
        if self.calls >= 2 or used < self.nCall:
            return
        while self.pairs:
            key, vws, ev = self.pairs.pop()
            if key not in self.asked:
                break
        else:
            return
        self.asked.add(key)
        self.calls += 1
        self.serial += 1
        self.nCall = used + 96
        baseEv = ev
        if self.lab is not None:
            ev = self.lab.ctx(key[0], vws, ev)
        tokUse = retry = None
        vals, fxs = ev["before"], ev["after"]
        if self.adv is None:
            feat = self.rng.choice(sorted(vals))
            a, b = vals[feat]
            low, high = fxs if a < b else reversed(fxs)
            ans = dict(feature=feat, cut=(a + b) // 2, low=low, high=high)
            evt = "code"
        elif self.lab is None:
            ans, evt = self.adv.mkHyp(ev)
            tokUse = getattr(self.adv, "lastUse", None)
        else:
            ans, evt, ev, tokUse, retry = self.lab.askFirst(
                self.adv, key[0], vws, baseEv, ev, first=self.calls == 1)
        stat = evt
        if ans is not None:
            stat = "invalid"
            if set(ans) == {"feature", "cut", "low", "high"}:
                feat, cut = ans["feature"], ans["cut"]
                if feat == "skip":
                    stat = "abstained"
                elif isinstance(feat, str) and feat in vals and type(cut) is int:
                    law = Law(key[0], feat, cut, ans["low"], ans["high"])
                    a, b = vals[feat]
                    if [law.lawPred(a), law.lawPred(b)] == fxs:
                        if law in self.rejected or any(t.law == law for t in self.active):
                            stat = "duplicate"
                        else:
                            self.active.append(Trial(self.serial, law, set(key[1:])))
                            stat = "accepted"
        self.emit(
            guid,
            lvl,
            "proposal",
            rule=self.serial,
            spent=used,
            status=stat,
            source="model" if self.adv else "code",
            model=getattr(self.adv, "model", None),
            usage=tokUse,
            **({"object_retry": retry} if retry else {}),
            evidence=ev,
            views=vws,
            answer=ans,
        )
    def sel(self, brd, rProps, default, used, stuck, guid):
        lvl = brd.state.score + 1
        self.prop(guid, lvl, used)
        if used < self.nTest:
            return None
        for tr in self.active:
            law = tr.law
            if not tr.ok and tr.checks >= 6:
                continue
            opt = okProp(brd, law.control, rProps)
            if opt is None:
                continue
            view, facts = obsData(brd, law.control)
            if view in tr.seen:
                continue
            value = facts[law.feature]
            br = "low" if value <= law.cut else "high"
            guess = law.lawPred(value)
            if tr.ok:
                if self.uses >= 4 or (
                    guess != "clear" and not (stuck and guess in {"change", "motion"})
                ):
                    continue
                mode = "use"
                self.uses += 1
            else:

                if br in tr.sides:
                    continue
                mode = "test"
                tr.checks += 1
            tr.seen.add(view)
            self.pend = tr, view, br, guess, mode
            self.nTest = used + (24 if mode == "use" else 8)
            self.emit(
                guid,
                lvl,
                "action",
                rule=tr.number,
                spent=used,
                mode=mode,
                view=view,
                value=value,
                branch=br,
                predicted=guess,
                changed=opt.move != default,
                control=law.control,
            )
            return opt, "hypothesis " + mode
        return None
