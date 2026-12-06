"""Measurements of visible ARC frames. No game identifier or action planner is needed."""

import numpy as np

_palette = np.frombuffer(b"0123456789ABCDEF", dtype=np.uint8)


def scene(mat: np.ndarray) -> dict:
    """Encode equal consecutive rows and columns using their start coordinates."""
    ys = np.r_[0, np.flatnonzero(np.any(mat[1:] != mat[:-1], axis=1)) + 1]
    xs = np.r_[0, np.flatnonzero(np.any(mat[:, 1:] != mat[:, :-1], axis=0)) + 1]
    return {
        "width": mat.shape[1],
        "height": mat.shape[0],
        "x_starts": xs.tolist(),
        "y_starts": ys.tolist(),
        "rows": [r.tobytes().decode("ascii") for r in _palette[mat[np.ix_(ys, xs)]]],
        "legend": "Hex digit is color. Each cell spans to the next start along each axis.",
    }
