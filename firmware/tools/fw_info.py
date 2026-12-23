#!/usr/bin/env python3
"""Basic static inspection of the 64 KB SN32F248/248B stock firmware images.

No third-party dependencies.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import struct
from pathlib import Path

HID_DESCRIPTOR_PATTERNS = {
    "keyboard_page_usage": bytes.fromhex("05010906a101"),
    "mouse_page_usage": bytes.fromhex("05010902a101"),
    "vendor_ff00": bytes.fromhex("0600ff0901"),
    "vendor_ff00_2": bytes.fromhex("06ff000901"),
}


def u16_strings(data: bytes, min_len: int = 4) -> list[tuple[int, str]]:
    out = []
    for m in re.finditer(rb"(?:[\x20-\x7e]\x00){%d,}" % min_len, data):
        out.append((m.start(), m.group().decode("utf-16le", "ignore")))
    return out


def arm_vectors(data: bytes):
    if len(data) < 64:
        return None
    words = struct.unpack_from("<16I", data, 0)
    return words


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("images", nargs="+", type=Path)
    args = ap.parse_args()

    for path in args.images:
        data = path.read_bytes()
        print("=" * 78)
        print(f"{path}  ({len(data)} bytes)")
        print(f"SHA-256: {hashlib.sha256(data).hexdigest()}")
        print(f"MD5    : {hashlib.md5(data).hexdigest()}")
        print(f"first 32 bytes: {data[:32].hex(' ')}")
        print(f"last  16 bytes: {data[-16:].hex(' ')}")

        vec = arm_vectors(data)
        if vec:
            sp, reset = vec[0], vec[1]
            print(f"vectors: SP=0x{sp:08X} reset=0x{reset:08X}", end="")
            if 0x20000000 <= (sp & 0xFFFF0000) <= 0x20010000 and reset & 1:
                print("  -> plausible ARM Cortex-M vector table")
            else:
                print("  -> not a standard ARM vector table")

        print("HID descriptor candidates:")
        for name, pat in HID_DESCRIPTOR_PATTERNS.items():
            offs = [m.start() for m in re.finditer(re.escape(pat), data)]
            if offs:
                print(f"  {name:18s} " + ", ".join(f"0x{x:04X}" for x in offs))

        us = u16_strings(data)
        if us:
            print("UTF-16 strings (len>=4):")
            for off, text in us[:20]:
                print(f"  0x{off:04X}: {text!r}")

        # any plain strings long enough to be meaningful (>=8 chars)
        ascii_strings = [m.group().decode("latin1") for m in re.finditer(rb"[\x20-\x7e]{8,}", data)]
        if ascii_strings:
            print("ASCII strings (len>=8, first 15):")
            for text in ascii_strings[:15]:
                print(f"  {text!r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
