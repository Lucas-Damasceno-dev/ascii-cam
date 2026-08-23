"""Wrapper de captura de webcam via OpenCV."""

from __future__ import annotations

import cv2


class CameraError(RuntimeError):
    """Erro ao abrir ou ler frames da câmera."""


class Camera:
    """Encapsula cv2.VideoCapture com erro claro quando não há câmera."""

    def __init__(self, device: int = 0) -> None:
        self.device = device
        self.cap = cv2.VideoCapture(device)
        if not self.cap.isOpened():
            self.cap.release()
            raise CameraError(
                f"Não foi possível abrir a câmera (device {device}). "
                "Verifique se a webcam está conectada e se não está em uso "
                "por outro aplicativo."
            )

    def read(self):
        """Lê um frame. Levanta CameraError se a leitura falhar."""
        ok, frame = self.cap.read()
        if not ok or frame is None:
            raise CameraError("Falha ao ler frame da câmera.")
        return frame

    def release(self) -> None:
        """Libera o device de vídeo."""
        self.cap.release()
