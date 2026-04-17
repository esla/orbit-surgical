# Copyright (c) 2024, The ORBIT-Surgical Project Developers.
# All rights reserved.
#
# SPDX-License-Identifier: BSD-3-Clause

from __future__ import annotations

import torch

from omni.isaac.lab.managers import SceneEntityCfg


def reward_needle_to_entry(
    env,
    entry_point: tuple[float, float, float] = (0.0, 0.0, 0.05),
    std: float = 0.03,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("object"),
) -> torch.Tensor:
    """Shaping reward for bringing needle root close to the hole entry point."""
    obj = env.scene[asset_cfg.name]
    obj_pos = obj.data.root_pos_w[:, :3]
    entry = torch.tensor(entry_point, device=obj_pos.device, dtype=obj_pos.dtype).unsqueeze(0)
    distance = torch.linalg.norm(obj_pos - entry, dim=1)
    return torch.exp(-distance / std)


def reward_insertion_progress(
    env,
    entry_point: tuple[float, float, float] = (0.0, 0.0, 0.05),
    insertion_direction: tuple[float, float, float] = (1.0, 0.0, 0.0),
    max_depth: float = 0.04,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("object"),
) -> torch.Tensor:
    """Reward normalized insertion depth along a fixed hole axis."""
    obj = env.scene[asset_cfg.name]
    obj_pos = obj.data.root_pos_w[:, :3]
    entry = torch.tensor(entry_point, device=obj_pos.device, dtype=obj_pos.dtype).unsqueeze(0)
    axis = torch.tensor(insertion_direction, device=obj_pos.device, dtype=obj_pos.dtype)
    axis = axis / torch.linalg.norm(axis)
    depth = torch.sum((obj_pos - entry) * axis, dim=1)
    depth = torch.clamp(depth, min=0.0, max=max_depth)
    return depth / max_depth
