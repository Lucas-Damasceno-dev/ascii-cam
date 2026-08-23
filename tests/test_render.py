"""Testes do renderizador ANSI — sem câmera, CI-safe."""

import numpy as np

from ascii_cam.render import (
    CLEAR_TO_END,
    CURSOR_HOME,
    RESET,
    render_frame,
    rgb_to_xterm256,
)


def test_rgb_to_xterm256_black():
    assert rgb_to_xterm256(0, 0, 0) == 16


def test_rgb_to_xterm256_white():
    assert rgb_to_xterm256(255, 255, 255) == 231


def test_rgb_to_xterm256_gray():
    code = rgb_to_xterm256(128, 128, 128)
    assert 232 <= code <= 255


def test_rgb_to_xterm256_red():
    # BGR (0, 0, 255) = vermelho puro → cubo r=5 → 16 + 36*5 = 196
    assert rgb_to_xterm256(255, 0, 0) == 196


def test_render_no_color():
    out = render_frame("ab\ncd", color=False)
    assert out == f"{CURSOR_HOME}ab\ncd{CLEAR_TO_END}{RESET}"


def test_render_color_uses_fg():
    frame = np.full((4, 4, 3), (0, 0, 255), dtype=np.uint8)  # vermelho BGR
    out = render_frame("ab", frame, color=True)
    assert "\x1b[38;5;" in out
    assert "\x1b[48;5;" not in out


def test_render_color_invert_uses_bg():
    frame = np.full((4, 4, 3), (0, 0, 255), dtype=np.uint8)
    out = render_frame("ab", frame, color=True, invert=True)
    assert "\x1b[48;5;" in out
    assert "\x1b[38;5;" not in out
