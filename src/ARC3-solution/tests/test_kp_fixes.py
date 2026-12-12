"""custom_agents/kp_fixes.py: the nine repairs to the groupmate's planner and explorer.

Each repair is tested on its own, on small made-up inputs, and where it acts
through the bridge on the made-up games of tests/kp_games.py. That the repairs
do on the real games what the write-up says is checked from recordings
(tools/kp_offline.py takeover; docs/4-knowledge-planner/kp-fixes.md).
"""
import os
from collections import Counter
from types import SimpleNamespace

import numpy as np
import pytest

pytest.importorskip("arc_agi")      # the reference imports it

import kp_bridge as K  # noqa: E402
import kp_fixes as F  # noqa: E402
import kp_games as G  # noqa: E402
from conftest import ROOT  # noqa: E402
from test_kp_bridge import bridge, drive, unpack  # noqa: E402

EXPLORER = {"explore": {"keys": "e21"}}


@pytest.fixture(autouse=True)
def reference_as_loaded():
    yield
    K.uninstall(K.load_reference()[0])


def with_fix(section, **values):
    """The explorer's settings with one section's repairs switched on."""
    return {**EXPLORER, section: {**EXPLORER.get(section, {}), **values}}


# ---- the settings ------------------------------------------------------------------------------------------
def test_with_every_repair_off_the_two_tests_settings_keep_their_hashes():
    assert K.digest(K.load_settings()) == "d468480ec9387b71"
    assert K.digest(K.load_settings(os.path.join(ROOT, "experiments", "kp", "kp_e21.toml"))) == "991f479318fce2d0"
    assert K.digest(K.fill({})) == K.digest(K.load_settings())        # nothing given is kp.toml


def test_a_repair_switched_on_changes_the_hash_and_a_wrong_value_is_refused():
    plain = K.digest(K.fill(EXPLORER))
    for section, key, value in (("see", "edge_objects", "drop"), ("planner", "refuted_rules", "last"),
                                ("planner", "mark_sizes", "apart"), ("planner", "probe", "unclicked"),
                                ("planner", "verify_cap", 6), ("explore", "clock", "agent"),
                                ("explore", "deaths", "not_clock"), ("explore", "level1", "e21"),
                                ("explore", "level1_moves", 900), ("explore", "level_end", "skip")):
        assert K.digest(K.fill(with_fix(section, **{key: value}))) != plain, key
    for section, key, value in (("see", "edge_objects", "yes"), ("planner", "verify_cap", 2), ("explore", "clock", "goose")):
        with pytest.raises(SystemExit, match=key):
            K.fill(with_fix(section, **{key: value}))


# ---- B1 ----------------------------------------------------------------------------------------------------
def strip_screen():
    """Toggle's first screen with a letterbox strip down the left edge, the step bar inside it."""
    screen = G.Toggle().reset().frame[0].astype(int)
    screen[:, 0:4] = 7
    screen[:40, 0] = 6
    return screen


def test_an_object_that_runs_a_whole_edge_is_left_out_only_when_asked(tmp_path):
    screen = strip_screen()
    kept = bridge(tmp_path).cache(screen)[0]
    assert len(kept) == 10 and sum(F.runs_an_edge(o, screen.shape) for o in kept) == 1     # nine pieces and the strip
    K.uninstall(K.load_reference()[0])
    dropped = bridge(tmp_path, settings={"see": {"edge_objects": "drop"}}).cache(screen)[0]
    assert len(dropped) == 9 and {o.pos for o in dropped} == {o.pos for o in kept if not F.runs_an_edge(o, screen.shape)}


def test_a_piece_that_only_touches_an_edge_is_kept():
    part = SimpleNamespace(ys=np.arange(10), xs=np.zeros(10, int))                        # ten cells of column 0
    whole = SimpleNamespace(ys=np.arange(64), xs=np.zeros(64, int))
    assert not F.runs_an_edge(part, (64, 64)) and F.runs_an_edge(whole, (64, 64))
    assert F.runs_an_edge(SimpleNamespace(ys=np.full(64, 63), xs=np.arange(64)), (64, 64))    # the bottom row


