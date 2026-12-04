"""A-06/A-07 Hetero-GRU scaffold.

This is a compact sequence model, not a trained benchmark.  It consumes
ground-metric history (x, y, vx, vy) plus agent class, and emits K future
branches with a per-sample log-variance for uncertainty.

No checkpoint is committed; training code is in train_hetero_gru.py.
"""

from __future__ import annotations

import torch
from torch import nn


class HeteroGRU(nn.Module):
    def __init__(
        self,
        n_features: int = 4,
        hidden_size: int = 32,
        n_modes: int = 3,
        horizon_steps: int = 10,
        n_classes: int = 2,
    ):
        super().__init__()
        self.n_modes = n_modes
        self.horizon_steps = horizon_steps
        self.class_embedding = nn.Embedding(n_classes, hidden_size)
        self.gru = nn.GRU(n_features, hidden_size, batch_first=True)
        self.mode_head = nn.Linear(hidden_size, n_modes)
        self.traj_head = nn.Linear(hidden_size, n_modes * horizon_steps * 2)
        self.logvar_head = nn.Linear(hidden_size, n_modes * horizon_steps * 2)

    def forward(self, history: torch.Tensor, class_ids: torch.Tensor):
        """history: [B, T, 4], class_ids: [B] -> mode logits, trajectories, logvars."""
        if history.ndim != 3 or history.shape[-1] != 4:
            raise ValueError("history must be [B, T, 4]")
        if class_ids.ndim != 1 or class_ids.shape[0] != history.shape[0]:
            raise ValueError("class_ids must be [B]")
        _, hidden = self.gru(history)
        state = hidden[-1] + self.class_embedding(class_ids)
        logits = self.mode_head(state)
        trajectories = self.traj_head(state).view(-1, self.n_modes, self.horizon_steps, 2)
        logvars = self.logvar_head(state).view(-1, self.n_modes, self.horizon_steps, 2).clamp(-8.0, 4.0)
        return logits, trajectories, logvars

    @torch.no_grad()
    def predict_with_uncertainty(self, history: torch.Tensor, class_ids: torch.Tensor):
        """Return mode weights, weighted mean trajectory and per-point std."""
        self.eval()
        logits, trajectories, logvars = self.forward(history, class_ids)
        weights = torch.softmax(logits, dim=-1)
        mean = (weights[:, :, None, None] * trajectories).sum(dim=1)
        second = (weights[:, :, None, None] * (trajectories ** 2 + torch.exp(logvars))).sum(dim=1)
        variance = (second - mean ** 2).clamp_min(1e-6)
        return weights, mean, variance.sqrt()
