"""Copy the original JPEG unchanged to the make.fun entry.png path."""

import os
from pathlib import Path
import struct

SOURCE = Path(__file__).resolve().with_name("guiltydog.jpg")
MAX_BYTES = 1024 * 1024


def validate_jpeg(data):
    if not data.startswith(b"\xff\xd8") or not data.endswith(b"\xff\xd9"):
        raise ValueError("Expected JPEG start and end markers")

    # Skip metadata by segment length so embedded thumbnails are ignored.
    pos = 2
    while pos < len(data) and data[pos] == 0xff:
        while pos < len(data) and data[pos] == 0xff:
            pos += 1
        if pos + 3 > len(data):
            break
        marker = data[pos]
        pos += 1
        if marker in (0xda, 0xd9):  # Start of scan or end of image
            break
        length = struct.unpack_from(">H", data, pos)[0]
        if length < 2 or pos + length > len(data) - 2:
            break
        if marker in (0xc0, 0xc1, 0xc2):  # Sequential or progressive frame
            if length < 11 or length != 8 + 3 * data[pos + 7]:
                break
            height, width = struct.unpack_from(">HH", data, pos + 3)
            if (width, height) != (1024, 1024):
                raise ValueError(f"Expected 1024x1024 JPEG, got {width}x{height}")
            return
        pos += length
    raise ValueError("Missing or invalid JPEG frame header")


def main():
    with SOURCE.open("rb") as source:
        data = source.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Expected an image up to 1 MiB")
    validate_jpeg(data)
    output = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")) / "entry.png"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(data)
    os.chmod(output, 0o644)


if __name__ == "__main__":
    main()
