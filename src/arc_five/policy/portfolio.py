from collections import Counter


class ProposalPortfolio:
    def __init__(self):
        self.visits = Counter()
        self.seen = set()
        self.bands = frozenset()
        self.stall = 0

    @staticmethod
    def zone(prop, shp):
        if prop.move.point is None:
            return "key", prop.conditions[0]
        x, y = prop.move.point
        h, w = shp
        return "click", 4 * x // w, 4 * y // h

    def nom(self, rProps, hyp, tries, shp, front):
        coverage = min(rProps, key=lambda p: (
            tries.get(p.move, 0), self.visits[self.zone(p, shp)]
        ))
        opts = [rProps[0], hyp, coverage]
        if front is not None:
            opts.append(front)
        return opts

    def sel(self, opts):
        if self.stall < 8:
            return opts[0].move
        idx = 1 + ((self.stall - 8) // 4) % (len(opts) - 1)
        return opts[idx].move

    def obs(self, prop, shp, src, dst, bands, outc):
        if self.bands != bands:
            self.seen.clear()
            self.bands = bands
        self.seen.add(src)
        novel = dst is not None and dst not in self.seen
        if dst is not None:
            self.seen.add(dst)
        disc = outc == "level_clear" or (novel and outc in {"changed", "moved"})
        self.visits[self.zone(prop, shp)] += 1
        self.stall = 0 if disc else self.stall + 1
