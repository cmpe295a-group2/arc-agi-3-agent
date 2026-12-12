"""kp_fixes.py - nine small repairs to the groupmate's planner (E20) and explorer (E21), made from outside.

The problem it fixes: after their two tests the planner gained on two games and
the explorer on two, and the recordings show why they stop where they do. Each
repair below is one defect, found on dev and seen games only
(docs/4-knowledge-planner/kp-fixes.md has the evidence for each). The
groupmate's files (custom_agents/kp_ref/) are never edited: kp_bridge.py calls
these functions at run time, each behind its own setting in the planner's
settings file. Every setting's default is the reference's behaviour, so
kp.toml and kp_e21.toml run exactly as their tests ran them.

The planner (games with clicks):

    [see] edge_objects = "drop"         B1  a screen-high strip beside the step bar is one object that changes
                                            on every press, so every prediction counts as wrong (lp85, level 5)
    [planner] verify_cap = <n>          B2  up to 12 presses to verify a button that can never be settled
    [planner] refuted_rules = "last"    B3  a goal rule refuted once is never tried again, even after four
                                            levels that confirmed it (lp85, level 6)
    [planner] mark_sizes = "apart"      B4  marks of every size are one kind, so a level whose tiles look like
                                            big marks has no rule that can be planned (lp85, level 8)
    [planner] probe = "unclicked"       B6  a button seen on an earlier level and never clicked there is never
                                            probed, so the planner cannot use it (lp85, level 6)

The explorer (games with keys):

    [explore] clock = "agent"           A1  E21 looks for a step bar on the two outermost rows and columns
                                            only, and needs it to change on 60% of moves; where it misses the
                                            bar every screen looks new and it cannot search
    [explore] deaths = "not_clock"      A2  a game over that comes because the step bar ran out is booked as
                                            a deadly move, and that move is never tried or walked again
    [explore] level1 = "e21"            A3  level 1 is Goose's, and takes most of a 5,000-action run. With this
                                            the explorer has level 1 for its first `level1_moves` moves
                                            (the code is in kp_bridge.Bridge.pick)
    [explore] level_end = "skip"        A5  the jump from a cleared level's last screen to the next level's
                                            first is learned as a piece moving

A4 and A6 of the list this came from (20 Nov) are not built; kp-fixes.md says why.
"""
import copy

import numpy as np

from gridtools import BAR_BORDER, GRID, complete_bars


# ---- B1: an object that runs the whole length of a screen edge is a frame, not a piece -----------------
def runs_an_edge(o, shape):
    """Does this object (the reference's Obj) hold every cell of the first or last row or column?
    The reference already leaves out a border line one cell thick (its `hud`); a letterbox strip
    with the step bar inside it is thicker, and changes whenever the bar ticks."""
    h, w = shape
    return (np.count_nonzero(o.xs == 0) == h or np.count_nonzero(o.xs == w - 1) == h
            or np.count_nonzero(o.ys == 0) == w or np.count_nonzero(o.ys == h - 1) == w)


def without_edge_objects(objs, shape):
    return [o for o in objs if not runs_an_edge(o, shape)]


# ---- B3: a rule refuted once is tried last, not never ---------------------------------------------------
def ranked_refuted_last(store):
    """In place of E20's KnowledgeStore.ranked for one store: the rules never refuted, in the
    reference's order, then the rules confirmed on more levels than they were refuted on (fewest
    refutations first). One refutation can come from a single odd screen; on lp85 the rule that
    clears levels 6 and 7 is refuted once, on level 2, in four runs of five."""
    order = lambda k: (-store.stats[k]["confirmed"], store.hyps[k].complexity, -store.stats[k]["n_constraints"], k)
    clean = sorted((k for k, s in store.stats.items() if s["confirmed"] > 0 and s["refuted"] == 0), key=order)
    again = sorted((k for k, s in store.stats.items() if s["confirmed"] > s["refuted"] > 0),
                   key=lambda k: (store.stats[k]["refuted"],) + order(k))
    return clean + again


# ---- B6: a kind of object that was seen before and never clicked is probed too -------------------------
def probe_unclicked(agent):
    """In place of E20's _init_planning for one agent: the same probes, then one click on each
    object of a kind nobody has clicked yet. E20 probes the kinds whose click changed something
    on an earlier level and the kinds it has never seen; a button that stood on an earlier level
    and was not needed there is neither, so it stays unknown for good (lp85, level 6: six of the
    seven buttons). A kind that was clicked and did nothing is still left alone."""
    original = agent._init_planning

    def init():
        original()
        queued = set(agent.probe_queue)
        more = [o.pos for o in agent.layout.objs if agent.k1_clicks[o.shape] == 0 and o.pos not in queued]
        agent.probe_queue += more
        agent.verify_order = list(dict.fromkeys(agent.probe_queue))
        agent.log.append(("unclicked-probes", agent.level, len(more)))
    return init


