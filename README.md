# Redragon Yama K550RGB-1 → SonixQMK research notes

Reverse-engineering notes, extracted stock firmware, analysis scripts, and a
compiling **draft** SonixQMK port for the **Redragon Yama K550RGB-1** (131-key
full-size keyboard with 12 G keys, volume wheel, and per-key RGB).

Goal: replace the stock firmware with open firmware so all keys — especially
the 12 dedicated G keys — can be programmed freely (e.g. as `F13`–`F24`) and the
RGB matrix can be driven by QMK/OpenRGB.

> ## Project status: research only / unfinished
> **No custom firmware was ever flashed or tested on hardware.** The test
> keyboard was damaged during live probing before the first flash (see
> [Incident / final state](#incident--final-state)). Everything here is
> published so the next owner/porter has a head start: MCU identification,
> stock firmware images, switch matrix pins, decoded key tables, a compiling
> non-B SN32F248 QMK draft, and the failure notes.

## Device under test

| Item | Value |
|---|---|
| Label | `NAME: YAMA  MODEL: K550RGB-1` (wired mechanical gaming keyboard, 5V 400 mA) |
| Serial | `RDK550RGB-1210…` (2021 batch; rest redacted) |
| USB ID | `VID_0C45&PID_5204` (`USB\VID_0C45&PID_5204&REV_0115`) |
| USB interfaces | Composite: `MI_00` (boot keyboard) + `MI_01` (HID keyboard/system/consumer + vendor-defined configuration collection) |
| MCU marking | `VS11K0…`; white ink dot covers/changes the trailing characters |
| MCU (identified) | **EVision VS11K09A = Sonix SN32F248 (non-B, SN32F240/230 series)**, ARM Cortex-M0, 64 KB flash, 8 KB RAM, LQFP64 |
| Stock firmware running | `bcdDevice 0115` → **V0115** build (2019 `11K09A` firmware tool) |

See [docs/hardware-notes.md](docs/hardware-notes.md),
[docs/firmware-notes.md](docs/firmware-notes.md), and
[docs/qmk-port-plan.md](docs/qmk-port-plan.md) for details.

## What was worked out

- **MCU identification:** USB `0C45:5204`, stock firmware row-scan pins
  `P3.15–P3.10` + `P0.8/P0.9`, and firmware V0115 all match the older
  **VS11K09A = SN32F248 non-B** (not `VS11K09A-1`/SN32F248B and not the newer
  `VS11K033A` 320F variant).
- **Switch matrix:** 8 rows × 21 columns (rows 6–7 only on cols 7–20).
  - Rows: `D15, D14, D13, D12, D11, D10, A8, A9`
    (= P3.15…P3.10, P0.8, P0.9)
  - Columns: `A0–A7, A14, A15, B0–B4, B10–B15`
    (= P0.0–P0.7, P0.14, P0.15, P1.0–P1.4, P1.10–P1.15)
- **Keymap tables decoded** from the V0115 stock firmware
  (`firmware/tools/decode_keymap.py`):
  - 104-key main grid + numpad + nav
  - **G1–G12**: extra rows 6–7, cols 7–12
  - **REC**: row 6, col 19
  - 7 lighting/profile special keys, 8 consumer media keys
- **J1–J5 test pads** (measured on a 2021 unit):
  - J1 = pin 55 = VDD
  - J2 = pin 56 = VSS/GND
  - J3 = pin 61 = P3.12 (matrix row 3)
  - J4/J5 = pins 57/58 = P0.9/SWDIO and P0.8/SWCLK (order not disambiguated)
  - No RESET pad among J1–J5; RESET is pin 59 (P3.10, also matrix row 5).
- **Volume encoder:** P3.8 / P3.9 (firmware emits consumer Volume Up/Down).
- **RGB (draft, not verified):** 7 RGB rows × 21 columns, 21 row drive pins:
  P1.6, P1.7, P2.0, P2.1, P2.3, P2.6, P2.7, P2.10–P2.15, P3.0–P3.7.
  On the non-B SN32F248 the PWM outputs come from the CT16B/CT32B timers, so the
  SN32F240B `sn32f2xx` shared-matrix driver will need adaptation.
- **Draft QMK port:** `qmk/keyboards/redragon/k550/` compiles for
  `SN32F248F` (matrix-only, RGB disabled) to a 29,048-byte `.bin`. Default
  keymap already maps **G1–G12 → F13–F24**. Never flashed or hardware-tested.

## Repository layout

- `firmware/stock/` — official 64 KB stock firmware images extracted from the
  Redragon SONiX ISP update tools (V0115 = matching device image; V0110 = 2021
  reset image). Kept for backup/recovery/analysis. These are vendor images; use
  `firmware/tools/extract_pe_resources.py` if you'd rather regenerate them from
  the official packages.
- `firmware/tools/` — extraction, analysis, and keymap-table decoder scripts
  (`k550-v0115-keymap.json` is generated from V0115).
- `qmk/keyboards/redragon/k550/` — generated draft QMK port (overlay onto a
  SonixQMK checkout).
- `tools/` — generator for the QMK port from the decoded keymap.
- `docs/` — hardware, firmware, and port planning notes.

## Incident / final state

- While measuring the J pads, the keyboard was accidentally probed **while
  connected**; some pins were briefly shorted.
- Afterwards it powered into a stuck state: all Ctrl-row LEDs red, Shift-row
  LEDs green, other rows off, some daughterboard LEDs on, all standard lock
  LEDs on.
- A full power cycle did not clear it. Attempts to force the ROM bootloader by
  shorting **BOOT (pin 3, P2.2)** to GND were unsuccessful (possibly unreliable
  contact), and the keyboard did not enumerate on USB (`0C45`/`320F` absent;
  not even an unknown device).
- The board was retired; the switches were harvested for another project.
- **Lesson for the next person:** do all J-pad / matrix continuity and diode
  tests **unpowered**. Never probe a live board across VDD/GND or SWD/RESET
  pins. Take an SWD backup via J1/J2/J4/J5 (and verify recovery) before any
  flashing experiments.

## Next steps for a new owner / porter

1. Verify the J pads unpowered and confirm J4/J5 order (pin 57 = P0.9/SWDIO,
   pin 58 = P0.8/SWCLK; pin 57 is adjacent to GND pin 56).
2. Confirm matrix pins with a few diode checks (e.g. Esc: row0 pin 64 ↔ col0
   pin 17; G1: row6 pin 58 ↔ col7 pin 24; G7: row7 pin 57 ↔ col7 pin 24).
3. Make sure you have a recovery path: ST-Link/SWD on J1/J2/J4/J5 +
   `sonix_dumper`, the 2021 official `Redragon K550RGB-1 Reset.exe`, and the
   V0115 stock image.
4. Copy `qmk/keyboards/redragon/k550` into a SonixQMK checkout, build, flash a
   matrix-only test image, and verify every key.
5. Extract the RGB LED layout/row order from stock firmware or probing, then
   add non-B SN32F248 timer-PWM support and the encoder/indicators.
6. Remember the `bcdDevice 0115` unit is the **older VS11K09A/SN32F248 non-B**;
   the 2022 `update firmware.exe` and newer `sn32f240b_shared_matrix` pinout do
   **not** apply.

## Stock firmware hashes

```
SHA-256  k550rgb1-v0110-2021-reset-rc4000.bin     9e3395357f1e1e5eff1cfaeea4e4c44f446ab3914b537dd4704bed0afd7343a8
SHA-256  k550rgb1-v0115-2019-vs11k09a-rc4000.bin 04555fc43fcd9ad842caac5bc824b3c80e1ba054332a67264997eea48997eb17
```

## References / useful sources

- EVision `VS11K09A` and `VS11K09A-1` datasheets, Sonix SN32F248B datasheet
  (SonixQMK Mechanical-Keyboard-Database `docs/MCU chip/`).
- [SonixQMK](https://github.com/SonixQMK/qmk_firmware) and
  [SonixQMK docs](https://sonixqmk.github.io/SonixDocs/) (SN32 board bring-up,
  SN32F240 vs SN32F240B support).
- [Dragonize reverse-engineering notes](https://github.com/vitormoreiradesenvolvedor/dragonize/blob/main/tools/re/fleet/NOTES.md)
  (HidServ/EVision protocol family).
- OpenRGB EVision controller sources and OpenEVision protocol notes.
