import json
from contextlib import ExitStack
from tempfile import TemporaryDirectory

from arcengine import ActionInput, GameAction

from .recording import brdKey
from .runner import openEnv, tick
from .suite import getRev


def replayLog(pth, through=None, render=False):
    if through is not None and through < 1:
        raise ValueError("The requested final move must be positive.")
    with pth.open(encoding="utf-8") as fp, TemporaryDirectory() as temp, ExitStack() as stk:
        hdr = json.loads(next(fp))
        gid = hdr["revision"].split("-")[0]
        if getRev(gid) != hdr["revision"]:
            raise ValueError("The journal requires a different game revision.")
        env, _, _ = openEnv(gid, hdr["seed"], temp, stk)
        frm = env.observation_space
        pre = brdKey(frm, env.action_space)
        if hdr.get("board", pre) != pre:
            raise ValueError("Initial board mismatch.")
        cnt = 0
        for cnt, line in enumerate(fp, 1):
            evt = json.loads(line)
            xy = evt.get("xy")
            data = dict(x=xy[0],y=xy[1]) if xy is not None else {}
            frm, _ = tick(env, ActionInput(id=GameAction.from_id(evt["a"]), data=data))
            post = brdKey(frm,env.action_space)
            exp = (cnt, pre, post, frm.levels_completed, frm.state.value)
            got = (evt["n"],evt.get("before",pre),evt.get("after",post),evt["cleared"],evt["state"])
            if got != exp:
                raise ValueError(f"Replay diverged at move {cnt}.")
            if render and len(frm.frame):
                print(f"Move {cnt} · {frm.state.value}\n" + "\n".join("".join(f"{v:x}" for v in r) for r in frm.frame[-1]))
            pre = post
            if cnt == through:
                break
        if through is not None and through != cnt:
            raise ValueError("The journal ended before the requested move.")
        return dict(revision=hdr["revision"], seed=hdr["seed"], moves=cnt, cleared=frm.levels_completed, state=frm.state.value)
