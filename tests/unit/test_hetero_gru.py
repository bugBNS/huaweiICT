from __future__ import annotations

import torch

from ml.predictor.hetero_gru import HeteroGRU
from ml.predictor.uncertainty import summarize_std


def test_shapes_and_uncertainty() -> None:
    model = HeteroGRU(n_modes=3, horizon_steps=10)
    history = torch.randn(4, 12, 4)
    class_ids = torch.tensor([0, 1, 0, 1])
    logits, trajectories, logvars = model(history, class_ids)
    assert logits.shape == (4, 3)
    assert trajectories.shape == (4, 3, 10, 2)
    assert logvars.shape == (4, 3, 10, 2)

    weights, mean, std = model.predict_with_uncertainty(history, class_ids)
    assert weights.shape == (4, 3)
    assert mean.shape == (4, 10, 2)
    assert std.shape == (4, 10, 2)
    assert torch.all(std > 0)
    assert torch.allclose(weights.sum(dim=-1), torch.ones(4), atol=1e-5)


def test_uncertainty_summary_does_not_call_probability() -> None:
    summary = summarize_std(torch.ones(5, 2).numpy())
    assert summary["mean_std"] == 1.0
    assert summary["n_points"] == 5
