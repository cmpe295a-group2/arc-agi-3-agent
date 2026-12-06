from collections import Counter, defaultdict
from random import Random

import numpy as np


class ResponseSampler:
    def __init__(self, rng: Random):
        self.rng = rng
        self.trials = Counter()
        self.changes = Counter()
        self.seen = set()
        self.responsive_pixels = defaultdict(set)

    @staticmethod
    def _features(board, layout, action):
        if action < board.first_click:
            return ("key", action), (layout, "key", action)
        obj = board.objects[action - board.first_click]
        return ("pixel", obj.color), (layout, "pixel", obj.color, obj.shape)

    def probability(self, board, layout, action):
        shared, local = self._features(board, layout, action)
        other_hits = self.changes[shared] - self.changes[local]
        other_trials = self.trials[shared] - self.trials[local]
        prior = (1 + other_hits) / (2 + other_trials)
        return (self.changes[local] + 2 * prior) / (self.trials[local] + 2)

    def observe(self, board, layout, action, point, control, changed):
        if changed and point is not None:
            self.responsive_pixels[layout].add(point)
        sample = layout, control
        if sample in self.seen:
            return
        self.seen.add(sample)
        for feature in self._features(board, layout, action):
            self.trials[feature] += 1
            self.changes[feature] += int(changed)

    def remembered_clicks(self, board, layout, available):
        for x, y in sorted(self.responsive_pixels.get(layout, ())):
            owner = int(board.owners[y, x])
            action = board.first_click + owner
            if owner >= 0 and action in available:
                yield action, (x, y)

    def choose(self, board, layout, available):
        keys = [a for a in available if a < board.first_click]
        clicks = [a for a in available if a >= board.first_click]
        weights = [self.probability(board, layout, a) for a in keys]
        objects = board.state.object_data
        if clicks:
            areas = [int(objects[a - board.first_click]["area"]) for a in clicks]
            pixel_mass = [n * self.probability(board, layout, a) for n, a in zip(areas, clicks)]
            weights.append(sum(pixel_mass) / sum(areas))
        family = self.rng.choices(range(len(weights)), weights, k=1)[0]
        if family < len(keys):
            return keys[family], None

        action = self.rng.choices(clicks, pixel_mass, k=1)[0]
        component = objects[action - board.first_click]
        mask = component["mask"]
        offset = self.rng.choice(np.flatnonzero(mask))
        row, col = divmod(int(offset), mask.shape[1])
        rows, cols = component["slice"]
        return action, (cols.start + col, rows.start + row)
