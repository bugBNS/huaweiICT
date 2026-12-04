"""Synthetic-data training loop for the A-06 scaffold.

Not run in CI; no checkpoint or metric is claimed.  Run only after a real
ground-metric train/val split exists.
"""

from __future__ import annotations

import argparse

import torch
from torch import nn

from ml.predictor.hetero_gru import HeteroGRU


def synthetic_batch(batch_size: int, seq_len: int, horizon: int):
    history = torch.randn(batch_size, seq_len, 4)
    class_ids = torch.randint(0, 2, (batch_size,))
    target = torch.randn(batch_size, horizon, 2)
    return history, class_ids, target


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=100)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--seq-len", type=int, default=12)
    parser.add_argument("--horizon", type=int, default=10)
    args = parser.parse_args()

    model = HeteroGRU(horizon_steps=args.horizon)
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
    loss_fn = nn.MSELoss()
    model.train()
    for step in range(args.steps):
        history, class_ids, target = synthetic_batch(args.batch_size, args.seq_len, args.horizon)
        logits, trajectories, _ = model(history, class_ids)
        weights = torch.softmax(logits, dim=-1)
        mean = (weights[:, :, None, None] * trajectories).sum(dim=1)
        loss = loss_fn(mean, target)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        if step % 20 == 0:
            print(f"step={step} loss={loss.item():.4f}")
    print("synthetic smoke only; no checkpoint saved")


if __name__ == "__main__":
    main()
