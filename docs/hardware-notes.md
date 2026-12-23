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
