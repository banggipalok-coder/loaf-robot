#!/usr/bin/env python3
"""Validate the committed entry.png and copy it byte-for-byte to the output dir.

Stdlib only (the grader has no Pillow). Checks: PNG signature, IHDR
dimensions <= 1024x1024, file size <= 1 MiB. Output dir: $MAKEFUN_OUTPUT_DIR,
else /output if present, else ./output (absolute). Verifies SHA-256 of the
copy matches the source. Prints RESULT: PASS/FAIL, exits 0/1.
Never writes into the script directory itself.
"""
import hashlib
import os
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_DIM = 1024
MAX_SIZE = 1024 * 1024  # 1 MiB


def fail(reason):
    print(f"FAIL: {reason}")
    print("RESULT: FAIL")
    return 1


def main():
    script_dir = Path(__file__).resolve().parent
    src = script_dir / "entry.png"

    if not src.is_file():
        return fail(f"entry.png not found next to main.py: {src}")

    data = src.read_bytes()
    size = len(data)
    if size > MAX_SIZE:
        return fail(f"entry.png is {size} bytes, over the 1 MiB limit")
    if size < 33 or data[:8] != PNG_SIGNATURE:
        return fail("entry.png does not start with the PNG signature")
    if data[12:16] != b"IHDR":
        return fail("entry.png first chunk is not IHDR")
    width, height = struct.unpack(">II", data[16:24])
    if width == 0 or height == 0 or width > MAX_DIM or height > MAX_DIM:
        return fail(f"IHDR dimensions {width}x{height} exceed {MAX_DIM}x{MAX_DIM}")

    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        out_dir = Path(env_dir).expanduser().resolve()
    elif Path("/output").is_dir():
        out_dir = Path("/output")
    else:
        out_dir = (Path.cwd() / "output").resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    dst = out_dir / "entry.png"
    dst.write_bytes(data)

    src_hash = hashlib.sha256(data).hexdigest()
    dst_hash = hashlib.sha256(dst.read_bytes()).hexdigest()
    if src_hash != dst_hash:
        return fail(f"SHA-256 mismatch: source {src_hash} != copy {dst_hash}")

    print(f"entry.png: {width}x{height}, {size} bytes")
    print(f"copied to {dst} (SHA-256 {src_hash})")
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
