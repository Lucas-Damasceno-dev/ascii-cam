"""Testes do conversor — puros, sem câmera, CI-safe."""

import numpy as np
import pytest

from ascii_cam.converter import CHARSETS, frame_to_ascii, resize_frame


def _solid_frame(h: int, w: int, bgr: tuple[int, int, int]) -> np.ndarray:
    return np.full((h, w, 3), bgr, dtype=np.uint8)


def test_resize_keeps_aspect_ratio():
    frame = _solid_frame(200, 400, (0, 0, 0))
    resized = resize_frame(frame, cols=100)
    # chars ~2x mais altos que largos → fator 0.5 na altura
    assert resized.shape[1] == 100
    assert resized.shape[0] == 25  # 100 * (200/400) * 0.5


def test_resize_never_zero_rows():
    frame = _solid_frame(1, 1000, (0, 0, 0))
    resized = resize_frame(frame, cols=50)
    assert resized.shape[0] >= 1


def test_dark_pixel_maps_to_first_char():
    frame = _solid_frame(10, 10, (0, 0, 0))  # preto
    out = frame_to_ascii(frame, cols=10, charset="standard")
    assert out == "\n".join([CHARSETS["standard"][0] * 10] * 5)


def test_bright_pixel_maps_to_last_char():
    frame = _solid_frame(10, 10, (255, 255, 255))  # branco
    out = frame_to_ascii(frame, cols=10, charset="standard")
    assert out == "\n".join([CHARSETS["standard"][-1] * 10] * 5)


def test_binary_charset():
    frame = _solid_frame(10, 10, (0, 0, 0))
    out = frame_to_ascii(frame, cols=10, charset="binary")
    assert set(out.replace("\n", "")) == {"0"}


def test_blocks_charset():
    frame = _solid_frame(10, 10, (255, 255, 255))
    out = frame_to_ascii(frame, cols=10, charset="blocks")
    assert set(out.replace("\n", "")) == {"█"}


def test_invert_flips_mapping():
    dark = frame_to_ascii(_solid_frame(10, 10, (0, 0, 0)), cols=10, invert=False)
    inverted = frame_to_ascii(_solid_frame(10, 10, (0, 0, 0)), cols=10, invert=True)
    assert dark == "\n".join([CHARSETS["standard"][0] * 10] * 5)
    assert inverted == "\n".join([CHARSETS["standard"][-1] * 10] * 5)


def test_unknown_charset_raises():
    with pytest.raises(ValueError):
        frame_to_ascii(_solid_frame(10, 10, (0, 0, 0)), charset="nope")


def test_gradient_frame_shape_and_mapping():
    # frame sintético: gradiente horizontal escuro → claro
    h, w = 40, 80
    x = np.linspace(0, 255, w, dtype=np.uint8)
    frame = np.repeat(x[np.newaxis, :, np.newaxis], h, axis=0)
    frame = np.repeat(frame, 3, axis=2)
    out = frame_to_ascii(frame, cols=40)
    lines = out.split("\n")
    assert len(lines) == 10  # 40 * (40/80) * 0.5
    assert all(len(line) == 40 for line in lines)
    # esquerda escura → primeiro char; direita clara → último
    assert lines[0][0] == CHARSETS["standard"][0]
    assert lines[0][-1] == CHARSETS["standard"][-1]
