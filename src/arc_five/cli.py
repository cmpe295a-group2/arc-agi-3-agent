import argparse
import json
import os
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from functools import partial
from itertools import product
from multiprocessing import get_context
from pathlib import Path
from secrets import randbelow
from tempfile import mkdtemp

from .runner import agents, runJob
from .suite import pubGames


def seedDirs(sds, out):
    if out is not None:
        return dict.fromkeys(sds, out.resolve())
    root = Path("runs").resolve()
    root.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    outs = {}
    for sd in sds:
        dir = root / f"{stamp}-seed-{sd}"
        try:
            dir.mkdir()
        except FileExistsError:
            dir = Path(mkdtemp(prefix=f"{dir.name}-", dir=root))
        outs[sd] = dir
    return outs


def main():
    argp = argparse.ArgumentParser(description="Play the official ARC-AGI-3 public games.")
    cmds = argp.add_subparsers(required=True)
    play = cmds.add_parser("play")
    play.add_argument("agent", choices=agents)
    play.add_argument("--game", action="append", choices=pubGames)
    play.add_argument("--seed", type=int, action="append",
                      help="Repeat to use multiple seeds. By default, all games share one random seed.")
    play.add_argument("--cap", type=int, default=10_000)
    play.add_argument("--workers", type=int, choices=range(1,6), default=1)
    play.add_argument("--server", default="http://127.0.0.1:8080")
    play.add_argument("--output", type=Path,
                      help="Use this output directory. By default, create a timestamped folder per seed under runs.")
    args = argp.parse_args()
    if args.cap < 1:
        argp.error("--cap must be positive")
    sds = tuple(dict.fromkeys(args.seed or [randbelow(2**31)]))
    jobs = list(product(dict.fromkeys(args.game or pubGames), sds))
    outs = seedDirs(sds, args.output)
    outDirs = [outs[sd] for _, sd in jobs]
    os.environ["PYTHONHASHSEED"] = "0"
    runOne = partial(runJob, agent=args.agent, cap=args.cap, server=args.server)
    with ProcessPoolExecutor(max_workers=min(args.workers, len(jobs)), mp_context=get_context("spawn")) as pool:
        for res in pool.map(runOne, jobs, outDirs):
            print(json.dumps(res), flush=True)


if __name__ == "__main__":
    main()
