"""Entry point para `python -m ascii_cam`."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
