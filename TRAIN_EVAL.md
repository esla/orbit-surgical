# ORBIT-Surgical Training and Evaluation (RSL-RL)

This document gives minimal, working command lines for training and evaluation after successful installation.
All commands in this file assume the pinned IsaacLab branch and commit documented in README_INSTALLATION.md.

## 1) Before You Start

Reproducibility prerequisite:

- Ensure Isaac Lab source is from https://github.com/esla/IsaacLab
- Branch must be orbit-surgical-compat-v1.0.0
- Commit must be 38ace35f7e5e1e70b2ce5e36306e0298ff123d2d

Quick check:

```bash
cd /home/timo/isaac_related/IsaacLab
git rev-parse HEAD
```

Expected output:

- 38ace35f7e5e1e70b2ce5e36306e0298ff123d2d

From repository root:

```bash
cd /home/timo/surgicai_related/docker_folders/git_repo_ws/orbit-surgical
```

Use this clean runtime wrapper for every run:

```bash
env -u PYTHONPATH -u LD_LIBRARY_PATH OMNI_KIT_ACCEPT_EULA=YES \
/home/timo/miniconda3/bin/conda run -n orbitsurgical python <script> <args>
```

## 2) Basic Training (Smoke Test)

Fast validation run (1 iteration):

```bash
env -u PYTHONPATH -u LD_LIBRARY_PATH OMNI_KIT_ACCEPT_EULA=YES \
/home/timo/miniconda3/bin/conda run -n orbitsurgical \
python source/standalone/workflows/rsl_rl/train.py \
  --task Isaac-Reach-PSM-v0 \
  --num_envs 1 \
  --max_iterations 1 \
  --headless
```

Expected:
- Isaac Sim starts.
- No immediate traceback.
- A run directory is created under logs/rsl_rl/...
- Shutdown after completion is expected for max_iterations 1.

## 3) Basic Training (Actual Short Run)

Use a small bounded run first:

```bash
env -u PYTHONPATH -u LD_LIBRARY_PATH OMNI_KIT_ACCEPT_EULA=YES \
/home/timo/miniconda3/bin/conda run -n orbitsurgical \
python source/standalone/workflows/rsl_rl/train.py \
  --task Isaac-Reach-PSM-v0 \
  --num_envs 1 \
  --max_iterations 50 \
  --headless
```

Notes:
- Increase max_iterations when this is stable.
- Keep num_envs low first on 8 GB VRAM GPUs.

Suggested first stable run:

```bash
env -u PYTHONPATH -u LD_LIBRARY_PATH OMNI_KIT_ACCEPT_EULA=YES \
/home/timo/miniconda3/bin/conda run -n orbitsurgical \
python source/standalone/workflows/rsl_rl/train.py \
  --task Isaac-Reach-PSM-v0 \
  --num_envs 1 \
  --max_iterations 50 \
  --run_name smoke50 \
  --headless
```

## 4) Find Latest Run Folder and Checkpoint

List latest run folder:

```bash
ls -1dt logs/rsl_rl/*/* | head -1
```

List checkpoints inside that run:

```bash
ls -1t <latest_run_folder>/*.pt | head
```

Typical checkpoint names include model_*.pt.

Extract run folder name only (for --load_run):

```bash
basename "$(ls -1dt logs/rsl_rl/*/* | head -1)"
```

Get most recent checkpoint file name only:

```bash
basename "$(ls -1t $(ls -1dt logs/rsl_rl/*/* | head -1)/*.pt | head -1)"
```

## 5) Basic Evaluation / Play

Use the selected run folder and checkpoint:

```bash
env -u PYTHONPATH -u LD_LIBRARY_PATH OMNI_KIT_ACCEPT_EULA=YES \
/home/timo/miniconda3/bin/conda run -n orbitsurgical \
python source/standalone/workflows/rsl_rl/play.py \
  --task Isaac-Reach-PSM-v0 \
  --num_envs 1 \
  --load_run <run_folder_name_only> \
  --checkpoint <checkpoint_file_name> \
  --headless
```

Important:
- pass only the run folder name to --load_run (not absolute path)
- pass checkpoint file name to --checkpoint (for example model_50.pt)

The play script also exports policy files to:

- <run_folder>/exported/policy.pt
- <run_folder>/exported/policy.onnx

Concrete example with your latest run:

```bash
env -u PYTHONPATH -u LD_LIBRARY_PATH OMNI_KIT_ACCEPT_EULA=YES \
/home/timo/miniconda3/bin/conda run -n orbitsurgical \
python source/standalone/workflows/rsl_rl/play.py \
  --task Isaac-Reach-PSM-v0 \
  --num_envs 1 \
  --load_run 2026-04-06_15-13-39 \
  --checkpoint model_1.pt \
  --headless
```

If model_1.pt does not exist, use the actual file listed in section 4.

## 6) Resume Training From a Checkpoint

```bash
env -u PYTHONPATH -u LD_LIBRARY_PATH OMNI_KIT_ACCEPT_EULA=YES \
/home/timo/miniconda3/bin/conda run -n orbitsurgical \
python source/standalone/workflows/rsl_rl/train.py \
  --task Isaac-Reach-PSM-v0 \
  --num_envs 1 \
  --resume True \
  --load_run <run_folder_name_only> \
  --checkpoint <checkpoint_file_name> \
  --max_iterations 100 \
  --headless
```

## 7) Common Failures and Fixes

- CUDA OOM or very high GPU memory:
  - lower --num_envs
  - close other GPU-heavy apps

- Namespace device attribute errors:
  - indicates legacy/new Isaac Lab API mismatch
  - ensure the compatibility patch from installation guide is present

- Immediate startup errors due to environment contamination:
  - always use env -u PYTHONPATH -u LD_LIBRARY_PATH wrapper

- App startup then immediate shutdown during smoke train:
  - expected when max_iterations is very small
  - verify success by checking a new folder under logs/rsl_rl
