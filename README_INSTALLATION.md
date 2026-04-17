# ORBIT-Surgical Installation Guide (Isaac Sim 5.1.0 + Isaac Lab v2.3.2)

This is the single canonical installation guide for this repository.
Validated on the system and versions listed below.

## 1) Known-Good Version Matrix

- OS: Ubuntu 24.04 LTS (also tested on 22.04)
- NVIDIA Driver: >= 590.48.01
- GPU: NVIDIA RTX (tested on RTX 5090)
- Python: 3.11
- Isaac Sim: 5.1.0.0 (pip install)
- Isaac Lab: v2.3.2 (official isaac-sim/IsaacLab, tag v2.3.2)
- ORBIT-Surgical: this repository (migrated to isaaclab namespace)

Isaac Lab source:

- Repository: https://github.com/isaac-sim/IsaacLab.git
- Tag: v2.3.2

## 1.1) Single-Session Bootstrap (Copy-Paste)

For a fresh machine with conda installed. Run from the ORBIT-Surgical repo root.

```bash
set -euo pipefail

ORBIT_SURGICAL_PATH="$PWD"
CONDA_BASE="$(conda info --base)"
ENV_NAME="env_isaaclab"

# 1) Create conda environment
source "$CONDA_BASE/etc/profile.d/conda.sh"
conda create -n "$ENV_NAME" python=3.11 -y
conda activate "$ENV_NAME"

# 2) Install Isaac Sim 5.1.0
pip install isaacsim==5.1.0.0 --extra-index-url https://pypi.nvidia.com
pip install isaacsim-rl isaacsim-replicator \
  isaacsim-extscache-physics==5.1.0.0 \
  isaacsim-extscache-kit==5.1.0.0 \
  isaacsim-extscache-kit-sdk==5.1.0.0 \
  --extra-index-url https://pypi.nvidia.com

# 3) Clone and install Isaac Lab v2.3.2
cd "$HOME"
if [ ! -d IsaacLab-v2.3.2 ]; then
  git clone --branch v2.3.2 --depth 1 https://github.com/isaac-sim/IsaacLab.git IsaacLab-v2.3.2
fi
cd IsaacLab-v2.3.2

# Install Isaac Lab packages as editable
pip install -e source/isaaclab
pip install -e source/isaaclab_assets
pip install -e source/isaaclab_tasks
pip install -e source/isaaclab_rl
pip install -e source/isaaclab_mimic

# 4) Install ORBIT-Surgical extensions
cd "$ORBIT_SURGICAL_PATH"
pip install toml
pip install --no-build-isolation -e source/extensions/orbit.surgical.ext
pip install --no-build-isolation -e source/extensions/orbit.surgical.assets
pip install --no-build-isolation -e source/extensions/orbit.surgical.tasks

# 5) Validation: list environments
python source/standalone/environments/list_envs.py --headless

# 6) Validation: training smoke test
python source/standalone/workflows/rsl_rl/train.py \
  --task Isaac-Reach-PSM-v0 \
  --num_envs 1 \
  --max_iterations 1 \
  --headless
```

Expected outcome at the end of this block:

- list_envs prints the ORBIT-Surgical environment table (60 environments).
- train.py runs one iteration and exits without traceback.
- A run folder appears in logs/rsl_rl.

## 2) One-Time Host Prerequisites

Install Miniconda or Anaconda:

```bash
cd ~
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh
source ~/.bashrc
```

## 3) Create a Clean Python Environment

```bash
conda create -n env_isaaclab python=3.11 -y
conda activate env_isaaclab
python --version
```

Expected:

- Python 3.11.x

## 4) Install Isaac Sim 5.1.0

```bash
pip install isaacsim==5.1.0.0 --extra-index-url https://pypi.nvidia.com
pip install isaacsim-rl isaacsim-replicator \
  isaacsim-extscache-physics==5.1.0.0 \
  isaacsim-extscache-kit==5.1.0.0 \
  isaacsim-extscache-kit-sdk==5.1.0.0 \
  --extra-index-url https://pypi.nvidia.com
```

Why explicit cache pins:

- Mixed extscache versions can cause plugin/runtime mismatches.

