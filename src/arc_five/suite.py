import json
from pathlib import Path

envDir = Path(__file__).with_name("environments")
pubGames = (
    "ar25",
    "bp35",
    "cd82",
    "cn04",
    "dc22",
    "ft09",
    "g50t",
    "ka59",
    "lf52",
    "lp85",
    "ls20",
    "m0r0",
    "r11l",
    "re86",
    "s5i5",
    "sb26",
    "sc25",
    "sk48",
    "sp80",
    "su15",
    "tn36",
    "tr87",
    "tu93",
    "vc33",
    "wa30",
)


def getRev(gid):
    if gid not in pubGames:
        raise ValueError(f"Unknown official game {gid!r}.")
    (meta,) = (envDir / gid).glob("*/metadata.json")
    return json.loads(meta.read_bytes())["game_id"]
