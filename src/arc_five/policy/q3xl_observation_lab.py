from collections import Counter, OrderedDict, deque

import numpy as np


def objDiff(pre, after, ctrl, lim=4):
    if after is None:
        return {}
    if pre.grid.shape != after.grid.shape:
        return {"size_changed": list(after.grid.shape[::-1])}
    ys, xs = np.nonzero(pre.grid != after.grid)
    if not len(xs):
        return {"pixels": 0}

    old = Counter(map(int, pre.owners[ys, xs]))
    new = Counter(map(int, after.owners[ys, xs]))
    old.pop(-1, None)
    new.pop(-1, None)

    def ident(brd, i):
        obj = brd.objects[i]
        part = brd.state.object_data[i]
        rs, cs = part["slice"]
        return [obj.color, cs.start, rs.start, cs.stop - cs.start,
                rs.stop - rs.start, int(part["area"])]

    prev = {i: ident(pre, i) for i in old}
    cur = {i: ident(after, i) for i in new}
    added, gone, edits = set(new), set(old), []

    def link(keyA, keyB, typ):
        a, b = prev[keyA], cur[keyB]
        gone.remove(keyA)
        added.remove(keyB)
        edits.append([typ, a, b])

    def pairUniq(first, snd, k, typ):
        pKeys = Counter(k(pre, i) for i in first)
        nKeys = Counter(k(after, i) for i in snd)
        byKey = {k(after, i): i for i in sorted(snd)}
        for i in sorted(first):
            ident = k(pre, i)
            if pKeys[ident] == nKeys[ident] == 1:
                link(i, byKey[ident], typ)

    def maskSig(brd, i):
        obj = brd.objects[i]
        comp = brd.state.object_data[i]
        return obj.color, obj.shape, comp["mask"].tobytes()

    pairUniq(gone, added, maskSig, "same_shape")
    edits.extend(["before", prev[i]] for i in sorted(gone))
    edits.extend(["after", cur[i]] for i in sorted(added))

    def prio(edit):
        boxes = edit[1:]
        touched = len(ctrl) == 3 and any(
            x <= ctrl[1] < x + w and y <= ctrl[2] < y + h
            for _, x, y, w, h, _ in boxes
        )
        return not touched, edit[0] != "same_shape", min(box[-1] for box in boxes), edit

    clrs = Counter(zip(map(int, pre.grid[ys, xs]), map(int, after.grid[ys, xs])))
    summ = {"pixels": int(len(xs)), "box": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
               "colors": [[a, b, n] for (a, b), n in clrs.most_common(3)], "objects": sorted(edits, key=prio)[:lim]}
    if len(edits) > lim:
        summ["more_regions"] = len(edits) - lim
    return summ


def goodDiff(change, bands):
    if "size_changed" in change:
        return True
    if not change.get("objects") or change.get("observed_outcome") in {"counter_only", "no_visible_change"}:
        return False
    x0, y0, x1, y1 = change["box"]
    for axis, lo, hi in bands:
        first, last = (y0, y1) if axis == 0 else (x0, x1)
        if lo <= first and last <= hi:
            return False
    return True


def okReply(ans, ev):
    if not isinstance(ans, dict) or ans.keys() != {"feature", "cut", "low", "high"}:
        return False
    feat, cut = ans["feature"], ans["cut"]
    if feat == "skip":
        return True
    if not isinstance(feat, str) or type(cut) is not int:
        return False
    vals = ev["before"].get(feat)
    return vals is not None and [ans["low"] if n <= cut else ans["high"] for n in vals] == ev["after"]


class ObjectEvidence:
    def __init__(self):
        self.trans = OrderedDict()
        self.prevBands = deque(maxlen=2)
        self.resetLvl()

    def resetLvl(self):
        self.trans.clear()
        self.bands = ()
        self.shape = None

    def recBands(self, shp, outc, bands):
        self.shape = shp
        self.bands = tuple(bands)
        if outc == "level_clear":
            self.prevBands.append((shp, frozenset(self.bands)))

    def rec(self, ctrl, view, fx, pre, after, outc):
        rs = self.trans.setdefault(ctrl, OrderedDict())
        k = view, fx
        if k not in rs:
            change = objDiff(pre, after, ctrl)
            change["observed_outcome"] = outc
            rs[k] = change
            if len(rs) > 12:
                rs.popitem(last=False)
        self.trans.move_to_end(ctrl)
        if len(self.trans) > 256:
            self.trans.popitem(last=False)

    def _addObjs(self, ctrl, vws, ev):
        rs = self.trans.get(ctrl, {})
        diffs = [rs.get((view, fx), {}) for view, fx in zip(vws, ev["after"], strict=True)]
        return {**ev, "object_changes_A_B": diffs} if any(diffs) else ev

    def ctx(self, ctrl, vws, ev):
        full = self._addObjs(ctrl, vws, ev)
        diffs = [r for r in full.get("object_changes_A_B", ()) if goodDiff(r, self.bands)]
        if not diffs:
            return ev
        if len(ctrl) != 3 or len(self.prevBands) != 2:
            return full
        (pShape, pBands), (rShape, rBands) = self.prevBands
        if self.shape != pShape or self.shape != rShape:
            return full
        carried = [band for band in pBands & rBands
                   if not band[1] - 1 <= ctrl[2 - band[0]] <= band[2] + 1]
        if carried and all(r.get("pixels") == 1 and not goodDiff(r, carried) for r in diffs):
            return ev
        return full

    def askFirst(self, adv, ctrl, vws, base, ev, *, first):
        if self.prevBands and not first:
            outcs = {r.get("observed_outcome") for r in ev.get("object_changes_A_B", ())}
            if outcs in ({"counter_only", "moved"}, {"counter_only", "changed"}):
                ev = base

        ans, evt = adv.mkHyp(ev)
        tokUse = getattr(adv, "lastUse", None)
        if not first or evt != "chat_suggested" or okReply(ans, ev):
            return ans, evt, ev, tokUse, None
        alt = base if "object_changes_A_B" in ev else self._addObjs(ctrl, vws, base)
        if alt == ev:
            return ans, evt, ev, tokUse, None
        revAns, revEvt = adv.mkHyp(alt)
        useRev = revEvt == "chat_suggested" and okReply(revAns, alt)
        retry = dict(first_evidence=ev, first_answer=ans, first_usage=tokUse,
                     second_evidence=alt, second_answer=revAns, second_event=revEvt,
                     second_usage=getattr(adv, "lastUse", None), used_second=useRev)
        if useRev:
            return revAns, revEvt, alt, retry["second_usage"], retry
        return ans, evt, ev, tokUse, retry
