# Copyright (c) 2024, The ORBIT-Surgical Project Developers.
# All rights reserved.
#
# SPDX-License-Identifier: BSD-3-Clause

from __future__ import annotations

import torch

from omni.isaac.lab.managers import SceneEntityCfg


def done_pass_through(
    env,
    entry_point: tuple[float, float, float] = (0.0, 0.0, 0.05),
    insertion_direction: tuple[float, float, float] = (1.0, 0.0, 0.0),
    pass_depth: float = 0.03,
    corridor_radius: float = 0.015,
    asset_cfg: SceneEntityCfg = SceneEntityCfg("object"),
) -> torch.Tensor:
    """Episode success when object root reaches depth and stays close to hole axis."""
    obj = env.scene[asset_cfg.name]
    obj_pos = obj.data.root_pos_w[:, :3]
    entry = torch.tensor(entry_point, device=obj_pos.device, dtype=obj_pos.dtype).unsqueeze(0)
    axis = torch.tensor(insertion_direction, device=obj_pos.device, dtype=obj_pos.dtype)
    axis = axis / torch.linalg.norm(axis)

    rel = obj_pos - entry
    depth = torch.sum(rel * axis, dim=1)
    radial = rel - depth.unsqueeze(-1) * axis.unsqueeze(0)
    radial_norm = torch.linalg.norm(radial, dim=1)
    return torch.logical_and(depth > pass_depth, radial_norm < corridor_radius)
