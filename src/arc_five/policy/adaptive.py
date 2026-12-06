from __future__ import annotations

from collections import Counter, deque
from dataclasses import dataclass
from random import Random
from typing import TYPE_CHECKING

import numpy as np

from .archive import ReachabilityArchive
from .click_coverage import ClickCoverage
from .contingency import ContingencySearch
from .evidence import EvidenceBook
from .exploration import EffectExplorer
from .goose_adapter import GooseExplorer
from .hypotheses import HypothesisSearch
from .interactions import ClearMemory, Experiment, InteractionPlanner
from .linear_effects import LinearEffects
from .mechanisms import MechanismMemory
from .navigation import Navigator
from .options import OptionSchedule
from .paired_probes import PairedProbeSearch
from .perception import AnimationCues
from .portfolio import ProposalPortfolio
from .proposals import Board, Move, Proposal, mixMenu
from .q3xl_portfolio_review import ReviewedSchedule
from .telemetry import ObservedEffect, diffText, guessMvs
from .trajectories import Demonstrations, TrajectoryReplay

if TYPE_CHECKING:
    from third_party.blind_squirrel import State

    from ..player import Frame


@dataclass(frozen=True)
class Leg:
    source: State
    move: Move
    destination: State


class AdaptiveRouter:
    def __init__(self, sd, adv, *, enhanced):
        self.seed = sd
        self.adv = adv
        self.enhanced = enhanced
        self.game = None
        self.guid = None
        self.lastRt = None
        self.cPos = None
        self._newGame()

    def _newGame(self):
        self.rng = Random(self.seed)
        self.gRng = Random(self.seed)
        self.clearMem = ClearMemory()
        self.demos = Demonstrations()
        self.linWins = Counter()
        self.book = EvidenceBook()
        self.edges: dict[State, dict[Move, Counter]] = {}
        self.ws: dict[State, int] = {}
        self.hist: deque[ObservedEffect] = deque(maxlen=4)
        self.plan: deque[Leg] = deque()
        self.pend: tuple[State, Proposal] | None = None
        self.obsScore = None
        self.hyp = HypothesisSearch(self.adv, self.seed, trace=True, enhanced=self.enhanced)
        self._newLvl()

    def _newLvl(self):
        self.port = ProposalPortfolio()
        self.goose = GooseExplorer(self.gRng)
        self.inter = InteractionPlanner(self.clearMem)
        self.arch = ReachabilityArchive()
        self.sched = (
            ReviewedSchedule(self.seed, self.adv, trace=True)
            if self.enhanced
            else OptionSchedule(self.seed)
        )
        self.clickCov = ClickCoverage(self.seed)
        self.contingency = ContingencySearch()
        self.pairProbes = PairedProbeSearch()
        self.anim = AnimationCues()
        self.replay = TrajectoryReplay(self.demos)
        self.lin = LinearEffects(self.linWins)
        self.mechs = MechanismMemory()
        self.expl = EffectExplorer()
        self.nav = Navigator()
        self.board: Board | None = None
        self.oBoard: Board | None = None
        self.sCap = 0

    def _resetEp(self):
        self.hyp.pend = None
        self.mechs.prev = "start"
        self.hist.clear()
        self.plan.clear()
        self.contingency.pend = None
        for track in (self.inter, self.replay, self.lin, self.anim, self.sched, self.pairProbes):
            track.resetEp()

    def _brd(self, st: State) -> Board:
        if self.board is None or self.board.state is not st:
            prev = self.oBoard
            self.oBoard = self.board
            self.board = prev if prev is not None and prev.state is st else Board(st)
        return self.board

    def obs(self, cur: State | None, frm: Frame):
        stat = frm.state.value
        self.guid = frm.guid
        gid = self.guid or self.game
        if gid != self.game or stat == "NOT_PLAYED":
            self._newGame()
            self.game = gid

        pend, self.pend = self.pend, None
        act = frm.aIn
        pScore = pend[0].score if pend is not None else self.obsScore
        newLvl = pScore is not None and pScore != frm.score
        self.obsScore = frm.score
        rst = act.id.value == 0 or (
            frm.fullRst and stat == "NOT_FINISHED" and not newLvl
        )
        halt = rst or newLvl or stat != "NOT_FINISHED"
        if pend and not rst and stat in {"WIN", "GAME_OVER", "NOT_FINISHED"}:
            pre, prop = pend
            exp = prop.move
            if exp.point is None:
                found = pre.get_action_obj(exp.action).value == act.id.value
            else:
                found = act.id.value == 6 and exp.point == (
                    act.data.get("x"), act.data.get("y"),
                )
            if found:
                self._rec(pre, prop, cur, stat, act.id.name, frm.frame)
            else:
                halt = True
        if halt:
            self._resetEp()
        if newLvl:
            self.hyp.newLvl()
            self._newLvl()

    def _rec(self, pre, prop, cur, stat, name, frms):
        mv = prop.move
        mvs = ()
        if stat == "GAME_OVER":
            outc, fx, nextSt = "loss", "game over", None
        elif stat == "WIN" or (cur is not None and cur.score > pre.score):
            outc, fx, nextSt = "level_clear", "level completed", cur
        elif cur is None:
            self.plan.clear()
            self.hyp.pend = None
            self.hist.clear()
            return
        elif cur == pre:
            outc, fx, nextSt = "no_visible_change", "no visible change", cur
        else:
            mvs = guessMvs(pre, cur)
            outc = "moved" if mvs else "changed"
            fx, nextSt = diffText(pre.frame, cur.frame), cur

        expl = self.expl
        outc = expl.rec(pre, prop, nextSt, outc)
        src = self._brd(pre)
        nBoard = self._brd(nextSt) if nextSt is not None and outc not in {"loss", "level_clear"} else None
        diff = None
        if mv.point is not None and outc in {"changed", "moved"}:
            if nBoard is not None and src.grid.shape == nBoard.grid.shape:
                diff = expl.mask(src.grid != nBoard.grid)
        self.mechs.rec(prop, outc, diff)
        lay = expl.layKey(src.grid)
        dst = expl.layKey(nBoard.grid) if nBoard is not None else None
        self.goose.rec(src, lay, prop, outc)
        self.port.obs(prop, src.grid.shape, lay, dst, frozenset(expl.learned), outc)

        if mv.point is None and nBoard is not None:
            self.nav.obs(src, nBoard, mv.action)
        self.inter.obs(src, prop, outc, mvs, diff, self.nav)
        self.anim.obs(src, nBoard, prop, frms, expl)
        if self.enhanced:
            self.hyp.lab.recBands(src.grid.shape, outc, expl.learned)
        self.hyp.rec(src, prop, outc, self.guid, after=nBoard)
        self.arch.rec(src, nBoard, prop, outc, expl)
        self.clickCov.rec(src, nBoard, prop, lay)
        self.sched.rec(src, nBoard, prop, outc, expl)
        self.contingency.rec(src, nBoard, prop, guid=self.guid)
        self.pairProbes.rec(src, nBoard, prop, outc, expl)
        self.lin.rec(src, nBoard, prop, outc, expl)
        self.replay.rec(src, prop, outc, lay, self.nav)

        lvl = pre.score + 1
        clr = int(pre.frame[mv.point[1]][mv.point[0]]) if mv.point is not None else None
        self.hist.append(ObservedEffect(name, fx, outc, mv.point, clr, mvs))
        self.book.rec(lvl, prop, outc)
        if nextSt is not None or outc == "loss":
            self.edges.setdefault(pre, {}).setdefault(mv, Counter())[nextSt] += 1

    def _routes(self, beg: State, legal: set[Move], left: int) -> tuple[list[Leg], list[Leg]]:
        q = deque([(beg, [])])
        seen = {beg}
        front = []
        while q and len(seen) <= 96:
            node, pth = q.popleft()
            nbrs = self.edges.get(node, {})
            if pth and not front and len(nbrs) < self.ws.get(node, 0):
                front = pth
            if len(pth) >= min(4, left):
                continue
            for mv, outcs in nbrs.items():
                if len(outcs) != 1 or (not pth and mv not in legal):
                    continue
                nextSt = next(iter(outcs))
                if nextSt is None or nextSt in seen:
                    continue
                ext = [*pth, Leg(node, mv, nextSt)]
                if nextSt.score > beg.score or nextSt.frame == "WIN":
                    return ext, front
                if nextSt.score == beg.score:
                    seen.add(nextSt)
                    q.append((nextSt, ext))
        return [], front

    def _send(self, st: State, prop: Proposal, rt: str) -> int:
        self.pend = st, prop
        self.cPos = prop.move.point
        self.lastRt = rt
        return prop.move.action

    def pickAct(self, st: State, frm: Frame, left: int) -> int | None:
        self.lastRt = self.cPos = None
        if left <= 0:
            self.plan.clear()
            self.pend = None
            return None
        brd = self._brd(st)
        avail = st.legal_indices(frm.aActs)
        props = brd.props(avail)
        expl = self.expl
        lay = expl.layKey(brd.grid)
        props.extend(self.goose.recall(brd, lay, avail, {p.move for p in props}))
        if not props:
            self.plan.clear()
            self.pend = None
            return None
        byMove = {p.move: p for p in props}
        legal = set(byMove)
        self.ws[st] = len(byMove)
        self.sCap = max(self.sCap, left)
        if self.plan:
            leg = self.plan[0]
            if leg.source == st and leg.move in byMove and len(self.plan) <= left:
                return self._send(st, byMove[self.plan.popleft().move], "graph_path")
            self.plan.clear()
        pth, front = self._routes(st, legal, left)
        if pth:
            self.plan.extend(pth[1:])
            return self._send(st, byMove[pth[0].move], "graph_path")

        lvl = st.score + 1
        seen = self.edges.get(st, {})
        preds = {p.move: self.book.pred(lvl, p) for p in props}

        def prio(prop):
            pred = preds[prop.move]
            utility = (
                3 * pred.clear - 2 * pred.loss + pred.disagreement
                + 0.25 * pred.response + 0.25 / (1 + pred.trials)
            )
            return expl.rate(brd, lay, prop, utility, self.rng.random())

        rProps = sorted(props, key=prio)
        nav = self.nav.offer(brd, legal)
        if nav is not None:
            cand = byMove[nav]
            rProps.remove(cand)
            rProps.insert(0, cand)
        tap = expl.wantTap()
        rProps.sort(key=lambda p: (p.move.point is not None) != tap)
        rMove = front[0].move if front and len(front) < left else None
        if rMove is not None and all(mv in seen for mv in legal):
            rProps.sort(key=lambda p: p.move != rMove)
        probe = max(
            (p for p in rProps if p.move not in seen and preds[p.move].disagreement >= 0.10),
            key=lambda p: preds[p.move].disagreement,
            default=None,
        )
        reserved = [probe.move] if probe is not None else []
        if rMove is not None:
            reserved.append(rMove)
        opts = mixMenu(rProps, reserved=reserved)
        tries = {mv: cnts.total() for mv, cnts in seen.items()}
        hyp = self.mechs.prop(opts, tries)
        noms = self.port.nom(rProps, hyp, tries, brd.grid.shape, byMove.get(rMove))
        pick = self.port.sel(noms)
        return self._pickInt(brd, rProps, noms, pick, lay, avail, left, rMove, front)

    def _pickInt(self, brd, rProps, noms, pick, lay, avail, left, rMove, front):
        planner, mem, port = self.inter, self.mechs, self.port
        expl = self.expl
        byMove = {p.move: p for p in rProps}
        props = {p.move: p for p in noms}
        tries = {}
        stall = port.stall >= 8
        stuck = stall and expl.layoutHits[lay] >= 2
        hasPrior = self.clearMem.contacts or self.clearMem.endings
        hasRoutine = bool(self.demos.successes)
        hasCue = bool(self.anim.points)
        arm = (
            self.sched.pickRev(brd, self.hist, left, stall, self.guid)
            if self.enhanced
            else self.sched.pickArm()
        )
        if stuck or hasPrior or hasRoutine or hasCue or mem.steps >= 24:
            tests = planner.getTests(brd, rProps, expl, lay, self.nav, left)
            if arm == "archive":
                opt = self.arch.offer(brd, rProps, expl, left)
                if opt is not None:
                    tests.insert(0, Experiment("archive frontier", opt))
            if arm == "motor":
                opt = self.sched.motorOpt(brd, rProps)
                if opt is not None:
                    tests.insert(0, Experiment("motor program", opt))
            opt = self.replay.offer(brd, rProps, self.nav, left)
            if opt is not None:
                tests.insert(0, Experiment("trajectory replay", opt))
            lin = self.lin.offer(brd, rProps, expl, left)
            if lin is not None:
                opt, fam = lin
                tests.insert(0, Experiment(fam, opt))
            if hasCue:
                opt = self.anim.offer(brd, rProps, expl, lay)
                if opt is not None:
                    tests.insert(0, Experiment("animation cue", opt))
            finish = any(e.family in {"clear sequence", "trajectory replay", "linear plan"} for e in tests)
            probeNow = not finish and (stuck or expl.layoutHits[lay] >= 4)
            if probeNow:
                space = self.clickCov.offer(brd, rProps, lay, avail, self.goose, mem.steps)
                if space is not None:
                    tests.insert(0, Experiment("spatial exploration", space))
                opt = self.contingency.offer(brd, rProps)
                if opt is not None:
                    tests.insert(0, Experiment("controlled effect", opt))
            if probeNow or self.pairProbes.follow is not None:
                nextTry = self.pairProbes.offer(brd, rProps, lay, left)
                if nextTry is not None:
                    tests.insert(0, nextTry)
            for tr in tests:
                mv = tr.proposal.move
                if mv not in tries:
                    tries[mv] = tr
                    props[mv] = tr.proposal

        gMove = None
        if stuck and not tries and mem.steps % 16 < 4:
            goose = self.goose.draw(brd, lay, avail, byMove)
            gMove = goose.move
            props[gMove] = goose
            pick = gMove
        if tries:
            fst = next(iter(tries.values()))
            pursue = fst.family in {
                "archive frontier", "trajectory replay", "linear plan", "effect check",
                "animation cue", "motor program", "clear sequence", "controlled effect",
                "pair setup", "pair probe", "spatial exploration",
            }
            if pursue or stuck or (mem.steps // 12) % 2 == 0:
                pick = fst.proposal.move

        used = self.sCap - left
        if not any(t.family in {"clear sequence", "linear plan", "pair probe"} for t in tries.values()):
            attempt = self.hyp.sel(brd, rProps, pick, used, stuck, self.guid)
            if attempt is not None:
                opt, rt = attempt
                return self._send(brd.state, opt, rt)

        tr = tries.get(pick)
        fam = tr.family if tr is not None else None
        basePick = fam in {None, "clear sequence", "response click", "object contact", "repeat motion"}
        if (
            arm == "incumbent" and basePick
            or arm == "archive" and fam == "archive frontier"
            or arm == "motor" and fam == "motor program"
        ):
            self.sched.offered = arm, pick
        rt = "exploration"
        if tr is not None:
            planner.stash(lay, tr)
            rt = tr.family
        elif pick == gMove:
            rt = "goose_exploration"
        if pick == rMove:
            self.plan.extend(front[1:])
        return self._send(brd.state, props[pick], rt)
