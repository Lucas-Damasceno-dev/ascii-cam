"""Conversão de frames (numpy BGR) para arte ASCII.

Funções puras: recebem numpy array, devolvem string. Sem I/O, testáveis
sem câmera.
"""

from __future__ import annotations

import cv2
import numpy as np

# Caracteres são ~2x mais altos que largos no terminal → fator 0.5 na altura
# para manter o aspect ratio visual.
ASPECT_FACTOR = 0.5

CHARSETS: dict[str, str] = {
    "standard": " .:-=+*#%@",
    "blocks": "░▒▓█",
    "binary": "01",
}

DEFAULT_CHARSET = "standard"


def resize_frame(frame: np.ndarray, cols: int) -> np.ndarray:
    """Redimensiona frame mantendo aspect ratio (chars ~2x mais altos que largos)."""
    h, w = frame.shape[:2]
    if w == 0 or h == 0:
        raise ValueError("frame vazio: sem dimensões válidas")
    rows = max(1, int(round(cols * (h / w) * ASPECT_FACTOR)))
    return cv2.resize(frame, (cols, rows), interpolation=cv2.INTER_AREA)


def frame_to_ascii(
    frame: np.ndarray,
    cols: int = 120,
    charset: str = DEFAULT_CHARSET,
    invert: bool = False,
) -> str:
    """Converte frame BGR em string ASCII.

    Brilho 0 (escuro) → primeiro char do charset; brilho 255 (claro) → último.
    Com invert=True o mapeamento é invertido.
    """
    if charset not in CHARSETS:
        raise ValueError(f"charset desconhecido: {charset!r}")
    if cols < 1:
        raise ValueError("cols deve ser >= 1")

    resized = resize_frame(frame, cols)
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)

    chars = np.array(list(CHARSETS[charset]))
    n = len(chars)
    # arredonda para o char mais próximo (floor deixaria o último char inalcançável)
    indices = ((gray.astype(np.uint16) * (n - 1) + 127) // 255).astype(np.uint8)
    if invert:
        indices = (n - 1) - indices

    lines = chars[indices]  # shape (rows, cols), dtype <U1
    return "\n".join("".join(row) for row in lines)