# ---- B3 ----------------------------------------------------------------------------------------------------
def a_store(**rules):
    """A stand-in for E20's KnowledgeStore: rule name -> (confirmed, refuted)."""
    stats = {k: {"confirmed": c, "refuted": r, "n_constraints": 1} for k, (c, r) in rules.items()}
    return SimpleNamespace(stats=stats, hyps={k: SimpleNamespace(complexity=1) for k in rules})


def test_a_rule_refuted_less_often_than_confirmed_is_ranked_after_the_clean_ones():
    store = a_store(clean=(2, 0), best=(5, 0), once=(4, 1), twice=(5, 2), even=(2, 2), never=(0, 0), bad=(1, 3))
    assert F.ranked_refuted_last(store) == ["best", "clean", "once", "twice"]


def test_the_bridge_swaps_the_ranking_only_when_asked(tmp_path):
    b = bridge(tmp_path)
    b.agent.store.stats = a_store(clean=(2, 0), once=(4, 1)).stats
    b.agent.store.hyps = a_store(clean=(2, 0), once=(4, 1)).hyps
    assert b.agent.store.ranked() == ["clean"]                                            # the reference
    K.uninstall(K.load_reference()[0])
    b2 = bridge(tmp_path, settings={"planner": {"refuted_rules": "last"}})
    b2.agent.store.stats, b2.agent.store.hyps = b.agent.store.stats, b.agent.store.hyps
    assert b2.agent.store.ranked() == ["clean", "once"]


# ---- B4 ----------------------------------------------------------------------------------------------------
class MarkRule:
    """A mark rule that can be grounded only when the level has exactly two marks."""
    subj, shape, key = "mark", "1x1:01", "AE|mark|1x1:01|nearest|same"

    def ground(self, ctx, mapping=None):
        marks = ctx.mark_objs(self.shape)
        return ("goal", len(marks)) if len(marks) == 2 else None


class Candidate:
    def __init__(self, hyp, mapping=None):
        self.hyp, self.mapping, self.name = hyp, mapping, hyp.key


class RuleAgent:
    """E20's _ground_goal in short: the first candidate not yet tried that can be grounded."""

    def __init__(self, scales):
        self.candidates, self.goal_tried, self.scales = None, [], scales

    def _goal_ctx(self):
        return SimpleNamespace(mark_objs=lambda shape=None: [SimpleNamespace(scale=s) for s in self.scales])

    def _ground_goal(self):
        ctx = self._goal_ctx()
        if self.candidates is None:
            self.candidates = [Candidate(MarkRule())]
        for cand in self.candidates:
            if cand in self.goal_tried:
                continue
            g = cand.hyp.ground(ctx, cand.mapping)
            if g is not None:
                return cand, g
            self.goal_tried.append(cand)
        return None, None


def test_a_mark_rule_is_tried_on_each_size_of_mark_after_all_sizes_together():
    agent = RuleAgent(scales=[1, 1, 2, 2, 2])           # two small marks and three tiles that look like marks
    assert agent._ground_goal() == (None, None)         # the reference: five marks, no goal
    agent = RuleAgent(scales=[1, 1, 2, 2, 2])
    agent._ground_goal = F.ground_goal_by_size(agent, Candidate)
    cand, goal = agent._ground_goal()
    assert goal == ("goal", 2) and cand.name == MarkRule.key + "@1px"
    assert [c.name for c in agent.candidates] == [MarkRule.key, MarkRule.key + "@1px", MarkRule.key + "@2px"]
    assert agent._ground_goal()[0] is cand              # asked again, the same answer


def test_marks_of_one_size_add_no_candidate():
    agent = RuleAgent(scales=[1, 1])
    agent._ground_goal = F.ground_goal_by_size(agent, Candidate)
    assert agent._ground_goal()[1] == ("goal", 2) and len(agent.candidates) == 1


