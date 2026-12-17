# DidPong

Table tennis video analysis: a **Python analyzer** on a Windows PC + a **Flutter app** on Android.
**Read `SPEC.md` before any work.** It is the source of truth for features, rules and phases.

## About the developer
- A CS student who wants to work in **cybersecurity / cloud security**. Built a Flutter app (Didaily) with Claude Code before.
- Knows **Java** well, **Flutter/Dart** basics, **Python a little**. New to AI / computer vision.
- Goals: **learn AI / computer vision**, have fun with friends, build a **portfolio** project.
- Works on a **Windows PC** (RTX 5060, used for training and for the server) and a **laptop** (AMD GPU, no CUDA). Both sync through GitHub.
- Phone: **Pixel 9 Pro XL**.

## How to work
- Use **simple English**: short sentences, simple words, concrete examples.
- **Learn while building.** Write the code, then explain *what* changed, *which files*, and *why*, in a few simple sentences.
- **Python:** explain a Python feature the first time you use it, and compare it with Java or Dart.
- **AI / CV ideas:** before using a new idea (frame difference, labels, training vs inference, train/validation split, overfitting, precision/recall, heatmap, Kalman filter, homography…), explain it in 2–4 simple sentences with an example. Understanding beats magic.
- **Security:** when you make a security or privacy choice, say in one line what it protects against.
- **One phase at a time** (SPEC.md §9). At the end of a phase: show how to run and see the result, summarize, add 3–5 lines to `docs/LEARNING.md`, commit, then **wait for the developer's OK**.
- When you need new videos or labels, say exactly what to record or label, and why.
- Give commands for **PowerShell**.

## Tech stack
- **Analyzer (PC):** a Python version that PyTorch and Ultralytics support (3.12 is a safe choice), in a venv. OpenCV, NumPy, PyTorch with CUDA, Ultralytics YOLO (Phase 3), FastAPI + Uvicorn (Phase 5), pytest. ffmpeg/ffprobe installed on the PC.
- **App:** Flutter + Dart. Reuse Didaily's patterns (state management, folder layout, local database) where they fit, so the code looks familiar. Ask the developer where the Didaily code is.
- **Data:** OpenTTGames (side-view table tennis, 120 fps, marked bounces, net hits and ball positions) plus the developer's own labeled clips. Extended OpenTTGames adds shot types (useful in Phase 11).
- Before adding a package, check that it's maintained and read its current docs. Don't guess APIs.

## Repo layout
```
didpong/
  CLAUDE.md  SPEC.md  README.md  LICENSE
  analyzer/     Python: video, detect, track, events, pipeline, server, tools, tests
  app/          Flutter app
  docs/         video-format.md, LEARNING.md
  data/         NOT in git: videos, frames, labels, datasets
  models/       NOT in git: trained weights
```
- Keep the tracking/shot/rally logic **separate from the model**, with clear inputs and outputs, so it can move to the phone later (Phase 12).
- Use `pathlib` for paths, so the analyzer also runs on Linux.

## Rules
- **Public repo from day 1. Never commit:** videos, frames, datasets, labels, model weights, tokens, `.env`, keystore files. Set up `.gitignore` in Phase 0, plus a pre-commit secret scan (e.g. gitleaks) and a big-file check. Check `git status` before every commit.
- **Privacy:** videos show friends' faces. Don't upload them to cloud tools (label locally). Use a clip in the README or for training only if the people in it agreed.
- **Licenses:** OpenTTGames is **CC BY-NC-SA 4.0** (non-commercial, give credit). Ultralytics YOLO is **AGPL-3.0**. Both are fine for a free, open-source project. Explain what this means when choosing the repo license in Phase 0.
- The **results JSON** (SPEC.md §6) is the contract between analyzer and app. Change both sides together and bump `schemaVersion`.
- **Tests:** unit tests for the tracking, shot and rally logic (small made-up ball paths with known answers) and for reading the JSON in the app. An `eval` script for real clips.
- Small git commits with clear messages.

## Known gotchas
- **RTX 5060** needs a PyTorch build with **CUDA 12.8 or newer**. Check `torch.cuda.is_available()` and run a tiny GPU test.
- **Pixel slow-motion files:** check the real fps, timestamps, rotation and codec with `ffprobe`. OpenCV can report the wrong fps or ignore rotation. If it can't read HEVC, convert with ffmpeg or set the Pixel camera to H.264.
- **A ball in the air is not on the table plane.** The 4-corner homography is exact only for points on the table (bounces). For left/right side and shots, the image's x-direction is enough.
- **Android blocks plain HTTP** by default. Allow it as narrowly as possible for the PC, and explain the trade-off.
- **Big files:** stream uploads on both sides. The Android picker may copy the video to a cache: delete the copy after upload.
- **Windows Firewall** blocks the server: allow it on Private networks only. The PC's IP can change, so the app has a Test connection button.
- **Trail sync:** in Phase 6, test early that the trail stays in sync with the video player (position updates can be coarse). If needed, try another video player package.
- **Coordinates:** the video is shown scaled and maybe with black bars. Convert carefully between screen taps / drawing and video pixels.
- **Release signing:** keystore and `key.properties` in `.gitignore`. Remind the developer to back up the keystore.
- **Smart App Control** (Windows) blocks unsigned programs and DLLs: pip's `.exe` launchers and PyTorch's DLLs. It is off on the PC. Always run Python tools as `python -m ...` (pip, pytest, pre_commit). If the laptop has it on, the same problem appears there.
- **Android NDK:** the new Android CLI can't auto-install the NDK during a Gradle build (`ndk;x.y.z` gets split on Windows). Install it by hand: `android sdk install ndk/<version>` (in `cmdline-tools\latest\bin`).

## Current status
Phase: 0 (setup) done on 2026-12-17. Next: Phase 1 (Videos 101), after the developer's OK. Update this line at the end of each phase.
