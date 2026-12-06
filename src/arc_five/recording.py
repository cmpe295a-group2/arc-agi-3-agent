import json
from hashlib import blake2s, file_digest

import numpy as np
from arcengine import GameState


def brdKey(frm, avail):
    if frm.frame:
        mat = np.asarray(frm.frame[-1], dtype=np.uint8)
        h, w = mat.shape
        pix = mat.tobytes()
    else:
        w, h, pix = 0, 0, b""
    legal = (
        (0,) if frm.state is GameState.GAME_OVER else tuple(sorted(a.value for a in avail))
    )
    return blake2s(bytes((w, h, *legal)) + b"\xff" + pix, digest_size=16).hexdigest()


def putRow(log, r):
    log.write(json.dumps(r, separators=(",", ":")) + "\n")


def saveRes(out, res):
    with (out / res["scorecard"]).open("rb") as fp:
        res["card_sha256"] = file_digest(fp, "sha256").hexdigest()
    with (out / res["moves"]).open("rb") as fp:
        res["moves_sha256"] = file_digest(fp, "sha256").hexdigest()
    pend = out / "result.part"
    pend.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    pend.replace(out / "result.json")
