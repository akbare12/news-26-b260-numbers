"""Entry point for news-image-20261126 (b260, Trio B).

Copies the pre-rendered front page (entry.png, drawn at build time by
gen.py with Pillow) into the grader's output directory. Standard library
only: the grader runs with no third-party packages installed, so this file
imports nothing but os and shutil. The copy goes straight to the final
destination with shutil.copyfile, which keeps the file readable (mode
0644) for every user the grader runs as. No temp files, no rename.
"""

import os
import shutil


def _output_path():
    """Final destination: <MAKEFUN_OUTPUT_DIR>/entry.png (default out/)."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    return os.path.join(out_dir, "entry.png")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    dst = _output_path()
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)


if __name__ == "__main__":
    main()
