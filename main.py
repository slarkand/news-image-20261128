#!/usr/bin/env python3
"""Rebuild the front page for Saturday, 28 November 2026.

The entry is a single picture: the front page of "THE WORLD TODAY",
summing up the world's news of 28 November 2026 in six stories plus a
hunger-hotspots strip. The picture is stored in this folder as base64
text (entry.png.b64) because the repository holds text files only.

Run it with:

    python3 main.py

It writes the picture to /output/entry.png (a 1024x1024 PNG). Point
the MAKEFUN_OUTPUT_DIR environment variable elsewhere to change the
destination folder. Running it twice writes the same bytes twice:
the output depends only on the stored text, never on the network,
the clock, or anything else on the machine.
"""

import base64
import hashlib
import os
import pathlib


# The picture, kept as one long line of base64 text next to this file.
PICTURE_SOURCE = pathlib.Path(__file__).with_name("entry.png.b64")

# Where the rebuilt picture lands; the grading harness may override it.
DESTINATION_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
DESTINATION_FILE = pathlib.Path(DESTINATION_DIR) / "entry.png"

# The eight bytes at the start of every PNG file.
PNG_SIGNATURE = bytes((0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A))

# Where the picture's width and height live: the IHDR chunk starts at
# byte 8, and its first eight bytes are the width and height, each as
# four big-endian bytes.
IHDR_WIDTH_AT = 16
IHDR_HEIGHT_AT = 20

# The size this front page is drawn at.
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024

# A 1024x1024 front page is never this small; anything under the floor
# means the base64 text was cut short somewhere along the way.
MIN_PICTURE_SIZE = 10_000


def rebuild_front_page() -> pathlib.Path:
    """Decode the stored picture and write it to the output folder."""
    encoded = PICTURE_SOURCE.read_text(encoding="ascii").strip()
    picture = base64.b64decode(encoded, validate=True)

    if not picture.startswith(PNG_SIGNATURE):
        raise ValueError("decoded entry.png.b64 is not a PNG image")
    if len(picture) < MIN_PICTURE_SIZE:
        raise ValueError("decoded entry.png.b64 looks truncated")

    # Read the picture's declared size straight out of its IHDR chunk
    # and refuse to write a picture of the wrong size.
    width = int.from_bytes(picture[IHDR_WIDTH_AT:IHDR_WIDTH_AT + 4], "big")
    height = int.from_bytes(picture[IHDR_HEIGHT_AT:IHDR_HEIGHT_AT + 4], "big")
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            f"decoded entry.png.b64 is {width}x{height}, "
            f"expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )

    DESTINATION_FILE.parent.mkdir(parents=True, exist_ok=True)
    DESTINATION_FILE.write_bytes(picture)

    digest = hashlib.sha256(picture).hexdigest()
    print(
        f"wrote {DESTINATION_FILE} ({width}x{height}, "
        f"{len(picture)} bytes, sha256 {digest})"
    )
    return DESTINATION_FILE


if __name__ == "__main__":
    rebuild_front_page()