## 5) Clone and Install Isaac Lab v2.3.2

```bash
cd ~
git clone --branch v2.3.2 --depth 1 https://github.com/isaac-sim/IsaacLab.git IsaacLab-v2.3.2
cd IsaacLab-v2.3.2

# Install all Isaac Lab packages as editable
pip install -e source/isaaclab
pip install -e source/isaaclab_assets
pip install -e source/isaaclab_tasks
pip install -e source/isaaclab_rl
pip install -e source/isaaclab_mimic
```

Verification:

```bash
pip list | grep isaaclab
```

Expected:

- isaaclab, isaaclab_assets, isaaclab_tasks, isaaclab_rl, isaaclab_mimic all installed

## 6) Install ORBIT-Surgical Extensions

```bash
cd /path/to/orbit-surgical
conda activate env_isaaclab
pip install toml
pip install --no-build-isolation -e source/extensions/orbit.surgical.ext
pip install --no-build-isolation -e source/extensions/orbit.surgical.assets
pip install --no-build-isolation -e source/extensions/orbit.surgical.tasks
```

Why no-build-isolation:

- Avoids setup-time import failures for toml during editable installs.

## 7) Post-Install Validation Gates

Run these in order. Do not skip.

Gate 1, environment registry:

```bash
cd /path/to/orbit-surgical
conda activate env_isaaclab
python source/standalone/environments/list_envs.py --headless
```

Pass condition:

- Output includes 60 ORBIT-Surgical environments (Isaac-Reach-PSM-v0, etc.).

Gate 2, simulation smoke test:

```bash
python source/standalone/environments/zero_agent.py \
  --task Isaac-Reach-PSM-v0 \
  --num_envs 1 \
  --headless
```

Pass condition:

- Simulator starts.
- No immediate traceback.

Gate 3, training entrypoint smoke test:

```bash
python source/standalone/workflows/rsl_rl/train.py \
  --task Isaac-Reach-PSM-v0 \
  --num_envs 1 \
  --max_iterations 1 \
  --headless
```

Pass condition:

- Run folder created under logs/rsl_rl.
- App startup and shutdown complete without traceback.

## 8) Known Non-Blocking Warnings

These may appear and are typically not fatal:

- tensordict pytree deprecation warnings
- kvdb lock warning when another Kit process exists
- IOMMU enabled warning
- omni.isaac.dynamic_control deprecation warning (safe to ignore)

Treat as informational unless accompanied by traceback.

## 9) Migration Notes (from Isaac Sim 4.1.0)

This branch has been migrated from Isaac Sim 4.1.0 + Isaac Lab v1.0 (omni.isaac.lab namespace)
to Isaac Sim 5.1.0 + Isaac Lab v2.3.2 (isaaclab namespace). Key changes:

- All `omni.isaac.lab` imports changed to `isaaclab`
- All `omni.isaac.lab_tasks` imports changed to `isaaclab_tasks`
- All `omni.isaac.lab_assets` imports changed to `isaaclab_assets`
- RL wrapper imports moved from `isaaclab_tasks.utils.wrappers.*` to `isaaclab_rl.*`
  - `isaaclab_tasks.utils.wrappers.rsl_rl` -> `isaaclab_rl.rsl_rl`
  - `isaaclab_tasks.utils.wrappers.sb3` -> `isaaclab_rl.sb3`
  - `isaaclab_tasks.utils.wrappers.rl_games` -> `isaaclab_rl.rl_games`
  - `isaaclab_tasks.utils.wrappers.skrl` -> `isaaclab_rl.skrl`
- `run_tests()` from `isaaclab.app` replaced with `unittest.main()`
- Gym entry points updated from `omni.isaac.lab.envs:ManagerBasedRLEnv` to `isaaclab.envs:ManagerBasedRLEnv`
- Setup.py classifiers updated from Isaac Sim 4.x to 5.1.0

## 10) Fast Recovery Checklist

If setup fails on a fresh machine:

1. Verify Isaac Lab tag is v2.3.2 (`git describe --tags`).
2. Ensure all isaacsim packages are exactly 5.1.0.0.
3. Reinstall ORBIT extensions with --no-build-isolation.
4. Re-run validation gates in section 7.
