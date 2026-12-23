"""Copy the original JPEG unchanged to the make.fun entry.png path."""

import os
from pathlib import Path
import shutil

SOURCE = Path(__file__).resolve().with_name("guiltydog.jpg")
MAX_BYTES = 1024 * 1024


def main():
    assert SOURCE.is_file(), SOURCE
    assert 0 < SOURCE.stat().st_size <= MAX_BYTES, "Expected a nonempty image up to 1 MiB"
    output = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")) / "entry.png"
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, output)
    os.chmod(output, 0o644)


if __name__ == "__main__":
    main()
