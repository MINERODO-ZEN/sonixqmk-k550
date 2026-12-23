#!/usr/bin/env python3
"""Generate the draft QMK port files for the Redragon K550RGB-1.

Input: firmware/tools/k550-v0115-keymap.json (produced by
firmware/tools/decode_keymap.py from the V0115 stock firmware, which matches
the bcdDevice 0115 running on the device).

Output: qmk/keyboards/redragon/k550/{keyboard.json,keymaps/default/keymap.c,readme.md}

The generated port is a bring-up configuration:
  * switch matrix 8 rows x 21 columns (pins decoded from stock firmware)
  * RGB matrix disabled for now (LED mapping not yet verified)
  * default keymap maps G1..G12 to F13..F24 (the original goal)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

KEYCODE_MAP = {
    "ENTER": "KC_ENT", "ESC": "KC_ESC", "BSPC": "KC_BSPC", "TAB": "KC_TAB",
    "SPACE": "KC_SPC", "MINS": "KC_MINS", "EQL": "KC_EQL", "LBRC": "KC_LBRC",
    "RBRC": "KC_RBRC", "BSLS": "KC_BSLS", "NUHS": "KC_NUHS", "SCLN": "KC_SCLN",
    "QUOT": "KC_QUOT", "GRV": "KC_GRV", "COMM": "KC_COMM", "DOT": "KC_DOT",
    "SLSH": "KC_SLSH", "CAPS": "KC_CAPS", "PSCR": "KC_PSCR", "SCRL": "KC_SCRL",
    "PAUS": "KC_PAUS", "INS": "KC_INS", "HOME": "KC_HOME", "PGUP": "KC_PGUP",
    "DEL": "KC_DEL", "END": "KC_END", "PGDN": "KC_PGDN", "RGHT": "KC_RGHT",
    "LEFT": "KC_LEFT", "DOWN": "KC_DOWN", "UP": "KC_UP", "NLCK": "KC_NUM",
    "PSLS": "KC_PSLS", "PAST": "KC_PAST", "PMNS": "KC_PMNS", "PPLS": "KC_PPLS",
    "PENT": "KC_PENT", "P1": "KC_P1", "P2": "KC_P2", "P3": "KC_P3",
    "P4": "KC_P4", "P5": "KC_P5", "P6": "KC_P6", "P7": "KC_P7",
    "P8": "KC_P8", "P9": "KC_P9", "P0": "KC_P0", "PDOT": "KC_PDOT",
    "APP": "KC_APP", "PWR": "KC_PWR", "PEQL": "KC_PEQL",
    "LCTL": "KC_LCTL", "LSFT": "KC_LSFT", "LALT": "KC_LALT", "LGUI": "KC_LGUI",
    "RCTL": "KC_RCTL", "RSFT": "KC_RSFT", "RALT": "KC_RALT", "RGUI": "KC_RGUI",
}
for _c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    KEYCODE_MAP[_c] = f"KC_{_c}"
for _d in "1234567890":
    KEYCODE_MAP[_d] = f"KC_{_d}"
for _i in range(1, 13):
    KEYCODE_MAP[f"F{_i}"] = f"KC_F{_i}"

CONSUMER_MAP = {
    "MEDIA_PLAY_PAUSE": "KC_MPLY", "CALCULATOR": "KC_CALC", "MEDIA_STOP": "KC_MSTP",
    "BROWSER_HOME": "KC_WHOM", "MEDIA_PREV": "KC_MPRV", "MEDIA_NEXT": "KC_MNXT",
    "MEDIA_MUTE": "KC_MUTE",
}


def keycode_for(entry: dict | None) -> str:
    if not entry:
        return "KC_NO"
    kind = entry["kind"]
    if kind == "empty":
        return "KC_NO"
    if kind == "key":
        return KEYCODE_MAP.get(entry["name"], "KC_NO")
    if kind == "modifier":
        return KEYCODE_MAP.get(entry["name"], "KC_NO")
    if kind == "consumer":
        return CONSUMER_MAP.get(entry["name"], "KC_NO")
    if kind == "gkey":
        name = entry["name"]
        if name.startswith("G") and name[1:].isdigit():
            n = int(name[1:])
            return f"KC_F{n + 12}"  # G1..G12 -> F13..F24
        return "KC_NO"  # REC
    if kind == "special":
        if entry["code"] == 0x02:
            return "MO(1)"  # likely Fn/lighting layer key (verify)
        return "KC_NO"
    return "KC_NO"


MATRIX_PINS = {
    "cols": [
        "A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A14", "A15",
        "B0", "B1", "B2", "B3", "B4", "B10", "B11", "B12", "B13", "B14", "B15",
    ],
    "rows": ["D15", "D14", "D13", "D12", "D11", "D10", "A8", "A9"],
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--keymap-json", type=Path, default=Path("firmware/tools/k550-v0115-keymap.json"))
    ap.add_argument("--out", type=Path, default=Path("qmk/keyboards/redragon/k550"))
    args = ap.parse_args()

    data = json.loads(args.keymap_json.read_text())
    matrix = data["matrix"]  # 8 x 21 entries

    # Layout includes every non-empty matrix position, ordered row-major.
    layout = []
    codes = []
    for row in range(8):
        for col in range(21):
            entry = matrix[row][col]
            if not entry or entry["kind"] == "empty":
                continue
            layout.append({"label": entry["name"], "matrix": [row, col], "x": col, "y": row})
            codes.append(keycode_for(entry))

    kb = {
        "keyboard_name": "K550RGB-1 Yama",
        "manufacturer": "Redragon",
        "url": "https://redragonshop.com/products/yama-k550",
        "maintainer": "k550-sonixqmk",
        "usb": {"vid": "0x0C45", "pid": "0x5204", "device_version": "0.1.0"},
        "features": {
            "audio": False,
            "backlight": False,
            "bootmagic": True,
            "command": False,
            "console": False,
            "extrakey": True,
            "mousekey": False,
            "nkro": True,
            "rgb_matrix": False,
        },
        "debounce": 5,
        "processor": "SN32F248F",
        "bootloader": "sn32-dfu",
        "diode_direction": "ROW2COL",
        "matrix_pins": MATRIX_PINS,
        "layouts": {"LAYOUT_fullsize": {"layout": layout}},
    }

    # default keymap
    lines = [
        "/* Generated by tools/gen_qmk_port.py from the V0115 stock firmware keymap.",
        " * Draft/bring-up keymap for Redragon K550RGB-1 (SonixQMK).",
        " * G1..G12 are mapped to F13..F24.",
        " */",
        "#include QMK_KEYBOARD_H",
        "",
        "enum layer_names { _BASE, _FN };",
        "",
        "const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {",
        "    [_BASE] = LAYOUT_fullsize(",
    ]
    per_line = 12
    for i in range(0, len(codes), per_line):
        chunk = ", ".join(codes[i:i + per_line])
        lines.append("        " + chunk + ("," if i + per_line < len(codes) else ""))
    lines += ["    ),", "};", ""]

    readme = f"""# Redragon K550RGB-1 (Yama)

Draft SonixQMK port, generated by `tools/gen_qmk_port.py` from the V0115 stock
firmware keymap tables.

* MCU: EVision VS11K09A = Sonix SN32F248 (non-B, SN32F240 family, LQFP64)
* USB: 0C45:5204 (stock bcdDevice 0115)
* Matrix: 8 rows x 21 columns
* G1-G12 mapped to F13-F24 in the default keymap
* RGB matrix is disabled in this bring-up revision (LED mapping not yet
  extracted from stock firmware / verified on hardware)

Layout order: rows 0-5 all columns 0-20, then row 6 columns 7-20, row 7
columns 7-20 (only non-empty matrix positions).
"""

    out = args.out
    (out / "keymaps" / "default").mkdir(parents=True, exist_ok=True)
    (out / "keyboard.json").write_text(json.dumps(kb, indent=4) + "\n")
    (out / "keymaps" / "default" / "keymap.c").write_text("\n".join(lines))
    (out / "readme.md").write_text(readme)
    print(f"generated {out}: {len(layout)} layout positions")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
