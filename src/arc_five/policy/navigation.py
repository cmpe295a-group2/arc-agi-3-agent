from __future__ import annotations

from collections import Counter, defaultdict, deque

from .proposals import Board, Move


class Navigator:
    """Learn a keyboard-controlled sprite and seek reachable, unexplored cells."""

    def __init__(self) -> None:
        self.votes: dict[tuple, dict[int, Counter]] = defaultdict(lambda: defaultdict(Counter))
        self.floors: dict[tuple, Counter] = defaultdict(Counter)
        self.visits: Counter = Counter()
        self.attempts: Counter = Counter()
        self.blocked: Counter = Counter()

    @staticmethod
    def uniqObjs(brd: Board) -> dict:
        pop = Counter((obj.color, obj.shape) for obj in brd.objects)
        return {
            (obj.color, obj.shape): obj
            for obj in brd.objects
            if pop[obj.color, obj.shape] == 1
        }

    def obs(self, pre: Board, post: Board, act: int) -> None:
        if pre.grid.shape != post.grid.shape:
            return
        prev = self.uniqObjs(pre)
        cur = self.uniqObjs(post)
        h, w = pre.grid.shape
        for k in prev.keys() & cur.keys():
            fst, last = prev[k].center, cur[k].center
            delta = last[0] - fst[0], last[1] - fst[1]
            if fst != last:
                if abs(delta[0]) + abs(delta[1]) > max(w, h) // 3:
                    continue
                self.votes[k][act][delta] += 1
                srcColor = int(pre.grid[last[1], last[0]])
                if srcColor != k[0]:
                    self.floors[k][srcColor] += 1
            elif k not in self.votes:
                continue
            self.attempts[k, fst, act] += 1
            self.visits[k, fst] += 1
            if fst == last:
                self.blocked[k, fst, act] += 1
            else:
                self.visits[k, last] += 1
                self.blocked.pop((k, fst, act), None)

    def mvModel(self, ctrls: set[int], objs: dict, *, stableTies: bool = False):
        top = None
        keys = sorted(self.votes) if stableTies else self.votes
        for k in keys:
            byAct = self.votes[k]
            if k not in objs or not self.floors[k]:
                continue
            vecs = {}
            supp = 0
            for act in sorted(ctrls & byAct.keys()):
                votes = byAct[act]
                vector, cnt = votes.most_common(1)[0]
                if cnt / votes.total() >= 0.75:
                    vecs[act] = vector
                    supp += cnt
            if len(set(vecs.values())) < 2 or supp < 3:
                continue
            if top is None or supp > top[0]:
                top = supp, k, vecs
        return top

    def offer(self, brd: Board, mvs: set[Move]) -> Move | None:
        ctrls = {mv.action for mv in mvs if mv.point is None}
        objs = self.uniqObjs(brd)
        mdl = self.mvModel(ctrls, objs)
        if mdl is None:
            return None
        _, k, vecs = mdl
        beg = objs[k].center
        h, w = brd.grid.shape
        q = deque([(beg, None, 0)])
        seen = {beg}
        opts = []
        while q and len(seen) <= 512:
            (x, y), fAct, dist = q.popleft()
            for act, (dx, dy) in vecs.items():
                tgt = x + dx, y + dy
                tx, ty = tgt
                if not (0 <= tx < w and 0 <= ty < h) or tgt in seen:
                    continue
                if self.blocked[k, (x, y), act] >= 1:
                    continue
                fst = act if fAct is None else fAct
                clr = int(brd.grid[ty, tx])
                knownFloor = clr in self.floors[k] or self.visits[k, tgt] > 0
                if knownFloor:
                    seen.add(tgt)
                    q.append((tgt, fst, dist + 1))
                if self.visits[k, tgt] > 0 or self.attempts[k, (x, y), act] > 0:
                    continue
                own = brd.owners[ty, tx]
                smallTgt = own >= 0 and (
                    brd.state.object_data[own]["area"] < brd.grid.size / 16
                )


                category = 0 if smallTgt and not knownFloor else 1 if knownFloor else 2
                opts.append((category, dist, fst, tgt))
        if not opts:
            return None
        return Move(min(opts)[2])
