# K550RGB-1 hardware notes

## Label / identity

- Name: `YAMA`
- Model: `K550RGB-1`
- Category: `WIRED MECHANICAL GAMING KEYBOARD`
- Rating: `5V === 400mA`
- S/N: `RDK550RGB-121032501251`
- 131 keys: 104 main + 12 G keys + 15 extra media/dedicated keys (vendor count).

## USB enumeration (verified on Windows)

```
USB\VID_0C45&PID_5204&REV_0115
USB\VID_0C45&PID_5204\8&1DC14B6F&0&15
```

Composite device with two interfaces:

- `MI_00` — HID keyboard collection (`HID Keyboard Device`)
- `MI_01` — HID keyboard + system controller + consumer control + vendor-defined
  collection (`HID\VID_0C45&PID_5204&MI_01&COL04`)

`REV_0115` matches the `V0115` firmware build filename in the official package
(`…-V0115-11K09A-RGB-CS3495-20190112-132KEY`).

## Controller

- Package marking visible: `VS11K0…`; a white factory ink dot (not removable
  with alcohol) covers/blocks the trailing characters.
- USB `0C45:5204` is the EVision/Sonix v1 platform, matching EVision
  `VS11K09A` / `VS11K09A-1` = Sonix `SN32F248` / `SN32F248B`.
- The newer `VS11K033A` variant in the 2022 package enumerates on the `320F`
  platform (updater resources target `320F:5000` / `320F:503E`), so this unit is
  the SN32F248/248B branch.
- Package is LQFP64 (expected 16 pins per side; confirm visually).
- No other ICs found on the controller side of the PCB.

### SN32F248B / VS11K09A-1 pin reference (LQFP64)

From EVision VS11K09A-1 datasheet (SonixQMK database):

- Pin 1: P2.0 / PWM08B / AIN0 (pin-1 marker)
- Pin 3: BOOT / PWM10B / P2.2 / AIN2
- Pin 55: P3.5 / SWDIO
- Pin 56: P3.6 / SWCLK
- Pin 57: P3.7 / RESET
- Pin 58: P3.8 / CLKOUT
- Pin 60: DN, Pin 61: DP
- Pin 62: VREG33, Pin 63: VDD, Pin 64: VSS
- Pin 16: VDDIO1, Pin 33: VDD
- Boot ROM: 3 KB at `0x1FFF0000`; 64 KB user flash at `0x00000000`
- Built-in full-speed USB, SWD, ISP via ROM bootloader.

## Board observations (from user inspection)

- 5 test pads near controller, labeled **J1–J5**. Likely factory
  programming/SWD header (SWDIO/SWCLK/RESET + VDD/GND; confirm by continuity).
- USB cable enters board near controller.
- Three ribbon cables / sub-assemblies:
  1. lighting sub-assembly,
  2. macro + media buttons daughter board,
  3. USB pass-through wiring.
- USB pass-through is **not** a hub chip: the cable has two USB-A plugs (one
  keyboard, one pass-through) that merge and land at the same board point.
- No other ICs visible on controller side. LED drive may be direct from the
  SN32F248/248B PWM/GPIO pins (as in SonixQMK's `sn32f240b_shared_matrix` on
  K556/K582), or there may be devices on the reverse side / lighting board —
  check.

## Differences vs SonixQMK reference boards (K556 / K582)

SonixQMK already supports SN32F248B full-size boards:

- K556 (TKL, 106 LEDs, RGB, `0x0C45:0x50E4`)
- K582 (full-size, 104 LEDs, RGB, `0x0C45:0x50D4`)

Both use `development_board: sn32f240b_shared_matrix`, a 6-row × 21-column
switch matrix, 3 indicator pins, and the SN32F2xx internal PWM RGB matrix
(`SN32F2XX_RGB_MATRIX_ROW_PINS`). K550 differences to solve:

- 12 extra G keys + media keys (likely more switch-matrix columns/rows or a
  dedicated scan scheme; on a daughter board via ribbon)
- 24/27 extra RGB LEDs (advertised 131 keys, per-key RGB)
- Volume wheel / rotary encoder
- UI keys (mode/brightness/LR profile)
- Custom 64 KB stock firmware build (`V0115` / `V0110`) and 0x5204 PID.

## Switch matrix (decoded from stock firmware V0115/V0110)

Static analysis of the stock firmware (see `docs/firmware-notes.md` and
`firmware/tools/decode_keymap.py`) gives the complete switch matrix:

- **21 columns × 8 rows** (154 possible positions; rows 6–7 only exist on
  columns 7–20).
- Stock scan routine `0x2d78` drives one column low at a time and reads 8 row
  bits (low = pressed). Column drive helper `0x46c8(channel)` maps channel
  0..20 to these GPIO pins:

