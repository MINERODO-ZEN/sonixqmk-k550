# K550RGB-1 SonixQMK port — draft plan

Status: **unfinished / never flashed on hardware.** The draft port compiles
(matrix-only, RGB disabled); the test keyboard was accidentally damaged during
live probing before a flash/test could happen. Hardware-derived data below
comes from stock firmware V0115/V0110 static analysis (see
`docs/hardware-notes.md`, `docs/firmware-notes.md`). The matrix pins and J3
pad were partially confirmed by multimeter; everything else needs hardware
verification.

## Known hardware facts

- MCU: EVision VS11K09A = Sonix **SN32F248 (non-B, SN32F240/230 series)** (LQFP64,
  64 KB flash, 8 KB RAM, Cortex-M0).
- USB: `VID 0x0C45`, `PID 0x5204`, stock bcdDevice 0x0115 (firmware V0115).
- Keyboard: 131 keys — 104 main + 12 G keys + 15 extra dedicated/lighting/
  media keys (table driven), per-key RGB, volume wheel encoder.
- Switch matrix: **8 rows × 21 columns** (rows 6–7 only on cols 7–20).
- Matrix pins (from firmware `0x2d78` / `0x46c8`):

```json
"matrix_pins": {
  "cols": ["A0","A1","A2","A3","A4","A5","A6","A7","A14","A15",
           "B0","B1","B2","B3","B4","B10","B11","B12","B13","B14","B15"],
  "rows": ["D15","D14","D13","D12","D11","D10","A8","A9"]
}
```

- Likely `"diode_direction": "ROW2COL"` (firmware drives columns low, reads
  rows with pull-ups; `MATRIX_UNSELECT_DRIVE_HIGH`). Verify diode orientation.
- QMK target: **`"processor": "SN32F248F"`, `"bootloader": "sn32-dfu"`**
  (non-B SN32F240 family, not `sn32f240b_shared_matrix`). The draft currently
  compiles to a 29,048-byte `.bin` with RGB disabled (not flashed yet).
- Encoder: P3.8/P3.9 (quadrature A/B; firmware emits consumer Volume Up/Down).
  Push switch pin TBD (probably in extra table / remaining GPIO).

## Logical matrix (V0115)

Rows are 0..7, columns 0..20. See `firmware/tools/k550-v0115-keymap.json` and
`python firmware/tools/decode_keymap.py <image>` for the full grid.

Highlights:

- Rows 0–5 on cols 0–20: normal 104-key QWERTY + nav + numpad layout
  (column-major table index = `col*6+row`), with a handful of empty slots.
- Extra rows 6–7:
  - cols 7–12: **G1–G12** (row6: G1–G6 code 0x12–0x17; row7: G7–G12 code
    0x18–0x1D)
  - col 13–15 & col16 row6: **7 special lighting/profile keys** (vendor codes
    0x1E, 0x21, 0x1F, 0x0F, 0x20, 0x22, 0x04; map to RGB/profile controls in
    QMK or leave as custom keys)
  - col16 row7: Play/Pause (consumer 0xCD)
  - col17: Calculator (0x192), Stop (0xB7)
  - col18: Browser Home (0x18A), Previous (0xB6)
  - col19 row6: **REC** (vendor code 0x11); row7: Next (0xB5)
  - col20: Mute (0xE2) x2 positions (possibly Mute + something else wired to
    the same code; verify on hardware)
- `SPECIAL_02` at row5 col5 of the main grid (vendor code 0x02) — likely the
  Fn / lighting-layer key; verify.

### Goal mapping

If the goal is F13–F24 on the G keys, QMK keymap can simply assign:

```
row6, col7..12 -> KC_F13 .. KC_F18
row7, col7..12 -> KC_F19 .. KC_F24
```

That is the clean fix for the original limitation. All keys become freely
remappable in QMK/VIA.

## RGB matrix (draft, needs verification)

Stock firmware references 21 extra output pins besides the switch columns:

- P1.6, P1.7
- P2.0, P2.1, P2.3, P2.6, P2.7
- P2.10, P2.11, P2.12, P2.13, P2.14, P2.15
- P3.0, P3.1, P3.2, P3.3, P3.4, P3.5, P3.6, P3.7

This looks like **7 RGB rows × 3 channels** (21 `SN32F2XX_RGB_MATRIX_ROW_PINS`)
sharing the 21 switch columns as LED columns (`SN32F2XX_RGB_MATRIX_COL_PINS`).
P3.4–P3.7 are driven by software PWM (`0x79c0` / `0x7884` / `0x792a`), which
suggests those may be the last RGB row triplet or a special group. The order
of the 21 pins into 7 triplets and the LED-to-key `rgb_matrix.layout` mapping
must be derived (firmware LED tables / hardware probing) and will be filled
after the matrix is brought up.

`RGB_MATRIX_LED_COUNT` likely 131 or 132 (firmware name says 132KEY; physical
keys 131). Keep as TODO until LED mapping is extracted.

## Encoder / indicators

- Volume wheel quadrature on P3.8/P3.9; stock handler `0x3864` emits consumer
  volume up/down. Configure QMK `ENCODERS_PAD_A/B` accordingly (direction may
  need swap) and a keycode on the push switch if present.
- Lock indicator pins TBD (stock firmware probably drives them; inspect GPIO
  writes in `0x20bc`/`0x8120`/other init functions or probe).

## Build / flash checklist (for a future owner)

1. Verify J1–J5 / matrix pins on hardware **unpowered**; fix row/col order or
   diode direction if needed.
2. Flash matrix-only draft with a hardware recovery path ready (SWD pads /
   BOOT pin P2.2) and verify all keys with a matrix tester.
3. Extract / verify RGB pin order and layout; add non-B timer PWM support
   (21 PWM channels across CT16B0–2 / CT32B0–2) or software PWM.
4. Add encoder; verify volume wheel direction.
5. Map G1–G12 to F13–F24 in default keymap; keep stock media/special keys.
6. Keep V0115 execution image and the official **Redragon K550RGB-1 Reset.exe**
   for recovery; J1–J5 pads for SWD backup (optional).

**Note:** steps 1–6 were never completed — the original board died after an
accidental live probe short (see README). The build notes below apply to the
compiled-but-untested draft.

### Local build environment notes

- Cloned `SonixQMK/qmk_firmware` (`sn32_develop`) into `external/qmk_firmware`
  (git-ignored) with submodules `lib/chibios`, `lib/chibios-contrib`, `lib/printf`,
  `lib/lufa`.
- QMK CLI `qmk git-submodule --sync` fails on Windows (`KeyError: ''`), so run
  `make redragon/k550:default SKIP_GIT=1 ...` directly instead of `qmk compile`.
- A Python venv with `requirements.txt` + `qmk` is used; created `python3.exe`
  copy in venv `Scripts/` so Makefile's `python3 -c` calls work.
- Built successfully with devkitARM `arm-none-eabi-gcc 16.1.0` and
  `TOOLCHAIN_LDFLAGS="-Wl,--no-wchar-size-warning"` (devkitARM lacks
  newlib-nano). Output: 29,048 bytes `.bin` (matrix-only, RGB off).

## Safety notes

- No hardware flashing done yet. Do not flash until the matrix test image is
  ready and recovery path (ST-Link/SWD or SONiX ROM bootloader via BOOT) is
  understood.
- Stock V0115 image (`firmware/stock/k550rgb1-v0115-...bin`) matches the
  device's `bcdDevice 0115`; keep a known-good copy.
