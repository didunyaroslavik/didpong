"""Smoke tests: the analyzer package and its main libraries work together.

Run from the repo root:  python -m pytest analyzer
"""

import re

import cv2
import numpy as np
import pytest
import torch

import didpong


def test_version_looks_like_x_y_z():
    assert re.fullmatch(r"\d+\.\d+\.\d+", didpong.__version__)


def test_opencv_and_numpy_find_a_drawn_ball():
    # A video frame is a NumPy array: rows (y) x columns (x) x 3 colors (BGR).
    frame = np.zeros((100, 200, 3), dtype=np.uint8)
    # Draw a white "ball". OpenCV takes points as (x, y)...
    cv2.circle(frame, (150, 40), 5, (255, 255, 255), thickness=-1)
    # ...but NumPy indexes [y, x]. np.nonzero gives the rows and columns of white pixels.
    ys, xs = np.nonzero(frame[:, :, 0])
    # The ball's center is the average position of its pixels (the "centroid").
    # pytest.approx is like JUnit's assertEquals(expected, actual, delta).
    assert xs.mean() == pytest.approx(150, abs=0.5)
    assert ys.mean() == pytest.approx(40, abs=0.5)


# A decorator, like a Java annotation: skip this test when there is no GPU.
@pytest.mark.skipif(not torch.cuda.is_available(), reason="no CUDA GPU (normal on the laptop)")
def test_gpu_math_matches_cpu():
    a = torch.randn(256, 256)
    b = torch.randn(256, 256)
    assert torch.allclose(a @ b, (a.cuda() @ b.cuda()).cpu(), atol=1e-2)
