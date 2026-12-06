import json
import logging
from contextlib import ExitStack
from pathlib import Path
from tempfile import mkdtemp

from arc_agi import Arcade, OperationMode
from arcengine import ActionInput, GameAction, GameState

from .baselines import ExploreAgent, RandomAgent
from .models import modelInfo
from .recording import brdKey, saveRes, putRow
from .suite import envDir, getRev


agents = ("inkling", "bonsai", "hybrid", "explore", "random")


def openEnv(gid, sd, out, stk):
    logging.getLogger("arc_agi").setLevel(logging.WARNING)
    rev = getRev(gid)
    arc = Arcade(operation_mode=OperationMode.OFFLINE, environments_dir=str(envDir),
                    recordings_dir=str(out))
    cid = arc.create_scorecard(tags=["arc-five",f"seed-{sd}"])
    stk.callback(arc.close_scorecard, cid)
    env = arc.make(rev, seed=sd, scorecard_id=cid, save_recording=False, include_frame_data=True)
    if env is None or env.observation_space is None:
        raise RuntimeError(f"Could not open {rev}.")
    return env, arc, cid


def tick(env, mv):
    frm = env.reset() if mv.id is GameAction.RESET else env.step(mv.id, data=mv.data)
    if frm is None or frm.action_input.id != mv.id:
        raise RuntimeError(f"The environment did not execute {mv.id.name}.")
    pt = None
    if mv.id is GameAction.ACTION6:
        pt = [int(mv.data["x"]), int(mv.data["y"])]
        if pt != [frm.action_input.data["x"], frm.action_input.data["y"]]:
            raise RuntimeError("Click coordinate mismatch.")
    return frm, pt


def runJob(job, out, *, agent, cap, server):
    gid, sd = job
    rev = getRev(gid)
    parent = Path(out) / agent
    parent.mkdir(parents=True, exist_ok=True)
    dst = parent / gid
    try:
        dst.mkdir()
    except FileExistsError:
        dst = Path(mkdtemp(prefix=f"{gid}-run-", dir=parent))
    log = dst / "actions" / "actions.jsonl"
    log.parent.mkdir()
    mLog = dst / "model_outputs" / "model-responses.jsonl"
    with ExitStack() as stk:
        llm = None
        if agent in modelInfo:
            from .controller import openCtl
            mLog.parent.mkdir()
            llmOut = stk.enter_context(mLog.open("x", encoding="utf-8", buffering=65536))
            llm = openCtl(agent, server, llmOut)
        if agent in ("random", "explore"):
            pol = (RandomAgent if agent == "random" else ExploreAgent)(sd)
        else:
            from .player import RoutedAgent
            pol = RoutedAgent(sd, llm, enhanced=agent == "inkling")
        with ExitStack() as gStack:
            env, arc, cid = openEnv(gid, sd, dst, gStack)
            frm = env.observation_space
            pol.obs(frm)
            prev = brdKey(frm, env.action_space)
            hdr = dict(agent=agent, revision=rev, seed=sd, cap=cap, state=frm.state.value,
                          cleared=frm.levels_completed, board=prev, card=cid)
            if llm:
                hdr.update(model=llm.mFile,
                              model_outputs=f"../{mLog.relative_to(dst).as_posix()}")
            mvs = stk.enter_context(log.open("x", encoding="utf-8", buffering=131072))
            putRow(mvs, hdr)
            costs = []
            used = actions = rsts = 0
            while frm.state is not GameState.WIN and used < cap:
                if llm:
                    llm.bMove = actions + 1
                mv = ActionInput(id=GameAction.RESET) if frm.state is GameState.GAME_OVER else pol.pick(env.action_space, cap-used)
                frm, pt = tick(env, mv)
                cur = brdKey(frm, env.action_space)
                actions += 1
                used += 1
                rsts += mv.id is GameAction.RESET
                rt = "reset" if mv.id is GameAction.RESET else getattr(pol, "route", agent)
                putRow(mvs, dict(n=actions, a=mv.id.value, xy=pt, before=prev, after=cur,
                                         state=frm.state.value, cleared=frm.levels_completed, route=rt))
                pol.obs(frm)
                prev = cur
                if frm.levels_completed > len(costs):
                    costs.append(used)
                    used = 0
                    mvs.flush()
            cCard = arc.close_scorecard(cid)
            gStack.pop_all()
            sc = cCard.model_dump(mode="json")
            (dst / "scorecard.json").write_text(json.dumps(sc, indent=2), encoding="utf-8")
        res = dict(agent=agent, game=gid, revision=rev, seed=sd, cap=cap, actions=actions,
                      cleared_costs=costs, won=frm.state is GameState.WIN, resets=rsts,
                      scorecard="scorecard.json", moves=log.relative_to(dst).as_posix())
        if llm:
            res.update(model=llm.mFile, model_calls=llm.call,
                          responses=mLog.relative_to(dst).as_posix())
    saveRes(dst, res)
    return dict(directory=str(dst), **res)
