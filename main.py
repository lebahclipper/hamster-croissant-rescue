#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Hamster vs. Croissant: The Wordless Rescue.

A tiny determined hamster drags a gigantic croissant across a cozy
kitchen counter -- told entirely without words. This script copies the
bundled ``entry.png`` artwork to ``/output/entry.png`` (override the
directory with the ``OUTPUT_DIR`` environment variable) after checking
that the image satisfies the bounty constraints: PNG format, at most
1024x1024 pixels and at most 1 MiB.
"""

from __future__ import annotations

import os
import shutil
import struct
from dataclasses import dataclass
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_DIMENSION = 1024
MAX_BYTES = 1024 * 1024
SOURCE_NAME = "entry.png"
DEFAULT_OUTPUT_DIR = "/output"


@dataclass(frozen=True)
class ImageInfo:
    """Minimal facts about the bundled PNG, read from its IHDR chunk."""

    width: int
    height: int
    size_bytes: int


def read_png_info(path: Path) -> ImageInfo:
    """Parse the PNG header without any third-party dependency."""
    data = path.read_bytes()
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError(f"{path} is not a PNG file")
    # IHDR is the first chunk: 8-byte signature, 4-byte length,
    # 4-byte type, then width and height as big-endian uint32.
    if data[12:16] != b"IHDR":
        raise ValueError(f"{path} has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return ImageInfo(width=width, height=height, size_bytes=len(data))


def validate(info: ImageInfo) -> None:
    """Enforce the bounty limits before publishing the image."""
    if info.width > MAX_DIMENSION or info.height > MAX_DIMENSION:
        raise ValueError(
            f"image is {info.width}x{info.height}, limit is "
            f"{MAX_DIMENSION}x{MAX_DIMENSION}"
        )
    if info.size_bytes > MAX_BYTES:
        raise ValueError(
            f"image is {info.size_bytes} bytes, limit is {MAX_BYTES}"
        )


def resolve_output_dir() -> Path:
    """Return the output directory, honouring the OUTPUT_DIR override."""
    return Path(os.environ.get("OUTPUT_DIR", DEFAULT_OUTPUT_DIR))


def publish(source: Path, output_dir: Path) -> Path:
    """Copy the validated artwork into the output directory."""
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / SOURCE_NAME
    shutil.copyfile(source, destination)
    return destination


def main() -> None:
    source = Path(__file__).resolve().parent / SOURCE_NAME
    if not source.is_file():
        raise FileNotFoundError(f"bundled artwork missing: {source}")
    info = read_png_info(source)
    validate(info)
    destination = publish(source, resolve_output_dir())
    print(
        f"Wrote {destination} "
        f"({info.width}x{info.height}, {info.size_bytes} bytes)"
    )


if __name__ == "__main__":
    main()