# ---- B6 ----------------------------------------------------------------------------------------------------
def test_a_kind_nobody_has_clicked_is_probed_after_the_references_probes():
    objs = [SimpleNamespace(pos=(1, 1), shape="button"), SimpleNamespace(pos=(2, 2), shape="tile"),
            SimpleNamespace(pos=(3, 3), shape="new button"), SimpleNamespace(pos=(4, 4), shape="new button")]
    agent = SimpleNamespace(layout=SimpleNamespace(objs=objs), k1_clicks=Counter(button=5, tile=9), level=3, log=[],
                            probe_queue=[], verify_order=[])
    agent._init_planning = lambda: agent.probe_queue.append((1, 1))       # the reference queues the known button
    F.probe_unclicked(agent)()
    assert agent.probe_queue == [(1, 1), (3, 3), (4, 4)] == agent.verify_order     # the tile was clicked and did nothing
    assert agent.log == [("unclicked-probes", 3, 2)]


# ---- A1 ----------------------------------------------------------------------------------------------------
def bar_mask(*cells):
    mask = np.zeros((G.GRID, G.GRID), bool)
    for rows, cols in cells:
        mask[rows, cols] = True
    return mask


def test_goose_bars_become_clock_lines_in_e21s_words():
    assert F.bar_lines(bar_mask((61, slice(10, 40)), (62, slice(10, 40)))) == {("r", -3), ("r", -2)}
    assert F.bar_lines(bar_mask((slice(0, 30), 0))) == {("c", 0)}
    assert F.bar_lines(bar_mask((63, slice(0, 5)))) == set()                      # too short to be a bar
    assert F.bar_lines(bar_mask((30, slice(0, 64)))) == set()                     # a row in mid-screen is not one
    assert F.bar_lines(bar_mask()) == set()


def drive_with_mask(b, game, mask, goose, default, steps=400):
    """test_kp_bridge.drive with Goose's decoration mask handed to the hook."""
    goose, sent, obs, counter = list(goose), [], game.reset(), 0
    while counter < steps and obs.state.name != "WIN":
        if obs.state.name == "GAME_OVER":
            b.on_game_over()
            obs, counter = game.reset(), counter + 1
            continue
        b.step(obs.frame, obs.levels_completed, obs.available_actions, mask, counter)
        action, _, coord = b.override(*unpack(goose.pop(0) if goose else default))
        final = action if action < 5 else 5 + coord
        b.record(final)
        sent.append((final, b.on and b.took))
        obs, counter = game.play(final), counter + 1
    return sent


def test_the_explorers_clock_takes_gooses_bar_once_and_the_game_is_still_won(tmp_path):
    mask = bar_mask((61, slice(4, 60)))
    b, game = bridge(tmp_path, settings=with_fix("explore", clock="agent")), G.Walk()
    drive_with_mask(b, game, mask, G.WALK_LEVEL_1, G.UP)
    assert game.level == 3 and b.n["kp_errors"] == 0
    assert ("r", -3) in b.agent.clock.lines and b.n["clock_lines"] == 1          # taken once, and carried to the next level
    a, c = np.zeros((G.GRID, G.GRID), int), np.zeros((G.GRID, G.GRID), int)
    c[61, 20] = 5
    assert b.agent._node(a) == b.agent._node(c)                                  # a tick of the bar is the same screen


def test_without_the_setting_gooses_bar_is_not_taken(tmp_path):
    b, game = bridge(tmp_path, settings=EXPLORER), G.Walk()
    drive_with_mask(b, game, bar_mask((61, slice(4, 60))), G.WALK_LEVEL_1, G.UP)
    assert game.level == 3 and ("r", -3) not in b.agent.clock.lines and b.n["clock_lines"] == 0


# ---- A2 ----------------------------------------------------------------------------------------------------
def a_life(lives, agent, moves, last):
    agent.last, agent.route = last, ["a route"]
    for _ in range(moves):
        lives.move()
    return lives.game_over(agent)


