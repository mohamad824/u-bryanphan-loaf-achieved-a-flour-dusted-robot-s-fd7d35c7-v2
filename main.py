"""Loaf Achieved — flour-bag aftermath variant.

Publishes the approved artwork beside this script to the output
folder, keeping a local fallback for plain desktop runs.
"""

import shutil
from pathlib import Path


def publish() -> Path:
    source = Path(__file__).resolve().parent / "artwork.png"
    if not source.exists():
        raise SystemExit("artwork.png is missing beside main.py")

    # Guard the gate before publishing: PNG magic bytes, square
    # canvas no larger than 1024x1024 (read from the IHDR chunk),
    # and a file size within one mebibyte.
    header = source.read_bytes()[:24]
    if header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        raise SystemExit("artwork.png is not a valid PNG")
    width = int.from_bytes(header[16:20], "big")
    height = int.from_bytes(header[20:24], "big")
    if width != height or width > 1024:
        raise SystemExit(f"artwork.png must be square and <=1024px, got {width}x{height}")
    if source.stat().st_size > 1024 * 1024:
        raise SystemExit("artwork.png exceeds the 1 MiB gate")

    for target in (Path("/output/entry.png"), Path.cwd() / "entry.png"):
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            return target
        except OSError:
            continue
    raise SystemExit("could not write entry.png anywhere")


if __name__ == "__main__":
    written = publish()
    print(f"First sourdough presented: {written} ({written.stat().st_size} bytes)")
