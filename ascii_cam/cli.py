"""CLI do ascii-cam."""

from __future__ import annotations

import argparse
import sys
import time
from datetime import datetime

import cv2

from .capture import Camera, CameraError
from .converter import CHARSETS, frame_to_ascii
from .render import RESET, render_frame


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ascii-cam",
        description="Webcam → ASCII art em tempo real no terminal.",
    )
    parser.add_argument(
        "--device",
        type=int,
        default=0,
        help="índice do device de vídeo (default: 0)",
    )
    parser.add_argument(
        "--cols",
        type=int,
        default=120,
        help="largura em colunas de caracteres (default: 120)",
    )
    parser.add_argument(
        "--charset",
        choices=list(CHARSETS),
        default="standard",
        help="charset de mapeamento de brilho (default: standard)",
    )
    parser.add_argument(
        "--color",
        dest="color",
        action="store_true",
        help="ativa cor ANSI 256 (cor média do bloco)",
    )
    parser.add_argument(
        "--no-color",
        dest="color",
        action="store_false",
        help="desativa cor (default)",
    )
    parser.set_defaults(color=False)
    parser.add_argument(
        "--invert",
        action="store_true",
        help="inverte mapeamento de brilho e fundo/letra",
    )
    parser.add_argument(
        "--fps",
        type=int,
        default=30,
        help="limite de frames por segundo (default: 30)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cols < 1:
        print("erro: --cols deve ser >= 1", file=sys.stderr)
        return 2
    if args.fps < 1:
        print("erro: --fps deve ser >= 1", file=sys.stderr)
        return 2

    try:
        cam = Camera(args.device)
    except CameraError as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1

    interval = 1.0 / args.fps
    paused = False
    print("ascii-cam: q=sair p=pausar s=screenshot", file=sys.stderr)
    try:
        while True:
            start = time.monotonic()
            frame = cam.read()
            if not paused:
                ascii_frame = frame_to_ascii(
                    frame, cols=args.cols, charset=args.charset, invert=args.invert
                )
                sys.stdout.write(
                    render_frame(
                        ascii_frame, frame, color=args.color, invert=args.invert
                    )
                )
                sys.stdout.flush()

            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), 27):  # q ou ESC
                break
            if key == ord("p"):
                paused = not paused
            if key == ord("s"):
                ts = datetime.now().strftime("%Y%m%d-%H%M%S")
                path = f"ascii-cam-{ts}.png"
                cv2.imwrite(path, frame)
                print(f"\nscreenshot salvo: {path}", file=sys.stderr)

            elapsed = time.monotonic() - start
            sleep = interval - elapsed
            if sleep > 0:
                time.sleep(sleep)
    except CameraError as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        pass
    finally:
        cam.release()
        sys.stdout.write(f"{RESET}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
