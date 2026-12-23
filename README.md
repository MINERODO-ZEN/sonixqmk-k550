# Redragon Yama K550RGB-1 → SonixQMK port

Working repository for reverse-engineering and porting the **Redragon Yama
K550RGB-1** (131-key full-size keyboard with 12 G keys and per-key RGB) to
[SonixQMK](https://github.com/SonixQMK/qmk_firmware).

Goal: run open firmware on the keyboard so all keys — especially the 12
dedicated G keys — can be programmed freely (e.g. to `F13`–`F24`) and the RGB
matrix can be driven by QMK/OpenRGB.

## Device under test

| Item | Value |
|---|---|
| Label | `NAME: YAMA  MODEL: K550RGB-1` (wired mechanical gaming keyboard, 5V 400 mA) |
| Serial | `RDK550RGB-121032501251` |
| USB ID | `VID_0C45&PID_5204` (`USB\VID_0C45&PID_5204&REV_0115`) |
| USB interfaces | Composite: `MI_00` (keyboard) + `MI_01` (HID keyboard / system / consumer / vendor-defined collection) |
| MCU (visible marking) | `VS11K0…` (white ink dot blocks suffix) |
| MCU (identified from USB ID + stock firmware) | EVision `VS11K09A` or `VS11K09A-1` = Sonix `SN32F248` / `SN32F248B`, ARM Cortex-M0, 64 KB flash, 8 KB RAM, LQFP64 |

See [docs/hardware-notes.md](docs/hardware-notes.md) and
[docs/firmware-notes.md](docs/firmware-notes.md).

## Repository layout

- `firmware/stock/` — official 64 KB stock firmware images extracted from the
  Redragon SONiX ISP update tools, kept for backup/recovery and analysis.
- `firmware/tools/` — scripts used to extract/analyse the stock firmware.
- `docs/` — hardware and firmware reverse-engineering notes.
- `qmk/` — K550RGB-1 SonixQMK port files (work in progress; overlay for a
  SonixQMK checkout).
- `tools/` — project helper scripts.

## Current status

- [x] Identify keyboard revision and USB platform (`0C45:5204`, SN32F248/248B family).
- [x] Obtain official stock firmware images (V0115 2019 and V0110 2021 builds) + hashes.
- [x] Match running firmware: device `bcdDevice 0115` = `V0115` stock image (exact recovery image).
- [x] Inspect stock firmware: ARM Cortex-M0 vector table, HID report descriptors,
      vendor collection present.
- [x] Decode switch matrix from stock firmware: 8 rows × 21 columns, GPIO pins,
      full V0115 key table (G1–G12, REC, media, special keys).
- [ ] Confirm exact MCU suffix (`VS11K09A` vs `VS11K09A-1`) and pin count (optional; both supported).
- [ ] Verify switch matrix pins/diode direction on hardware (multimeter) and
      RGB row pin ordering / LED layout.
- [ ] Create SonixQMK keyboard port (`qmk/redragon/k550` draft) and build.
- [ ] Flash and test; verify recovery.

## Safety / backup notes

Flashing custom firmware is done at your own risk. The SN32F248/248B has a
factory ROM bootloader (cannot be erased) that can be entered via the `BOOT`
pin, so keep access to the boot test point / J1–J5 pads. Before flashing
anything, verify the stock recovery path and keep untouched copies of the
images in `firmware/stock/`.

## Stock firmware hashes

```
SHA-256  k550rgb1-v0110-2021-reset-rc4000.bin  9e3395357f1e1e5eff1cfaeea4e4c44f446ab3914b537dd4704bed0afd7343a8
SHA-256  k550rgb1-v0115-2019-vs11k09a-rc4000.bin  04555fc43fcd9ad842caac5bc824b3c80e1ba054332a67264997eea48997eb17
```
