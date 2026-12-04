"""A-07 uncertainty helpers (scaffold, not a calibrated probability)."""

from __future__ import annotations

import numpy as np


def summarize_std(std: np.ndarray) -> dict:
    """Summarize per-point standard deviation without calling it a probability."""
    values = np.asarray(std, dtype=float)
    if values.size == 0:
        return {"mean_std": None, "max_std": None, "n_points": 0}
    return {
        "mean_std": round(float(values.mean()), 4),
        "max_std": round(float(values.max()), 4),
        "n_points": int(values.shape[0] if values.ndim else 1),
    }