| Channel | Pin | QMK name | | Channel | Pin | QMK name |
|---:|---|---|---|---:|---|---|
| 0 | P0.0 | A0 | | 11 | P1.1 | B1 |
| 1 | P0.1 | A1 | | 12 | P1.2 | B2 |
| 2 | P0.2 | A2 | | 13 | P1.3 | B3 |
| 3 | P0.3 | A3 | | 14 | P1.4 | B4 |
| 4 | P0.4 | A4 | | 15 | P1.10 | B10 |
| 5 | P0.5 | A5 | | 16 | P1.11 | B11 |
| 6 | P0.6 | A6 | | 17 | P1.12 | B12 |
| 7 | P0.7 | A7 | | 18 | P1.13 | B13 |
| 8 | P0.14 | A14 | | 19 | P1.14 | B14 |
| 9 | P0.15 | A15 | | 20 | P1.15 | B15 |
| 10 | P1.0 | B0 | | | | |

Row bit order (bit 0 → row 0 … bit 7 → row 7):

| Row | Pin | QMK name |
|---:|---|---|
| 0 | P3.15 | D15 |
| 1 | P3.14 | D14 |
| 2 | P3.13 | D13 |
| 3 | P3.12 | D12 |
| 4 | P3.11 | D11 |
| 5 | P3.10 | D10 |
| 6 | P0.8 | A8 |
| 7 | P0.9 | A9 |

So for QMK: `MATRIX_COLS 21`, `MATRIX_ROWS 8`, rows
`["D15","D14","D13","D12","D11","D10","A8","A9"]`, cols
`["A0","A1","A2","A3","A4","A5","A6","A7","A14","A15","B0","B1","B2","B3","B4","B10","B11","B12","B13","B14","B15"]`.

Scan polarity: columns are idle high, selected low; rows are read (low =
pressed; rows are briefly precharged high as outputs, then switched to inputs
with 5-loop delay). Fits QMK `ROW2COL` + `MATRIX_UNSELECT_DRIVE_HIGH` (same as
K556/K582); verify diode orientation on hardware.

### Logical keymap tables (from firmware)

`firmware/tools/decode_keymap.py` decodes the stock tables (V0115 is the
firmware actually running on the device):

- Main table: 21 × 6 entries × 3 bytes, linear index `col * 6 + row`.
- Extra table: 14 × 2 entries × 3 bytes for rows 6–7, cols 7–20, index
  `(col - 7) * 2 + (row - 6)`.
- Entry format: type `02`, subtype `02` → HID keyboard usage (byte 2);
  type `02`, subtype `01` → modifier bitmask; type `03` → 16-bit consumer
  usage (little-endian); type `05` → vendor special action (lighting/profile
  keys); type `06` → G-key/REC action code; `02 00 00` → disabled.
- V0115 grid highlights:
  - G1–G12 occupy extra rows 6–7, columns 7–12 (G1–G6 on row 6, G7–G12 on
    row 7; code order 0x12–0x1D).
  - REC is at row 6, col 19 (code 0x11).
  - Consumer keys: calculator, browser home, play/pause, stop, prev, next,
    mute (x2) on rows 6–7, cols 16–20.
  - Special lighting/profile functions on rows 6–7, cols 13–15 and 16.
- Note: V0110 and V0115 tables differ slightly in how a few keys around
  columns 12/13/14 are wired; **use V0115 for this device**.

## Other GPIO findings (draft, from firmware)

- **Volume wheel**: quadrature encoder read on P3.8 / P3.9 in function `0x3864`;
  emits consumer usages 0xE9 (Volume Up) and 0xEA (Volume Down).
- **RGB row drive hypothesis**: stock functions `0x4614`, `0x45a4`, `0x79c0`,
  `0x7884`, `0x792a` configure 21 extra outputs:
  P1.6, P1.7, P2.0, P2.1, P2.3, P2.6, P2.7, P2.10–P2.15, P3.0–P3.7
  (7 RGB rows × 3 channels?), with P3.4–P3.7 driven by software PWM.
  Not yet verified or ordered; likely `SN32F2XX_RGB_MATRIX_ROW_PINS` list.
  Columns are shared with the 21 switch columns as in SonixQMK's
  `sn32f240b_shared_matrix` driver.
- Unused/unclear pins: P0.10–P0.13, P3.8/P3.9 are encoder, P3.10–P3.15 and
  P0.8/P0.9 are matrix rows. Lock-indicator LEDs / extra buttons TBD.
- 5 test pads J1–J5 near MCU: likely SWD (SWDIO P3.5, SWCLK P3.6, RESET P3.7,
  VDD, GND). Confirm with multimeter when available.

## Open questions for hardware pass (when multimeter is available)

1. Exact MCU suffix/pin count: VS11K09A vs VS11K09A-1 (both supported;
   useful to confirm).
2. Continuity from J1–J5 to MCU pins / GND / VDD / RESET / BOOT.
3. Reverse side of PCB / lighting board ICs and markings.
4. Switch matrix row/column nets to MCU pins; diode orientation.
5. RGB LED chain/row-column geometry vs MCU pins (SN32F248B has PWM outputs).
6. Encoder (volume wheel) pins and media/G-key matrix connections.
7. Lock LED indicator pins.
8. BOOT pad / BOOT button / boot-key combo if any (official SONiX ISP enters
   bootloader via `CheckBootLoadID` / `boot_PID 7687` over USB; hold‑key combo
   may exist).
