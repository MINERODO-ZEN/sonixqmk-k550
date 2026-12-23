#!/usr/bin/env python3
"""Decode the K550RGB-1 stock-firmware key matrix tables.

Firmware facts derived from static analysis (V0110 image, same layout in V0115):

* Switch matrix: 21 columns x 8 rows (row bits 0..7).
  - rows 0..5 exist on all 21 columns (126 positions)
  - rows 6..7 exist only on columns 7..20 (28 positions)
  - total 154 positions; unused ones hold disabled entries
* Main table:    21 * 6 entries x 3 bytes. Index = col * 6 + row.
    entry = [type, b1, b2]
      type 0x02, b1 0x02 -> HID keyboard usage b2 (b2 == 0 means disabled)
      type 0x02, b1 0x01 -> keyboard modifier bitmask b2
      type 0x00, b1 0, b2 0 -> empty
* Extra table:   (21 - 7) * 2 = 28 entries x 3 bytes.
  Index = (col - 7) * 2 + (row - 6).
      type 0x03 -> HID consumer usage = b1 | (b2 << 8)
      type 0x05 -> vendor special function (lighting/profile/etc.)
      type 0x06 -> G-key / macro function code (0x12..0x1D = G1..G12, 0x11 = REC)
* Disabled keyboard entry = 02 00 00 (type 2, b1=0, b2=0).

The tables are located by searching for the start of the main table:
    02 02 29  02 02 35  02 02 2b  02 02 39   (Esc, F1, Tab, CapsLock)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

HID_KEY_NAMES = {
    0x04: "A", 0x05: "B", 0x06: "C", 0x07: "D", 0x08: "E", 0x09: "F", 0x0A: "G",
    0x0B: "H", 0x0C: "I", 0x0D: "J", 0x0E: "K", 0x0F: "L", 0x10: "M", 0x11: "N",
    0x12: "O", 0x13: "P", 0x14: "Q", 0x15: "R", 0x16: "S", 0x17: "T", 0x18: "U",
    0x19: "V", 0x1A: "W", 0x1B: "X", 0x1C: "Y", 0x1D: "Z",
    0x1E: "1", 0x1F: "2", 0x20: "3", 0x21: "4", 0x22: "5", 0x23: "6", 0x24: "7",
    0x25: "8", 0x26: "9", 0x27: "0", 0x28: "ENTER", 0x29: "ESC", 0x2A: "BSPC",
    0x2B: "TAB", 0x2C: "SPACE", 0x2D: "MINS", 0x2E: "EQL", 0x2F: "LBRC",
    0x30: "RBRC", 0x31: "BSLS", 0x32: "NUHS", 0x33: "SCLN", 0x34: "QUOT",
    0x35: "GRV", 0x36: "COMM", 0x37: "DOT", 0x38: "SLSH", 0x39: "CAPS",
    0x3A: "F1", 0x3B: "F2", 0x3C: "F3", 0x3D: "F4", 0x3E: "F5", 0x3F: "F6",
    0x40: "F7", 0x41: "F8", 0x42: "F9", 0x43: "F10", 0x44: "F11", 0x45: "F12",
    0x46: "PSCR", 0x47: "SCRL", 0x48: "PAUS", 0x49: "INS", 0x4A: "HOME",
    0x4B: "PGUP", 0x4C: "DEL", 0x4D: "END", 0x4E: "PGDN", 0x4F: "RGHT",
    0x50: "LEFT", 0x51: "DOWN", 0x52: "UP", 0x53: "NLCK", 0x54: "PSLS",
    0x55: "PAST", 0x56: "PMNS", 0x57: "PPLS", 0x58: "PENT", 0x59: "P1",
    0x5A: "P2", 0x5B: "P3", 0x5C: "P4", 0x5D: "P5", 0x5E: "P6", 0x5F: "P7",
    0x60: "P8", 0x61: "P9", 0x62: "P0", 0x63: "PDOT", 0x64: "APP", 0x65: "PWR",
    0x66: "PEQL", 0x68: "F13", 0x69: "F14", 0x6A: "F15", 0x6B: "F16",
    0x6C: "F17", 0x6D: "F18", 0x6E: "F19", 0x6F: "F20", 0x70: "F21",
    0x71: "F22", 0x72: "F23", 0x73: "F24",
}
MOD_NAMES = {
    0x01: "LCTL", 0x02: "LSFT", 0x04: "LALT", 0x08: "LGUI",
    0x10: "RCTL", 0x20: "RSFT", 0x40: "RALT", 0x80: "RGUI",
}
CONSUMER_NAMES = {
    0x00CD: "MEDIA_PLAY_PAUSE", 0x0192: "CALCULATOR", 0x00B7: "MEDIA_STOP",
    0x018A: "BROWSER_HOME", 0x00B6: "MEDIA_PREV", 0x00B5: "MEDIA_NEXT",
    0x00E2: "MEDIA_MUTE",
}
SPECIAL_NAMES = {
    0x04: "SPECIAL_04", 0x0F: "SPECIAL_0F", 0x11: "REC", 0x1E: "SPECIAL_1E",
    0x1F: "SPECIAL_1F", 0x20: "SPECIAL_20", 0x21: "SPECIAL_21", 0x22: "SPECIAL_22",
}
SIGNATURE = bytes.fromhex("02022902023502022b020239")


def find_tables(data: bytes) -> tuple[int, int, int]:
    """Return (main_base, special_base, extra_base)."""
    base = data.find(SIGNATURE)
    while base != -1:
        # sanity: extra table is within the image and 0x68/0x48 bytes before main
        if base >= 0x68 and base + 126 * 3 + 28 * 3 <= len(data):
            return base, base - 0x48, base + 126 * 3
        base = data.find(SIGNATURE, base + 1)
    raise SystemExit("key table signature not found")


def decode_entry(entry: bytes) -> dict:
    t, b1, b2 = entry
    if t == 0x02 and b1 == 0x00 and b2 == 0x00:
        return {"kind": "empty", "raw": list(entry)}
    if t == 0x02 and b1 == 0x02:
        if b2 == 0:
            return {"kind": "empty", "raw": list(entry)}
        return {"kind": "key", "usage": b2, "name": HID_KEY_NAMES.get(b2, f"KEY_{b2:02X}")}
    if t == 0x02 and b1 == 0x01:
        return {"kind": "modifier", "mask": b2, "name": MOD_NAMES.get(b2, f"MOD_{b2:02X}")}
    if t == 0x03:
        usage = b1 | (b2 << 8)
        return {"kind": "consumer", "usage": usage, "name": CONSUMER_NAMES.get(usage, f"CONSUMER_{usage:04X}")}
    if t == 0x05:
        return {"kind": "special", "code": b1, "name": SPECIAL_NAMES.get(b1, f"SPECIAL_{b1:02X}")}
    if t == 0x06:
        code = b1
        if 0x12 <= code <= 0x1D:
            name = f"G{code - 0x12 + 1}"  # assumption: G1..G12 in code order
        elif code == 0x11:
            name = "REC"
        else:
            name = f"GCODE_{code:02X}"
        return {"kind": "gkey", "code": code, "name": name}
    if t == 0 and b1 == 0 and b2 == 0:
        return {"kind": "empty"}
    return {"kind": "unknown", "bytes": [t, b1, b2], "name": f"UNKNOWN_{t:02X}_{b1:02X}_{b2:02X}"}


def parse_image(data: bytes) -> dict:
    main_base, special_base, extra_base = find_tables(data)
    main = {}
    for col in range(21):
        for row in range(6):
            idx = col * 6 + row
            main[(row, col)] = decode_entry(data[main_base + idx * 3:main_base + idx * 3 + 3])
    extra = {}
    for col in range(7, 21):
        for row in (6, 7):
            idx = (col - 7) * 2 + (row - 6)
            extra[(row, col)] = decode_entry(data[extra_base + idx * 3:extra_base + idx * 3 + 3])
    special = [decode_entry(data[special_base + i * 3:special_base + i * 3 + 3]) for i in range(24)]
    lookup = list(data[main_base - 0x68:main_base - 0x68 + 32])
    return {
        "main_base": main_base,
        "special_base": special_base,
        "extra_base": extra_base,
        "main": main,
        "extra": extra,
        "special": special,
        "fn_lookup": lookup,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("image", type=Path)
    ap.add_argument("--json", type=Path, default=None)
    args = ap.parse_args()

    data = args.image.read_bytes()
    tables = parse_image(data)
    print(f"main table @ 0x{tables['main_base']:04X}, special @ 0x{tables['special_base']:04X}, "
          f"extra @ 0x{tables['extra_base']:04X}")
    print("matrix grid (row = 0..7, col = 0..20):")
    for row in range(8):
        cells = []
        for col in range(21):
            if row < 6:
                e = tables["main"][(row, col)]
            elif col >= 7:
                e = tables["extra"][(row, col)]
            else:
                e = None
            if e is None:
                cells.append("        .")
            elif e["kind"] == "empty":
                cells.append("       --")
            else:
                cells.append(f"{e['name']:>8s}")
        print(f"r{row}: " + " ".join(cells))

    counts = {}
    for group in ("main", "extra"):
        for e in tables[group].values():
            counts[e["kind"]] = counts.get(e["kind"], 0) + 1
    print("cell kinds:", counts)
    print("fn lookup table (32 bytes):", " ".join(f"{b:02X}" for b in tables["fn_lookup"]))

    if args.json:
        out = {
            "image": str(args.image),
            "matrix": [[None] * 21 for _ in range(8)],
            "special": tables["special"],
            "fn_lookup": tables["fn_lookup"],
        }
        for row in range(8):
            for col in range(21):
                if row < 6:
                    e = tables["main"][(row, col)]
                elif col >= 7:
                    e = tables["extra"][(row, col)]
                else:
                    e = None
                out["matrix"][row][col] = e
        # include raw tables for later LED mapping work
        out["raw"] = {
            "main": data[tables["main_base"]:tables["main_base"] + 126 * 3].hex(),
            "extra": data[tables["extra_base"]:tables["extra_base"] + 28 * 3].hex(),
            "special": data[tables["special_base"]:tables["special_base"] + 24 * 3].hex(),
        }
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(out, indent=2))
        print("wrote", args.json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
