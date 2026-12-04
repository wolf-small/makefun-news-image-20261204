#!/usr/bin/env python3
"""Entrypoint for make.fun news-image-20261204.

Copies the pre-rendered news card (entry.png, drawn at build time by
render_card.py) to the grader's output directory as entry.png.
Standard library only; deterministic: every run writes the same bytes.
"""

import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(ROOT, "entry.png")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    with open(SOURCE, "rb") as f:
        data = f.read()
    # Fresh write (never chmod/rename the output directory itself), then pin
    # the file mode to 0644 so the artifact is readable however the sandbox
    # umask is set, and verify the byte count landed whole.
    with open(dest, "wb") as f:
        f.write(data)
    os.chmod(dest, 0o644)
    if os.path.getsize(dest) != len(data):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