# ---- B4: a mark rule is also tried on the marks of one size at a time ----------------------------------
class OneSize:
    """A mark rule of E20's (a Hyp) read on the marks of one pixel size only. E20 names a mark by
    its shape with the size divided out, so a 2-pixel mark and a 6-pixel tile that never moved are
    the same kind; where a level has both, the rule asks something of every tile and no plan exists."""

    def __init__(self, hyp, scale):
        self.hyp, self.scale = hyp, scale
        self.subj, self.shape, self.key = hyp.subj, hyp.shape, f"{hyp.key}@{scale}px"

    def ground(self, ctx, mapping=None):
        view = copy.copy(ctx)
        view.mark_objs = lambda shape=None: [o for o in ctx.mark_objs(shape) if o.scale == self.scale]
        return self.hyp.ground(view, mapping)


def ground_goal_by_size(agent, candidate):
    """In place of E20's _ground_goal for one agent: the same list of rules, and after each mark rule
    the same rule on each size of mark the level has (smallest first), when it has more than one.
    The rule on every size together is still tried first, so a level it clears is cleared as before."""
    original = agent._ground_goal

    def ground():
        fresh = agent.candidates is None
        found = original()
        if fresh:
            ctx, sized = agent._goal_ctx(), []
            for cand in agent.candidates:
                sized.append(cand)
                if cand.hyp.subj == "mark":
                    scales = sorted({o.scale for o in ctx.mark_objs(cand.hyp.shape)})
                    if len(scales) > 1:
                        sized += [candidate(OneSize(cand.hyp, s)) for s in scales]
            agent.candidates = sized
            if found[0] is None:
                found = original()
        return found
    return ground


# ---- A1: the explorer's clock also takes the bars Goose has found --------------------------------------
def bar_lines(mask):
    """The rows and columns of Goose's decoration mask that hold a bar, as E21 names a clock line:
    ("r", row) or ("c", column), counted from the far edge with a minus sign. A bar is what
    gridtools.complete_bars calls one: a run of 8 masked cells within 4 cells of a screen edge."""
    full, edge = complete_bars(mask), list(range(BAR_BORDER)) + list(range(GRID - BAR_BORDER, GRID))
    near = lambda i: i if i < GRID // 2 else i - GRID
    return ({("r", near(y)) for y in edge if full[y, :].all()}
            | {("c", near(x)) for x in edge if full[:, x].all()})


def add_clock_lines(agent, mask):
    """Give E21's clock detector the bar lines it does not have. Its screens are then named
    without those lines, so the graph starts again, as E21 itself does when its own detector finds
    a line. Returns how many lines were added."""
    new = bar_lines(mask) - agent.clock.lines
    if new:
        agent.clock.lines |= new
        agent.graph.clear(); agent.node_info.clear(); agent.route = []
        if agent.last is not None:              # the move in flight keeps its screen, under the new name
            _, akey, grid, parts = agent.last
            agent.last = (agent._node(grid), akey, grid, parts)
    return len(new)


# ---- A2: a game over that the clock caused is not booked against the last move -------------------------
class Lives:
    """How long each life of the level lasted, in moves. A life that ends within a tenth of the
    level's longest life so far ended because the step bar ran out, whatever the last move was:
    E21 would mark that move deadly and never try or walk it again. The first game over of a level
    has nothing to be compared with and is booked as E21 books it. A move is spared once: if the
    same move on the same screen ends a life again, it is booked."""

    def __init__(self):
        self.new_level()

    def new_level(self):
        self.moves, self.longest, self.spared = 0, 0, set()

    def move(self):
        self.moves += 1

    def game_over(self, agent):
        """Called before E21 hears of the game over. True if it was the clock's: E21 then forgets
        the move in flight and books nothing."""
        moves, longest, self.moves = self.moves, self.longest, 0
        self.longest = max(longest, moves)
        if agent.last is None or not longest or moves < 0.9 * longest:
            return False
        key = agent.last[:2]                    # (screen, move)
        if key in self.spared:
            return False
        self.spared.add(key)
        agent.last, agent.route = None, []
        return True


# ---- A5: the jump across a level-up is not a piece moving ------------------------------------------------
def skip_level_end_moves(agent):
    """In place of E21's _learn_transition for one agent: the same, but the transition from a
    cleared level's last screen to the next level's first teaches no movement (E21 still counts
    that the move changed the screen)."""
    original = agent._learn_transition

    def learn(akey, pre_grid, pre_parts, post_grid, post_parts, level_end=False):
        if level_end:
            pre_parts, post_parts = [], []
        return original(akey, pre_grid, pre_parts, post_grid, post_parts, level_end=level_end)
    return learn
