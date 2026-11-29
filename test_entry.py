"""Local gate checks for the news-image-20261129 entry.

Runs main.py twice into scratch directories and checks the PNG is valid,
within the size/dimension caps, and byte-identical across runs. Also
asserts the story counts the page claims.
"""

import hashlib
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def run_main(out_dir):
    env = dict(os.environ, MAKEFUN_OUTPUT_DIR=out_dir)
    r = subprocess.run([sys.executable, os.path.join(HERE, "main.py")],
                       env=env, capture_output=True, text=True)
    assert r.returncode == 0, "main.py failed: %s" % r.stderr
    return os.path.join(out_dir, "entry.png")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    from PIL import Image

    import main as entry
    assert len(entry.PANELS) == 14, "panels: %d" % len(entry.PANELS)
    assert len(entry.ALSO_ON) == 32, "also-on: %d" % len(entry.ALSO_ON)
    assert entry.TOTAL_STORIES == 46, "total: %d" % entry.TOTAL_STORIES

    with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
        p1, p2 = run_main(d1), run_main(d2)
        s1, s2 = os.path.getsize(p1), os.path.getsize(p2)
        assert s1 <= 1048576, "entry.png too big: %d bytes" % s1
        assert s1 == s2, "runs differ in size: %d vs %d" % (s1, s2)
        h1, h2 = sha256(p1), sha256(p2)
        assert h1 == h2, "runs differ: %s vs %s" % (h1, h2)
        img = Image.open(p1)
        img.load()
        assert img.format == "PNG", "not a PNG: %s" % img.format
        assert img.size == (1024, 1024), "wrong size: %s" % (img.size,)
        print("OK: %d bytes, 1024x1024 PNG, deterministic sha256=%s" % (s1, h1))
        print("OK: 14 panels + 32 also-on = 46 stories")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
