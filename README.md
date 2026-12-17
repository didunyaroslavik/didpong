# DidPong

Table tennis video analysis. You record a game with a phone. DidPong finds the ball, draws its path (the **trail**) on the video, and counts **shots, serves and rally time** for each player.

- **Analyzer:** Python on a Windows PC with an NVIDIA GPU (OpenCV, PyTorch, later YOLO).
- **App:** Flutter on Android. It sends the video to the PC over home Wi-Fi and shows the result.

> **Status: Phase 0 (setup).** The full plan is in [SPEC.md](SPEC.md). What I learn on the way is in [docs/LEARNING.md](docs/LEARNING.md).

## Repo layout

```text
analyzer/   Python: the didpong package (src/didpong), tools/, tests/
app/        Flutter app (Android)
docs/       LEARNING.md and other notes
data/       NOT in git: videos, frames, labels, datasets
models/     NOT in git: trained model weights
```

## Setup (Windows, PowerShell)

You need Git, Flutter and, on the PC, an up-to-date NVIDIA driver.

**1. Install the tools.** Then open a new terminal, so they are on PATH.

```powershell
winget install --id Python.Python.3.12 -e --scope user
winget install --id Gyan.FFmpeg -e
winget install --id Gitleaks.Gitleaks -e
```

**2. Create the venv** (from the repo root):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

**3. Install PyTorch first**, with the build for this machine:

```powershell
# PC with the NVIDIA RTX 5060 (CUDA 13.2 build)
python -m pip install torch==2.14.1 torchvision==0.29.1 --index-url https://download.pytorch.org/whl/cu132
# Laptop without an NVIDIA GPU (CPU build)
python -m pip install torch==2.14.1 torchvision==0.29.1 --index-url https://download.pytorch.org/whl/cpu
```

**4. Install the analyzer and the dev tools:**

```powershell
python -m pip install -e "analyzer[dev]"
```

Don't add `--upgrade` here: pip could swap the CUDA build of PyTorch for the CPU build from PyPI.

**5. Check that everything works:**

```powershell
python analyzer/tools/check_setup.py
python -m pytest analyzer
```

**6. Turn on the git hooks** (once per clone):

```powershell
python -m pre_commit install
```

Before each commit they run a secret scan (gitleaks), a big-file check (max 1 MB), and a check that blocks videos, data, model weights and key files.

**7. Run the app** on the Pixel (USB debugging on):

```powershell
cd app
flutter run
```

### Windows Smart App Control

Smart App Control blocks programs that are not signed and that Microsoft doesn't know. It blocks the `.exe` launchers that pip creates, so this README always uses `python -m ...` instead. It can also block PyTorch's DLLs, with the error `WinError 4551 ... An Application Control policy has blocked this file`. Microsoft offers no exception for single apps. On a development PC the fix is to turn Smart App Control off: Windows Security → App & browser control → Smart App Control settings. Microsoft Defender Antivirus stays on.

## Privacy

Videos show real people. They never go into this repo: `.gitignore` and a pre-commit hook block videos, frames, labels, datasets and model weights. The analyzer server (Phase 5) deletes uploaded videos after analysis. A clip is used in this README only if everyone in it agreed.

## License and credits

- DidPong is free software under the **GNU AGPL-3.0** ([LICENSE](LICENSE)).
- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) (used from Phase 3) is AGPL-3.0.
- The **OpenTTGames** dataset (used from Phase 3) is CC BY-NC-SA 4.0: non-commercial use only, with credit to its authors.
