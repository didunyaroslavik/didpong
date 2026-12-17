"""Check that the DidPong analyzer setup works on this machine.

Run it from the repo root, with the venv active:

    python analyzer/tools/check_setup.py

It checks Python, the main libraries, PyTorch and the GPU, ffmpeg, and that
OpenCV can read H.264 and HEVC videos (the Pixel can record both).
On the laptop (no NVIDIA GPU) the GPU checks are skipped with a warning.
"""

import platform
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

# Every check adds one (status, text) pair. Status is OK, INFO, WARN or FAIL.
results: list[tuple[str, str]] = []


def report(status: str, text: str) -> None:
    results.append((status, text))
    print(f"[{status:<4}] {text}")  # f-string, like Dart's '$status'. ":<4" pads to 4 chars.


def check_python() -> None:
    v = sys.version_info
    text = f"Python {v.major}.{v.minor}.{v.micro} ({platform.architecture()[0]})"
    if (v.major, v.minor) >= (3, 12):
        report("OK", text)
    else:
        report("FAIL", text + " - DidPong needs Python 3.12 or newer")


def check_libraries() -> None:
    # Imports are inside the function, so a missing library gives a clear
    # message instead of a crash on line 1.
    try:
        import cv2
        import numpy as np

        import didpong
    except ImportError as error:
        report("FAIL", f"{error}. Run: python -m pip install -e \"analyzer[dev]\"")
        return
    report("OK", f"didpong analyzer {didpong.__version__}")
    report("OK", f"NumPy {np.__version__}")
    report("OK", f"OpenCV {cv2.__version__}")


def check_gpu() -> None:
    try:
        import torch
    except ImportError:
        report("FAIL", "PyTorch is not installed. See README: 'Install PyTorch'.")
        return

    build = f"CUDA {torch.version.cuda}" if torch.version.cuda else "CPU-only build"
    report("OK", f"PyTorch {torch.__version__} ({build})")

    if not torch.cuda.is_available():
        report("WARN", "No CUDA GPU. Fine on the laptop. On the PC: install the CUDA build (see README).")
        return

    gpu = torch.cuda.get_device_properties(0)
    arch = f"sm_{gpu.major}{gpu.minor}"
    memory_gb = gpu.total_memory / 1024**3
    report("OK", f"GPU: {gpu.name}, {memory_gb:.1f} GB, compute capability {gpu.major}.{gpu.minor} ({arch})")
    if arch not in torch.cuda.get_arch_list():
        report("WARN", f"This PyTorch build has no native code for {arch}. RTX 50 cards need CUDA 12.8 or newer.")

    # The real test: do the same math on the CPU and on the GPU, then compare.
    try:
        torch.manual_seed(0)
        a = torch.randn(1024, 1024)
        b = torch.randn(1024, 1024)
        on_cpu = a @ b  # "@" multiplies two matrices
        on_gpu = (a.cuda() @ b.cuda()).cpu()  # copy to the GPU, multiply, copy back
        diff = (on_cpu - on_gpu).abs().max().item()
    except RuntimeError as error:  # e.g. "no kernel image is available for execution on the device"
        report("FAIL", f"GPU math failed: {error}")
        return
    if diff >= 0.1:
        report("FAIL", f"GPU math test: GPU and CPU results differ too much ({diff:.2f})")
        return
    report("OK", f"GPU math test: GPU and CPU agree (largest difference {diff:.1e})")

    cpu_speed = matmul_tflops("cpu", repeats=3)
    gpu_speed = matmul_tflops("cuda", repeats=20)
    report(
        "INFO",
        f"Speed, 4096x4096 matrix multiply: CPU {cpu_speed:.2f} TFLOPS, "
        f"GPU {gpu_speed:.1f} TFLOPS -> the GPU is {gpu_speed / cpu_speed:.0f}x faster",
    )


def matmul_tflops(device: str, repeats: int, n: int = 4096) -> float:
    """Measure matrix multiply speed in TFLOPS (trillion math operations per second)."""
    import torch

    a = torch.randn(n, n, device=device)
    b = torch.randn(n, n, device=device)
    a @ b  # warm-up: the first run is slow because of one-time setup
    if device == "cuda":
        torch.cuda.synchronize()
    start = time.perf_counter()
    for _ in range(repeats):
        a @ b
    if device == "cuda":
        torch.cuda.synchronize()  # the GPU works in the background: wait until it is really done
    seconds = time.perf_counter() - start
    return 2 * n**3 * repeats / seconds / 1e12  # one n x n multiply = 2 * n^3 operations


def find_tool(name: str) -> str | None:
    path = shutil.which(name)  # like `where.exe ffmpeg`: None if it is not on PATH
    if path is None:
        report("FAIL", f"{name} not found. Install: winget install --id Gyan.FFmpeg -e (then open a new terminal)")
        return None
    lines = subprocess.run([path, "-version"], capture_output=True, text=True).stdout.splitlines()
    version = lines[0].split()[2] if lines else "?"  # "ffmpeg version 9.1-full_build-... Copyright ..."
    report("OK", f"{name} {version}")
    return path


def check_video_reading(ffmpeg: str) -> None:
    """Make tiny test videos with ffmpeg, then read them back with OpenCV."""
    import cv2

    frames_expected = 120  # 1 second at 120 fps, like a slow-motion clip
    # "with" deletes the temp folder at the end, even after an error
    # (like try-with-resources in Java).
    with tempfile.TemporaryDirectory() as folder:
        for codec, label in [("libx264", "H.264"), ("libx265", "HEVC / H.265")]:
            video = Path(folder) / f"test-{codec}.mp4"  # pathlib joins paths with "/"
            command = [
                ffmpeg, "-v", "error",
                "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=120:duration=1",
                "-c:v", codec, "-pix_fmt", "yuv420p",
            ]
            if codec == "libx265":
                command += ["-x265-params", "log-level=error"]
            command.append(str(video))
            made = subprocess.run(command, capture_output=True, text=True)
            if made.returncode != 0:
                report("WARN", f"ffmpeg could not make a {label} test video: {made.stderr.strip()[:200]}")
                continue

            capture = cv2.VideoCapture(str(video))
            fps = capture.get(cv2.CAP_PROP_FPS)
            frames_read = 0
            while True:
                ok, _frame = capture.read()  # returns two values at once (a tuple)
                if not ok:
                    break
                frames_read += 1
            capture.release()

            text = f"OpenCV reads {label} video: {frames_read}/{frames_expected} frames, {fps:.0f} fps"
            report("OK" if frames_read == frames_expected else "FAIL", text)  # like Java's a ? b : c


def main() -> int:
    print("DidPong setup check")
    print("-------------------")
    check_python()
    check_libraries()
    check_gpu()
    ffmpeg = find_tool("ffmpeg")
    find_tool("ffprobe")
    if ffmpeg:
        check_video_reading(ffmpeg)

    # A list comprehension: like a Java stream with filter() and map().
    failures = [text for status, text in results if status == "FAIL"]
    warnings = [text for status, text in results if status == "WARN"]
    print()
    if failures:
        print(f"{len(failures)} check(s) FAILED. Fix them, then run this again.")
        return 1
    print("All checks passed." + (f" ({len(warnings)} warning(s))" if warnings else ""))
    return 0


# True only when you run this file directly (like Java's `public static void main`),
# not when another file imports it.
if __name__ == "__main__":
    sys.exit(main())
