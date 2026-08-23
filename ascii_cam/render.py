"""Renderização ANSI do buffer ASCII.

Escreve um buffer único por frame (cursor home + conteúdo + clear até o fim)
para evitar flicker.
"""

from __future__ import annotations

import numpy as np

RESET = "\x1b[0m"
CURSOR_HOME = "\x1b[H"
CLEAR_TO_END = "\x1b[J"


def rgb_to_xterm256(r: int, g: int, b: int) -> int:
    """Aproxima cor RGB para índice xterm-256."""
    if r == g == b:
        # escala de cinza: 16 (preto) e 231 (branco) ficam fora; 232..255 no meio
        if r < 8:
            return 16
        if r > 248:
            return 231
        return 232 + round((r - 8) / 247 * 23)

    def cube(c: int) -> int:
        return round(c / 255 * 5)

    return 16 + 36 * cube(r) + 6 * cube(g) + cube(b)


def render_frame(
    ascii_frame: str,
    frame: np.ndarray | None = None,
    color: bool = False,
    invert: bool = False,
) -> str:
    """Monta buffer ANSI único para o frame.

    color=True: cada caractere recebe a cor média do bloco correspondente
    (foreground). invert=True troca para background (bloco colorido).
    """
    if not color or frame is None:
        body = ascii_frame
    else:
        lines = ascii_frame.split("\n")
        h, w = frame.shape[:2]
        rows = len(lines)
        cols = len(lines[0]) if lines else 0
        out_lines: list[str] = []
        for i, line in enumerate(lines):
            y0 = i * h // rows
            y1 = (i + 1) * h // rows
            out_chars: list[str] = []
            for j, ch in enumerate(line):
                x0 = j * w // cols
                x1 = (j + 1) * w // cols
                block = frame[y0:y1, x0:x1]
                b, g, r = block.reshape(-1, 3).mean(axis=0)
                code = rgb_to_xterm256(int(r), int(g), int(b))
                if invert:
                    out_chars.append(f"\x1b[48;5;{code}m ")
                else:
                    out_chars.append(f"\x1b[38;5;{code}m{ch}")
            out_lines.append("".join(out_chars))
        body = "\n".join(out_lines)
    return f"{CURSOR_HOME}{body}{CLEAR_TO_END}{RESET}"
