#!/usr/bin/env python3
"""Shiba Barista Latte Art Sprint — entry program.

Writes ONE image of a focused Shiba Inu barista pouring latte art into
a ceramic cup to /output/entry.png, plus a short description to
/output/entry.txt.

The picture (a Shiba in a green apron and red bow tie, leaning over a
wooden cafe counter, pouring a thin milk stream from a steel pitcher
into a white ceramic cup where a heart blooms in the coffee, steam
curling up, a "SHIBA CAFE - LATTE ART" chalkboard behind) was drawn in
code and is bundled with this program as entry.png.

This entrypoint uses only the Python standard library: it copies the
bundled entry.png to /output/entry.png and verifies its sha256 digest,
so the program runs on any plain Python 3 install with no third-party
packages. The output is byte-identical on every run.
"""

import hashlib
import os
import shutil
import struct
import sys

# The bundled artwork, shipped next to this script.
SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

OUT_IMAGE = "/output/entry.png"
OUT_TEXT = "/output/entry.txt"

# sha256 of the bundled 1024x1024 PNG.
EXPECTED_SHA256 = "19c9ce06e484282e4138f9695aa08c05d5fbabd6bf460d42535d2470f673b7c5"

DESCRIPTION = (
    "A focused Shiba Inu barista in a green apron and red bow tie pours "
    "latte art from a steel pitcher into a white ceramic cup on a wooden "
    "cafe counter; a heart blooms in the coffee as steam curls up, and a "
    "chalkboard behind reads SHIBA CAFE - LATTE ART."
)

# The first 8 bytes of every PNG file.
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_png_signature(path):
    """Return True only if the file starts with the PNG signature."""
    with open(path, "rb") as f:
        return f.read(8) == PNG_SIGNATURE


def check_png_dimensions(path):
    """Return (width, height) from the PNG IHDR, or None if unreadable."""
    with open(path, "rb") as f:
        header = f.read(33)
    if len(header) < 33 or header[:8] != PNG_SIGNATURE:
        return None
    if header[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    if not os.path.isfile(SOURCE):
        print(f"error: bundled artwork not found: {SOURCE}", file=sys.stderr)
        return 1
    if not check_png_signature(SOURCE):
        print(f"error: bundled artwork is not a PNG file: {SOURCE}",
              file=sys.stderr)
        return 1
    dimensions = check_png_dimensions(SOURCE)
    if dimensions != (1024, 1024):
        print(f"error: bundled artwork is not 1024x1024: {dimensions}",
              file=sys.stderr)
        return 1
    source_digest = sha256_file(SOURCE)
    if source_digest != EXPECTED_SHA256:
        print(
            f"error: bundled artwork sha256 mismatch:\n"
            f"  expected: {EXPECTED_SHA256}\n"
            f"  actual:   {source_digest}",
            file=sys.stderr,
        )
        return 1

    os.makedirs(os.path.dirname(OUT_IMAGE), exist_ok=True)
    shutil.copyfile(SOURCE, OUT_IMAGE)

    digest = sha256_file(OUT_IMAGE)
    if digest != EXPECTED_SHA256:
        print(
            f"error: output sha256 mismatch after copy:\n"
            f"  expected: {EXPECTED_SHA256}\n"
            f"  actual:   {digest}",
            file=sys.stderr,
        )
        return 1

    with open(OUT_TEXT, "w", encoding="utf-8") as f:
        f.write(DESCRIPTION + "\n")

    print(f"Wrote {OUT_IMAGE} (1024x1024)")
    print(f"Wrote {OUT_TEXT}")
    print(f"sha256: {digest}")
    print(DESCRIPTION)
    return 0


if __name__ == "__main__":
    sys.exit(main())
