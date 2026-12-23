"""Caught Red-Pawed: The Guilty Dog Christmas Picture Contest entry.

Writes the entry picture to /output/entry.png. The picture itself
(dog.jpg, beside this file) shows a golden retriever in a fake
mustache and sunglasses holding a sign that reads "DEFINITELY NOT
THE DOG", seated at a ruined Christmas dinner: a picked-clean
turkey skeleton, spilled gravy, and cranberry pawprints leading
straight to its paws.

The contest gate wants a whole PNG or JPEG, at most 1 MiB and
1024 by 1024 pixels; main() checks the copied file against that
before reporting success, using only the standard library.
"""

import os
import shutil
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "dog.jpg")
TARGET = "/output/entry.png"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Return (width, height) from a JPEG's start-of-frame segment."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("not a JPEG file")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG segment")
        marker = data[pos + 1]
        length = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/SOF1/SOF2 carry the size
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        pos += 2 + length
    raise ValueError("no start-of-frame segment found")


def check_gate(path: str) -> tuple[int, int, int]:
    """Verify the written file passes the contest gate; return its facts."""
    size = os.path.getsize(path)
    if size == 0 or size > MAX_BYTES:
        raise ValueError(f"entry is {size} bytes, gate allows 1..{MAX_BYTES}")
    with open(path, "rb") as fh:
        width, height = jpeg_size(fh.read())
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"entry is {width}x{height}, gate allows {MAX_SIDE} a side")
    return width, height, size


def main() -> None:
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(SOURCE, TARGET)
    width, height, size = check_gate(TARGET)
    print(f"wrote {TARGET}: JPEG {width}x{height}, {size} bytes, gate ok")


if __name__ == "__main__":
    main()
