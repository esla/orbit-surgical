# Copyright (c) 2024, The ORBIT-Surgical Project Developers.
# All rights reserved.
#
# SPDX-License-Identifier: BSD-3-Clause

from __future__ import annotations

import torch

from omni.isaac.lab.managers import SceneEntityCfg


def needle_to_entry_vector(
    env,
    entry_point: tuple[float, float, float] = (0.0, 0.0, 0.05),
    asset_cfg: SceneEntityCfg = SceneEntityCfg("object"),
) -> torch.Tensor:
    """Vector from needle root position to the hole entry point."""
    obj = env.scene[asset_cfg.name]
    obj_pos = obj.data.root_pos_w[:, :3]
    entry = torch.tensor(entry_point, device=obj_pos.device, dtype=obj_pos.dtype).unsqueeze(0)
    return entry - obj_pos
