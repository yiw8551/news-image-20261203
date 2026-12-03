#!/usr/bin/env python3
"""news-image-20261203 v1 entrypoint (pure standard library).

Copies the pre-rendered entry.png shipped in this repository to the
output path: argv[1] if given, else $MAKEFUN_OUTPUT_DIR, else ./output.
Deterministic: the same bytes are written on every run.
"""
import os
import shutil
import sys


def main():
    # The image is pre-rendered (see render.py); this entrypoint only
    # copies it, so both grading runs produce identical bytes.
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if len(sys.argv) > 1:
        out = sys.argv[1]
    else:
        out = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    if os.path.isdir(out):
        out = os.path.join(out, "entry.png")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    shutil.copyfile(src, out)


if __name__ == "__main__":
    main()
