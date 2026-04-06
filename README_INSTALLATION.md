# ORBIT-Surgical Installation Guide (Reproducible Baseline)

This is the single canonical installation guide for this repository.
It is validated against the pinned IsaacLab fork, branch, and commit listed below.

## 1) Known-Good Version Matrix

Use these exact versions first.

- OS: Ubuntu 22.04
- NVIDIA Driver: 590.48.01
- Python: 3.10
- Isaac Sim: 4.1.0.0
- Isaac Lab source: forked branch and pinned commit
- ORBIT-Surgical: this repository branch

Pinned Isaac Lab source for this setup:

- Fork: https://github.com/esla/IsaacLab
- Branch: orbit-surgical-compat-v1.0.0
- Commit: 38ace35f7e5e1e70b2ce5e36306e0298ff123d2d

Why this pin is mandatory:

- It includes compatibility changes required by ORBIT-Surgical scripts.
- Without it, device/device_id API mismatches may return.

## 1.1) Single-Session Bootstrap (Copy-Paste)

This block is for a fresh Ubuntu machine where you already cloned this ORBIT-Surgical branch.

Assumptions:

- You run it from the ORBIT-Surgical repo root.
- You want conda env name orbitsurgical.
- You will use the pinned Isaac Lab fork/branch/commit from section 1.

```bash
set -euo pipefail

# Run from ORBIT-Surgical repo root
ORBIT_SURGICAL_PATH="$PWD"

# 1) Conda env
source "$HOME/miniconda3/etc/profile.d/conda.sh"
conda create -n orbitsurgical python=3.10 -y
conda activate orbitsurgical

# 2) Isaac Sim + pinned extension caches
pip install isaacsim==4.1.0.0 --extra-index-url https://pypi.nvidia.com
pip install isaacsim-rl isaacsim-replicator \
  isaacsim-extscache-physics==4.1.0.0 \
  isaacsim-extscache-kit==4.1.0.0 \
  isaacsim-extscache-kit-sdk==4.1.0.0 \
  --extra-index-url https://pypi.nvidia.com

# 3) Isaac Lab pinned source
cd "$HOME"
if [ -d IsaacLab ]; then
  rm -rf IsaacLab
fi
git clone -b orbit-surgical-compat-v1.0.0 https://github.com/esla/IsaacLab.git
cd IsaacLab
git checkout 38ace35f7e5e1e70b2ce5e36306e0298ff123d2d
export IsaacLab_PATH="$PWD"
"$IsaacLab_PATH/isaaclab.sh" --install

# 4) Known dependency fixes
conda activate orbitsurgical
pip install --upgrade --force-reinstall \
  torch==2.2.2 torchvision==0.17.2 numpy==1.26.4 pillow==11.3.0
pip install rsl-rl-lib==2.2.4
pip install warp-lang==1.12.0
pip check

# 5) ORBIT-Surgical editable installs
cd "$ORBIT_SURGICAL_PATH"
pip install toml
pip install --no-build-isolation -e source/extensions/orbit.surgical.ext
pip install --no-build-isolation -e source/extensions/orbit.surgical.assets
pip install --no-build-isolation -e source/extensions/orbit.surgical.tasks

# 6) Validation gate 1
CONDA_BASE="$(conda info --base)"
env -u PYTHONPATH -u LD_LIBRARY_PATH OMNI_KIT_ACCEPT_EULA=YES \
"$CONDA_BASE/bin/conda" run -n orbitsurgical \
python source/standalone/environments/list_envs.py

# 7) Validation gate 2
env -u PYTHONPATH -u LD_LIBRARY_PATH OMNI_KIT_ACCEPT_EULA=YES \
"$CONDA_BASE/bin/conda" run -n orbitsurgical \
python source/standalone/workflows/rsl_rl/train.py \
  --task Isaac-Reach-PSM-v0 \
  --num_envs 1 \
  --max_iterations 1 \
  --headless
```

Expected outcome at the end of this block:

- list_envs prints the ORBIT-Surgical environment table.
- train.py runs one iteration and exits without traceback.
- a run folder appears in logs/rsl_rl.

## 2) One-Time Host Prerequisites

Install Miniconda:

```bash
cd ~
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh
source ~/.bashrc
```

Install prompt recommendation:

- Choose yes when asked to initialize conda.

## 3) Create a Clean Python Environment

```bash
conda create -n orbitsurgical python=3.10 -y
conda activate orbitsurgical
python --version
```

