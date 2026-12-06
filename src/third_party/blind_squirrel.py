from functools import lru_cache

import numpy as np
from arcengine import GameAction, GameState
from scipy.ndimage import find_objects, label


KEYS = tuple(GameAction.from_id(index) for index in (1, 2, 3, 4, 5, 7))


@lru_cache(maxsize=4096)
def shared_row(values):
    return values


class State:
    first_click = len(KEYS)

    def __init__(self, frame):
        self.frame = (
            "WIN" if frame.state is GameState.WIN
            else tuple(shared_row(tuple(row)) for row in frame.frame[-1])
        )
        self.score = frame.score
        self.object_data = components(self.frame)
        self._hash = hash(("", self.score, self.frame))

    def __hash__(self):
        return self._hash

    def __eq__(self, other):
        if not isinstance(other, State):
            return NotImplemented
        return self is other or (self.score, self.frame) == (other.score, other.frame)

    def legal_indices(self, actions):
        legal = set(actions)
        keys = [index for index, action in enumerate(KEYS) if action in legal]
        if GameAction.ACTION6 in legal:
            keys.extend(range(self.first_click, self.first_click + len(self.object_data)))
        return tuple(keys)

    def get_action_obj(self, index):
        return KEYS[index] if index < self.first_click else GameAction.ACTION6


def components(frame):
    if frame == "WIN":
        return []
    grid = np.asarray(frame)
    objects = []
    for color in np.unique(grid):
        regions, _ = label(grid == color)
        for index, bounds in enumerate(find_objects(regions), 1):
            if bounds is None:
                continue
            mask = regions[bounds] == index
            rows, cols = bounds
            y, x = np.nonzero(mask)
            objects.append(dict(
                colour=int(color), slice=bounds, mask=mask, area=int(mask.sum()),
                y_centroid=y.mean() + rows.start, x_centroid=x.mean() + cols.start,
            ))
    objects.sort(key=lambda part: (-part["area"] / part["mask"].size, -part["area"], -part["colour"]))
    return objects


def intern_state(frame, states):
    if frame.state is GameState.WIN:
        key = frame.score, "WIN"
    else:
        pixels = np.asarray(frame.frame[-1], dtype=np.uint8)
        key = frame.score, pixels.shape, pixels.tobytes()
    if key not in states:
        states[key] = State(frame)
    return states[key]
