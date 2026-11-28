#!/usr/bin/env python3
"""news-image-20261127 entry point.

Copies the pre-rendered front page (entry.png: a one-image summary of the
world's news of Friday 27 November 2026) into the directory the harness
points at with MAKEFUN_OUTPUT_DIR, falling back to /output.
Standard library only, no network. Deterministic: the published file is a
byte-for-byte copy of the bundled entry.png, so repeated runs agree.
"""

from pathlib import Path
import hashlib
import os as _os

HERE = Path(__file__).resolve().parent
BUNDLED = HERE / "entry.png"


def _digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def publish():
    dest_dir = Path(_os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / "entry.png"
    payload = BUNDLED.read_bytes()
    dest.write_bytes(payload)
    dest.chmod(0o644)
    assert _digest(dest) == _digest(BUNDLED), "published entry.png differs from bundled copy"
    return len(payload)


if __name__ in ("__main__",):
    print("published entry.png bytes:", publish())
