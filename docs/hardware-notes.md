# K550RGB-1 hardware notes

## Label / identity

- Name: `YAMA`
- Model: `K550RGB-1`
- Category: `WIRED MECHANICAL GAMING KEYBOARD`
- Rating: `5V === 400mA`
- S/N: `RDK550RGB-1210…` (2021 batch; remainder redacted for publication)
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
- USB `0C45:5204` + firmware V0115 + the stock firmware's GPIO usage identify
  the MCU as the **older EVision VS11K09A = Sonix SN32F248 (non-B, SN32F240/230
  series)**, LQFP64, ARM Cortex-M0, 64 KB flash, 8 KB SRAM.
- Key evidence: the stock scan code uses **P3.15–P3.10 and P0.8/P0.9** as the
  8 matrix rows. Those pins only exist together on the non-B VS11K09A / SN32F248
  LQFP64 pinout (P3.12–P3.15 are HXTAL/LXTAL pins, P0.8=P0.8/SWCLK,
  P0.9=SWDIO, P3.10=RESET). The newer `VS11K09A-1` = SN32F248B has a completely
  different pinout and no `P3.12–P3.15`; the `VS11K033A` variant in the 2022
  package targets the `320F` platform. So the suffix after `VS11K0` is `9A`
  (non-`-1`), not `33A`.
- Package is LQFP64 (16 pins per side; confirm visually).
- No other ICs found on the controller side of the PCB.

### SN32F248 / VS11K09A pin reference (LQFP64, non-B)

From EVision VS11K09A datasheet (SonixQMK database):

- Pin 1: P2.0/AIN0 (pin-1 marker)
- Pin 3: P2.2/AIN2 (BOOT)
- Pins 1–16 left side: P2.0, P2.1, P2.2(BOOT), P2.3, P2.4, P2.14, P2.15, P2.5,
  P2.6, P2.7, P2.8, P2.9, P2.10, AVSS, AVDD, VDD3/VLCD3
- Pins 17–32 bottom side: P0.0–P0.7, P0.14, P0.15, P1.0, P1.1, P1.2, P1.3, P1.4, P1.5
- Pins 33–48 right side: VDD12, P1.10, P1.11, P1.12, P1.13, P1.14, P1.15,
  P3.0, P3.1, P1.6, P1.7, P3.2, P3.3, P3.4, P3.5, P3.6
- Pins 49–64 top side (right→left): P3.7, P3.8, P3.9, DP, DN, VREG33, VDD, VSS,
  **P0.9/SWDIO (57), P0.8/SWCLK (58), P3.10/RESET (59), P3.11 (60), P3.12 (61),
  P3.13 (62), P3.14 (63), P3.15 (64)**
- Boot ROM: 4 KB; 64 KB user flash at `0x00000000`; RAM 8 KB at `0x20000000`.
- Built-in full-speed USB, SWD, ISP via ROM bootloader.
- Top-side pins 55–59 are VDD, VSS, SWDIO, SWCLK, RESET; measured J-pad
  mapping is below (J3 is P3.12, not RESET).

## Board observations (from user inspection)

- 5 test pads near controller, labeled **J1–J5** — measured by user:
  - **J1 → pin 55 = VDD**
  - **J2 → pin 56 = VSS / GND**
  - **J3 → pin 61 = P3.12** (also switch-matrix row 3; not RESET)
  - **J4 → pin 58 or 57** (P0.8/SWCLK or P0.9/SWDIO; order to confirm)
  - **J5 → pin 57 or 58** (the other SWD line)
  - So the pads expose VDD, GND, SWDIO, SWCLK and one matrix-row GPIO (P3.12);
    there is no dedicated RESET pad among J1–J5. Pin 59 (P3.10/RESET) can be
    probed directly or reset can be done by power-cycling.
- USB cable enters board near controller.
- Three ribbon cables / sub-assemblies:
  1. lighting sub-assembly,
  2. macro + media buttons daughter board,
  3. USB pass-through wiring.
- USB pass-through is **not** a hub chip: the cable has two USB-A plugs (one
  keyboard, one pass-through) that merge and land at the same board point.
- No other ICs visible on controller side. LED drive is direct from the
  SN32F248 timer/PWM/GPIO pins or devices on the reverse side / lighting board
  — check.

## Differences vs SonixQMK reference boards (K556 / K582)

SonixQMK's current in-tree Redragon full-size references (K556 TKL, K582
full-size) target the **newer SN32F248B** (`sn32f240b_shared_matrix`,
`0x0C45:0x50D4` etc.), so they are useful for structure only — our K550RGB-1 is
the **older SN32F248 non-B**. K556/K582 use a 6-row × 21-column switch matrix
and the SN32F2xx PWM RGB matrix. K550 differences to solve:

- 8-row × 21-column switch matrix with non-B pin mapping (decoded below)
- 12 extra G keys + REC + 7 lighting keys + 8 consumer keys (rows 6–7, cols 7–20)
- 7 RGB rows × 21 columns (131/132 LEDs, per-key RGB) using the non-B timers
  (CT16B0–2, CT32B0–2 / 21 PWM channels) — driver needs adaptation vs B's
  dedicated 24-ch PWM block
- Volume wheel / rotary encoder on P3.8/P3.9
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
  Not yet verified or ordered. On the non-B SN32F248 the hardware PWM outputs
  come from the six general-purpose timers (CT16B0–2 / CT32B0–2, 21 PWMs), not
  the SN32F240B's dedicated 24-ch PWM block, so the QMK `sn32f2xx` shared-matrix
  driver will need non-B timer support or software PWM.
- Unused/unclear pins: P0.10–P0.13, P3.8/P3.9 are encoder, P3.10–P3.15 and
  P0.8/P0.9 are matrix rows. Lock-indicator LEDs / extra buttons TBD.
- 5 test pads J1–J5 near MCU: likely programming header on P0.9 (SWDIO),
  P0.8 (SWCLK), P3.10 (RESET), VDD, GND — top-side pins 55–59. Confirm with
  multimeter.

## Open questions for hardware pass (when multimeter is available)

1. Confirm J4/J5 order: pin 57 = P0.9/SWDIO (next to GND pin 56 on the left),
   pin 58 = P0.8/SWCLK; pin 61 = P3.12 confirmed as J3.
2. Reverse side of PCB / lighting board ICs and markings.
3. Switch matrix row/column nets vs decoded pins; diode orientation
   (J3→P3.12 is already consistent with decoded row pin 3).
4. RGB LED chain/row-column geometry vs MCU pins.
5. Encoder (volume wheel) pins and any push switch.
6. Lock LED indicator pins.
7. BOOT pad / BOOT button / boot-key combo if any (P2.2 = pin 3; official
   SONiX ISP enters bootloader via `CheckBootLoadID` / `boot_PID 7687` over USB;
   hold-key combo may exist).

## Final state (Dec 2026)

The test unit was accidentally probed while powered (J pads), then stuck in a
LED test-like state (Ctrl-row LEDs red, Shift-row green, other rows off, some
daughterboard LEDs on, all lock LEDs on) with no USB enumeration. A power cycle
did not clear it; shorting BOOT (pin 3) to GND to force the ROM bootloader was
not successful (possibly unreliable contact). The board was retired and its
switches harvested. **No custom firmware was ever flashed.** See README
"Incident / final state" for the post-mortem and safe-probing lessons.
