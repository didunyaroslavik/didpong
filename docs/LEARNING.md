# Learning log

What I learned in each phase, in a few lines.

## Phase 0: Setup

- A **venv** is a private folder of Python packages for one project, like the dependencies that Gradle or pub keep per project. It lives in `.venv` and is not in git.
- **CUDA** lets PyTorch run math on the NVIDIA GPU. The build must match the GPU: the RTX 5060 (Blackwell, compute capability 12.0) needs CUDA 12.8 or newer, so we use torch 2.14.1 with CUDA 13.2. The setup check does the same matrix multiply on the CPU and on the GPU: same answer, and the GPU was 18x faster (11.9 vs 0.68 TFLOPS).
- **Git hooks** run before every commit. Ours scan for secrets (gitleaks), block files over 1 MB, and block videos, data, weights and key files. A mistake is stopped before it becomes public.
- **Smart App Control** (Windows) blocks unsigned programs and DLLs that Microsoft doesn't know, with no exceptions per app. It blocked pip's `.exe` launchers (so we run tools with `python -m ...`) and PyTorch's own DLLs, so we turned it off on the PC. Microsoft Defender Antivirus still runs.
- **AGPL-3.0**: anyone may use, change and share DidPong, but whoever shares a changed version, or runs it as a service for others, must share their source code too. Ultralytics YOLO is AGPL-3.0, so DidPong uses it as well.
