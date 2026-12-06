"""Explore with short physical action programs and replay paths only through real actions."""

from __future__ import annotations

import random
from collections import Counter, deque
from dataclasses import dataclass
from hashlib import blake2s
from math import sqrt

import numpy as np


@dataclass(frozen=True)
class Input:
    key: int
    point: tuple[int, int] | None = None


@dataclass(frozen=True)
class Step:
    source: bytes
    action: Input
    color: int


def snap(mat: np.ndarray) -> bytes:
    h = blake2s(digest_size=12)
    h.update(repr(mat.shape).encode())
    h.update(mat.tobytes())
    return h.digest()


def pixAt(mat: np.ndarray) -> bytes:

    h, w = mat.shape
    ys = np.minimum(h - 1, (2 * np.arange(16) + 1) * h // 32)
    xs = np.minimum(w - 1, (2 * np.arange(16) + 1) * w // 32)
    return snap(mat[np.ix_(ys, xs)])


def keyOf(mat: np.ndarray, act: Input) -> tuple:
    if act.point is None:
        return (act.key,)
    x, y = act.point
    h, w = mat.shape
    return 6, int(mat[y, x]), 8 * x // w, 8 * y // h


class MotorSearch:
    def __init__(self, sd: int, mode: str = "return") -> None:
        if mode not in {"flat", "persistent", "return"}:
            raise ValueError(mode)
        self.rng = random.Random(sd)
        self.mode = mode
        self.endings: list[tuple[Step, ...]] = []
        self.newLvl()

    def newLvl(self) -> None:
        self.seen = Counter()
        self.trials = Counter()
        self.hits = Counter()
        self.local = Counter()
        self.buttons = Counter()
        self.paths = {}
        self.returns = Counter()
        self.replays = self.endTries = 0
        self.resetEp()

    def resetEp(self) -> None:
        self.root = None
        self.prefix: list[Step] = []
        self.past: deque[Step] = deque(maxlen=12)
        self.replay: deque[Step] = deque()
        self.motor: deque[Input] = deque()
        self.finish: deque[Step] = deque()

    def _seed(self, mat) -> None:
        self.root = snap(mat)
        if self.mode != "return":
            return
        if self.endings and self.endTries < 4 and self.rng.random() < 0.55:
            suffix = self.rng.choice(self.endings)
            self.finish.extend(suffix[-self.rng.choice((2, 4, 8, 12)) :])
            self.endTries += 1
            return
        cands = [
            (k, pth)
            for k, (root, pth) in self.paths.items()
            if root == self.root and pth and self.returns[k] < 3
        ]
        if cands and self.rng.random() < 0.75:
            pool = self.rng.sample(cands, min(24, len(cands)))
            k, pth = max(
                pool,
                key=lambda item: (
                    1 / (1 + self.returns[item[0]])
                    + 0.6 / sqrt(1 + self.seen[item[0]])
                    + min(len(item[1]), 32) / 80
                    + self.rng.random() * 0.3
                ),
            )
            self.replay.extend(pth)
            self.returns[k] += 1
            self.replays += 1

    def _pix(self, mat) -> list[Input]:

        h, w = mat.shape
        ys = np.r_[0, np.flatnonzero(np.any(mat[1:] != mat[:-1], axis=1)) + 1, h]
        xs = np.r_[0, np.flatnonzero(np.any(mat[:, 1:] != mat[:, :-1], axis=0)) + 1, w]
        cy, cx = (ys[:-1] + ys[1:] - 1) // 2, (xs[:-1] + xs[1:] - 1) // 2
        compact = mat[np.ix_(cy, cx)]
        clrs = np.unique(compact)
        opts = []
        for clr in self.rng.sample(clrs.tolist(), min(7, len(clrs))):
            xy = np.flatnonzero(compact == clr)
            for i in self.rng.sample(xy.tolist(), min(2, len(xy))):
                r, col = divmod(i, len(cx))
                opts.append(Input(6, (int(cx[col]), int(cy[r]))))
        popular = [
            (x, y)
            for (x, y, c), n in self.buttons.most_common(12)
            if n > 0 and y < h and x < w and mat[y, x] == c
        ]
        opts.extend(Input(6, p) for p in popular)
        return list(dict.fromkeys(opts))

    def _pick(self, mat, opts, lay):
        def valFor(act):
            k = keyOf(mat, act)
            useful = (self.hits[k] + 1) / (self.trials[k] + 2)
            return (0.22 + useful + 0.4 / sqrt(self.trials[k] + 1)) / sqrt(
                1 + self.local[lay, k]
            )

        return self.rng.choices(opts, [valFor(a) for a in opts], k=1)[0]

    def pickMv(self, mat: np.ndarray, legal: tuple[int, ...]) -> Input:
        if self.root is None:
            self._seed(mat)
        if self.replay:
            step = self.replay[0]
            if step.source == snap(mat) and step.action.key in legal:
                self.replay.popleft()
                return step.action
            self.replay.clear()
        if self.finish:
            step = self.finish.popleft()
            a = step.action
            if a.key in legal and a.point is not None:
                ys, xs = np.where(mat == step.color)
                if len(xs):
                    i = int(np.argmin(abs(xs - a.point[0]) + abs(ys - a.point[1])))
                    a = Input(6, (int(xs[i]), int(ys[i])))
                else:
                    self.finish.clear()
                    a = None
            if a is not None and a.key in legal:
                return a
            self.finish.clear()
        if self.motor:
            a = self.motor.popleft()
            if a.key in legal:
                return a
            self.motor.clear()
        keys = [Input(k) for k in legal if k != 6]
        tap = 6 in legal
        if keys and tap:
            k = (self.hits["key"] + 2) / (self.trials["key"] + 4)
            c = (self.hits["click"] + 2) / (self.trials["click"] + 4)
            tap = self.rng.random() < min(0.8, max(0.2, c / (k + c)))
        opts = self._pix(mat) if tap else keys
        a = self._pick(mat, opts, pixAt(mat))
        if self.mode != "flat":
            length = self.rng.choices((1, 2, 3, 5, 8), (4, 4, 3, 2, 1), k=1)[0]
            self.motor.extend([a] * (length - 1))
            if a.key in (1, 2, 3, 4) and 5 in legal and self.rng.random() < 0.35:
                self.motor.append(Input(5))
        return a

    def obs(self, pre, act: Input, post, outc: str) -> None:
        src = pixAt(pre)
        dst = pixAt(post) if post is not None and outc == "play" else None
        k = keyOf(pre, act)
        typ = "click" if act.point is not None else "key"
        step = Step(
            snap(pre),
            act,
            int(pre[act.point[1], act.point[0]]) if act.point is not None else -1,
        )
        self.past.append(step)
        self.trials[k] += 1
        self.trials[typ] += 1
        self.local[src, k] += 1
        self.seen[src] += 1
        vis = dst is not None and src != dst
        if vis or outc == "clear":
            self.hits[k] += 1
            self.hits[typ] += 1
            if act.point is not None:
                self.buttons[*act.point, step.color] += 1
        if outc == "clear" and self.mode == "return":
            self.endings.append(tuple(self.past))
            self.endings = self.endings[-12:]
        if outc != "play":
            self.resetEp()
            return
        if self.mode == "return" and len(self.prefix) <= 72:
            self.prefix.append(step)
            if vis and dst not in self.paths and len(self.paths) < 512:
                self.paths[dst] = self.root, tuple(self.prefix)
        if not vis and self.motor and self.rng.random() < 0.5:
            self.motor.clear()
