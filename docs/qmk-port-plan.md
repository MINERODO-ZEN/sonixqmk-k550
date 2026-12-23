# K550RGB-1 SonixQMK port — draft plan

Status: early skeleton; **not yet built or flashed**. Hardware-derived data
below comes from stock firmware V0115/V0110 static analysis (see
`docs/hardware-notes.md`, `docs/firmware-notes.md`). Confirm with multimeter /
first flash before trusting.

## Known hardware facts

- MCU: EVision VS11K09A / VS11K09A-1 = Sonix SN32F248 / SN32F248B (LQFP64,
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
- `development_board`: `sn32f240b_shared_matrix` (same as K556/K582, which use
  `SN32F248B`). `SN32F248` vs `SN32F248B`: both listed under supported MCUs by
  SonixQMK docs; final target is decided by the exact chip/revision.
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

## Build / flash checklist (later)

1. Verify MCU marking (`VS11K09A` vs `VS11K09A-1`) if possible; both should
   work with `sn32f240b_shared_matrix` but confirm in QMK build.
2. Verify 8×21 matrix with QMK matrix tester (or a temporary debug firmware
   printing pressed coordinates) and fix row/col order or diode direction.
3. Extract / verify RGB pin order and layout; enable `rgb_matrix`.
4. Add encoder; verify volume wheel direction.
5. Map G1–G12 to F13–F24 in default keymap; keep stock media/special keys.
6. Keep V0115 execution image and the official **Redragon K550RGB-1 Reset.exe**
   for recovery; J1–J5 pads for SWD backup (optional).

## Safety notes

- No hardware flashing done yet. Do not flash until the matrix test image is
  ready and recovery path (ST-Link/SWD or SONiX ROM bootloader via BOOT) is
  understood.
- Stock V0115 image (`firmware/stock/k550rgb1-v0115-...bin`) matches the
  device's `bcdDevice 0115`; keep a known-good copy.