Expected:

- Python 3.10.x

## 4) Install Isaac Sim with Explicit Pins

```bash
pip install isaacsim==4.1.0.0 --extra-index-url https://pypi.nvidia.com
pip install isaacsim-rl isaacsim-replicator \
  isaacsim-extscache-physics==4.1.0.0 \
  isaacsim-extscache-kit==4.1.0.0 \
  isaacsim-extscache-kit-sdk==4.1.0.0 \
  --extra-index-url https://pypi.nvidia.com
```

Why explicit cache pins:

- Mixed extscache versions can cause plugin/runtime mismatches.

## 5) Clone and Install Pinned Isaac Lab

```bash
cd ~
git clone -b orbit-surgical-compat-v1.0.0 https://github.com/esla/IsaacLab.git
cd IsaacLab
git checkout 38ace35f7e5e1e70b2ce5e36306e0298ff123d2d
export IsaacLab_PATH=$PWD
${IsaacLab_PATH}/isaaclab.sh --install
```

Optional verification:

```bash
git rev-parse HEAD
```

Expected output:

- 38ace35f7e5e1e70b2ce5e36306e0298ff123d2d

## 6) Repair Known Python Dependency Drift

In practice, Isaac Lab install can leave RL dependencies in an incompatible state.

```bash
conda activate orbitsurgical
pip install --upgrade --force-reinstall \
  torch==2.2.2 torchvision==0.17.2 numpy==1.26.4 pillow==11.3.0
pip install rsl-rl-lib==2.2.4
pip install warp-lang==1.12.0
pip check
```

Expected:

- pip check reports no broken requirements.

## 7) Install ORBIT-Surgical Extensions

```bash
cd /home/timo/surgicai_related/docker_folders/git_repo_ws/orbit-surgical
conda activate orbitsurgical
pip install toml
pip install --no-build-isolation -e source/extensions/orbit.surgical.ext
pip install --no-build-isolation -e source/extensions/orbit.surgical.assets
pip install --no-build-isolation -e source/extensions/orbit.surgical.tasks
```

Why no-build-isolation:

- Avoids setup-time import failures for toml during editable installs.

## 8) Required Runtime Wrapper

Always launch Isaac scripts with this wrapper:

```bash
env -u PYTHONPATH -u LD_LIBRARY_PATH OMNI_KIT_ACCEPT_EULA=YES \
/home/timo/miniconda3/bin/conda run -n orbitsurgical python <script> <args>
```

Why:

- Prevents ROS or host shell path contamination from breaking Isaac runtime.

## 9) Post-Install Validation Gates

Run these in order. Do not skip.

Gate 1, environment registry:

```bash
cd /home/timo/surgicai_related/docker_folders/git_repo_ws/orbit-surgical
env -u PYTHONPATH -u LD_LIBRARY_PATH OMNI_KIT_ACCEPT_EULA=YES \
/home/timo/miniconda3/bin/conda run -n orbitsurgical \
python source/standalone/environments/list_envs.py
```

Pass condition:

- Output includes Available Environments in Isaac Lab and ORBIT-Surgical.

Gate 2, simulation smoke test:

```bash
env -u PYTHONPATH -u LD_LIBRARY_PATH OMNI_KIT_ACCEPT_EULA=YES \
/home/timo/miniconda3/bin/conda run -n orbitsurgical \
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
env -u PYTHONPATH -u LD_LIBRARY_PATH OMNI_KIT_ACCEPT_EULA=YES \
/home/timo/miniconda3/bin/conda run -n orbitsurgical \
python source/standalone/workflows/rsl_rl/train.py \
  --task Isaac-Reach-PSM-v0 \
  --num_envs 1 \
  --max_iterations 1 \
  --headless
```

Pass condition:

- Run folder created under logs/rsl_rl.
- App startup and shutdown complete without traceback.

## 10) Known Non-Blocking Warnings

These may appear and are typically not fatal:

- tensordict pytree deprecation warnings
- kvdb lock warning when another Kit process exists

Treat as informational unless accompanied by traceback.

## 11) Fast Recovery Checklist

If setup fails on a fresh machine:

1. Verify Isaac Lab commit is the pinned hash.
2. Re-run dependency repair block in section 6.
3. Ensure isaacsim-extscache packages are exactly 4.1.0.0.
4. Reinstall ORBIT extensions with no-build-isolation.
5. Re-run validation gates in section 9.