def test_a_game_over_at_the_levels_longest_life_is_the_clocks():
    lives, agent = F.Lives(), SimpleNamespace(last=None, route=[])
    assert not a_life(lives, agent, 50, ("s1", "up", 0, 0)) and agent.last is not None      # the first: nothing to compare with
    assert a_life(lives, agent, 50, ("s2", "up", 0, 0)) and agent.last is None and agent.route == []
    assert a_life(lives, agent, 46, ("s3", "up", 0, 0))                                     # within a tenth of 50
    assert not a_life(lives, agent, 30, ("s4", "up", 0, 0)) and agent.last is not None      # a short life: the move killed
    assert not a_life(lives, agent, 50, ("s2", "up", 0, 0))                                 # the same move again: booked
    assert a_life(lives, agent, 50, ("s2", "down", 0, 0))
    lives.new_level()
    assert not a_life(lives, agent, 50, ("s5", "up", 0, 0))                                 # a new level starts again


def test_the_explorer_does_not_book_a_clock_death_against_the_move(tmp_path):
    def play(settings):
        b, game = bridge(tmp_path, settings=settings), G.Walk(budget=7)      # level 2 needs seven moves: some lives run out
        drive(b, game, goose=G.WALK_LEVEL_1, default=G.UP, steps=300)
        K.uninstall(K.load_reference()[0])
        return b, game
    plain, _ = play(EXPLORER)
    fixed, game = play(with_fix("explore", deaths="not_clock"))
    assert plain.n["game_overs"] > 1 and plain.n["clock_deaths"] == 0
    assert fixed.n["clock_deaths"] >= 1 and fixed.n["kp_errors"] == 0
    assert fixed.n["clock_deaths"] < fixed.n["game_overs"]                   # the first game over of a level is booked


# ---- A3 ----------------------------------------------------------------------------------------------------
def test_with_level1_e21_the_explorer_plays_from_the_first_move(tmp_path):
    b, game = bridge(tmp_path, settings=with_fix("explore", level1="e21")), G.Walk()
    sent = drive(b, game, goose=[], default=G.UP)
    assert game.level == 3 and b.n["kp_errors"] == 0 and all(took for _, took in sent)
    assert [v["ended"] for v in b.summary(won=True)["levels"]] == ["cleared by the explorer"] * 3


def test_level_1_goes_back_to_goose_when_the_explorers_moves_are_used_up(tmp_path):
    b, game = bridge(tmp_path, settings=with_fix("explore", level1="e21", level1_moves=3)), G.Walk()
    sent = drive(b, game, goose=[], default=G.RIGHT, steps=12)
    assert [took for _, took in sent[:3]] == [True] * 3                  # three moves of the explorer's
    assert not any(took for _, took in sent[3:]) and all(move == G.RIGHT for move, _ in sent[3:])     # then Goose's
    assert b.n["kp_errors"] == 0 and game.level == 0


# ---- A5 ----------------------------------------------------------------------------------------------------
def test_the_jump_across_a_level_up_teaches_no_movement():
    seen = []
    agent = SimpleNamespace(_learn_transition=lambda akey, pre, pre_parts, post, post_parts, level_end=False:
                            seen.append((akey, pre_parts, post_parts, level_end)))
    learn = F.skip_level_end_moves(agent)
    learn("up", "g0", ["piece"], "g1", ["piece"])
    learn("up", "g0", ["piece"], "g1", ["piece"], level_end=True)
    assert seen == [("up", ["piece"], ["piece"], False), ("up", [], [], True)]


def test_with_level_end_skip_the_explorer_still_wins_and_learns_its_piece(tmp_path):
    b, game = bridge(tmp_path, settings=with_fix("explore", level_end="skip")), G.Walk()
    drive(b, game, goose=G.WALK_LEVEL_1, default=G.UP)
    assert game.level == 3 and b.n["kp_errors"] == 0
    assert b.summary(won=True)["explorer_learned"]["KM_controlled_kind"].startswith(f"c{G.PIECE}:")
