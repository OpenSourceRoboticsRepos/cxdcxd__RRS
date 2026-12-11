---
venue: IROS
year: 2022
repo: cxdcxd__RRS
url: https://github.com/cxdcxd/RRS
commit: 70d53be
paper: "PourNet: Robust Robotic Pouring Through Curriculum and Curiosity-based Reinforcement Learning"
languages: C#, C++, JavaScript (Unity project + ROS Melodic catkin workspace)
ros: ROS 1 Melodic
upstream_docker: "Dockerfile present (Training/Dockerfile: CUDA 11.2 + mlagents 0.26.0, training CLI only; not built, nothing to train against)"
replication_files: docker/onnx_check.py
base_image: python:3.10-slim (ONNX check only)
gpu_required: "yes"
data: none
demo: "- (no runnable training environment; supporting check only: the 8 released ONNX policies load and run a forward pass in onnxruntime)"
run_command: "docker run --rm -v $PWD/rrs_unity/Assets/Models:/models:ro -v $PWD/docker:/s:ro python:3.10-slim bash -c \"pip install -q onnx==1.16.2 onnxruntime==1.19.2 numpy==1.26.4 && python -I /s/onnx_check.py\""
result: not_replicable
result_detail: No runnable PourNet environment on Linux - no prebuilt player in repo, branches, releases or forks; FleX liquid plugins are Win64-only DLLs and every pouring agent (incl. 'NoPS') depends on FleX; a player needs the licensed Unity Editor. Supporting check - 8/8 released ONNX policies (14-d obs, 2-d continuous action) load and run a forward pass
fixes: "-"
image_size: "-"
build_minutes: 0
work_minutes: 25
date: "2026-12-11"
---

## Summary

RRS is a Unity 2020.3 simulator with NVIDIA FleX liquids and Unity ML-Agents in which the PourNet pouring policy is trained with PPO/SAC plus curriculum and curiosity. The earlier run (2026-12-04) skipped this repo as `skipped_nn` because it needs training. This rerun was on the training machine, where RL training is in scope. The first step was a check (under 30 min) for any environment that `mlagents-learn` could train against headless on Linux. None exists, so training cannot be attempted, and the result is `not_replicable`. As supporting evidence only, all 8 released ONNX policies load in onnxruntime and produce actions.

## Repository

- `rrs_unity/`: main Unity project (scenes, `Assets/Models/*.onnx` trained policies, FleX plugin, ML-Agents Release 17 package).
- `Training/`: Unity project used for training (scenes `PouringSingle`, `NoParticleState`, `PouringForceFeedback`; agents `PourAgentAI`, `PouringAgentAINoPS`, `PourAgentAIForceBased`), `TrainingConfig/*.yaml` (PPO/SAC × curriculum × curiosity ablations), `Dockerfile` (mlagents 0.26.0 CLI on CUDA 11.2).
- `rrs_ros/`: ROS Melodic bridge/MoveIt/NMPC workspace (not part of the RL claim).

## Steps

1. Searched the whole tree for runnable binaries: no `*.x86_64`, `*.exe` or Unity player data. The only Linux native libraries are `libAsyncGPUReadbackPlugin.so` and `libturbojpeg.so` (helpers). FleX exists only as `Assets/NVIDIA/Flex/Native/Plugins/Win64/*.dll` (`NvFlexReleaseCUDA_x64.dll`, `NvFlexReleaseD3D_x64.dll`, ...), in both `rrs_unity` and `Training`.
2. GitHub: no releases and no tags (`/releases` and `/tags` return `[]`), `has_downloads: false`. Searched the trees of the other branches (`main`: 1 file, `gh-pages`: 2 files, `AI-Drone`: 4115 entries) for players, archives or Linux FleX libraries: none (AI-Drone adds only ROS 2 `.so` message libraries). The two forks: `OpenSourceRoboticsRepos/cxdcxd__RRS` is our mirror. `rakhmanu/PourNet` is an unchanged fork (last push 2023-03-08), and it has no releases and no extra binaries.
3. Looked for a fluid-free variant: `PouringAgentAINoPS` ("no particle state") still `using NVIDIA.Flex` with a `FlexContainer`/`FlexArrayAsset` and randomises FleX fluid parameters from the curriculum (`viscosity`, `cohesion`, `surfaceTension`, ...). All three training agents and scenes need FleX liquids, which is the substance of the pouring task. `Training/README.md` and the main README describe only building a Windows "Server Build" in the Unity Editor and then running `mlagents-learn ... --env=<build> --num-envs=32`.
4. Conclusion: producing any environment executable needs the Unity 2020.3 Editor (licence/account; not installed, as the task required), and even a Linux build would have no FleX liquid simulation, because NVIDIA FleX for Unity ships only Win64 D3D/CUDA DLLs. So training cannot be run, and the training plus evaluation claim (pouring accuracy over curriculum/curiosity ablations) cannot be reproduced.
5. Supporting check (`docker/onnx_check.py`, CPU, `python:3.10-slim` with onnx 1.16.2 / onnxruntime 1.19.2) loads every released policy and runs it on a random observation.

## Result

```
POURNET-LSTM.onnx: inputs=[('obs_0', ['batch', 14])] params=135972 consts={}
   out continuous_actions shape=(1, 2) sample=[0.37, -0.073]
PPO_CURRICULUM_LARGE_PARAM_RANGE.onnx: inputs=[('obs_0', ['batch', 14])] params=534024 consts={}
   out continuous_actions shape=(1, 2) sample=[-0.025, -0.165]
...
[onnx] RESULT: 8/8 PourNet policies loaded and ran a forward pass
```

All policies are ML-Agents v3 exports with a 14-d vector observation, a 2-d continuous action and `memory_size = 0`. So the exported "POURNET-LSTM" graph has no recurrent memory input: it has the same size (135,972 parameters) as POURNET-CNN, OnlyLeft and OnlyLeft2. The PPO_* ablation policies have 534,024 parameters. Without the simulator, this says nothing about pouring performance. No training was run, so there is no metric to compare with the paper's.

## How to reproduce

```
git clone -b osrr-replication https://github.com/OpenSourceRoboticsRepos/cxdcxd__RRS.git
cd cxdcxd__RRS
docker run --rm -v $PWD/rrs_unity/Assets/Models:/models:ro -v $PWD/docker:/s:ro python:3.10-slim \
  bash -c "pip install -q onnx==1.16.2 onnxruntime==1.19.2 numpy==1.26.4 && python -I /s/onnx_check.py"
```

Full replication (not possible here): Windows + Unity 2020.3.22f1 Editor, build a Windows Server Build of `Training/`, then `mlagents-learn Training/TrainingConfig/ppo_curriculum_curiosity.yaml --env=<build> --num-envs=32 --run-id=<id>`.

## Limitations / notes

- The earlier run (2026-12-04) skipped this repo for RL training (`skipped_nn`). This rerun with training in scope found no runnable environment.
- Blockers: licensed Unity Editor needed to build any environment; NVIDIA FleX for Unity is Windows-only (D3D/CUDA DLLs, no Linux library anywhere in the repo, branches or forks); all pouring agents depend on FleX.
- The ONNX check uses random observations. It shows only that the weights are intact and the input/output interfaces work, not that the policies behave correctly.
