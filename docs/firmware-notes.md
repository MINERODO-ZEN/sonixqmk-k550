# K550RGB-1 firmware notes

## Official software packages examined

### 2021-02-22 package (matches this board's era / `REV_0115` lineage)

`K550RGB-1 SOFTWARE & RESET.rar` (Redragon Brazil, 2021-02-22) contains:

- `Redragon K550RGB-1 Keyboard.exe` (6 758 579 bytes) — InstallShield wrapper
  that installs the config app and `HidServ.dll` (`Main.ini`, `Lang0409.ini`).
  Embedded updater string:
  `UPDATE-F0-12-031-V0110-VS11K09A-104-CSEF10-20210222-K550RGB-1-ET-8130-AP.exe`
- `Redragon K550RGB-1 Reset.exe` (2 879 488 bytes, MD5
  `7b25698651b6504f8e736a8c5e177d6a`) — **SONiX USB MCU ISP Tool** (MFC app;
  strings `SN32F24xB`, `SN32F248B`, `SN32F268`, `SN32F26x`, `SN32F22x`,
  `SN32F23x`, `SN32F24x`, `SONiX USB MCU ISP Tool`).

Resource dump of `Redragon K550RGB-1 Reset.exe` (RCDATA type 10):

| ID | Size | Contents |
|---|---:|---|
| 4000 | 65536 | **stock firmware image** (ARM Cortex-M0, full 64 KB flash) |
| 4007–4010, 4013, 4014 | small | selection strings (e.g. `SN32F24x`, `EF10`, `3495`) |
| 4011 | 125690 | embedded settings ZIP (UI images, `UISettings.ini`, guide) |
| 4012 | 1 | flag byte |

Extracted image: `firmware/stock/k550rgb1-v0110-2021-reset-rc4000.bin`
- SHA-256 `9e3395357f1e1e5eff1cfaeea4e4c44f446ab3914b537dd4704bed0afd7343a8`
- Vector table: SP `0x20000F30`, reset `0x00000479` (Thumb), valid Cortex-M0 image.
- HID report descriptor at `0x8926` / `0x8978` (`05 01 09 06 A1 01 …`), vendor
  collection at `0x8A70` (`06 00 FF 09 01 …`), UTF‑16 strings `SONiX`,
  `USB DEVICE`, `DEMO`.
- USB device descriptor at `0x8914`: `VID 0C45`, `PID 5204`, **bcdDevice `0x0110`**.
- Tail marker `55 55 AA AA` at end of flash.

### 2019/2020 package (V0115, 11K09A)

`K550RGB-1_YAMA.zip` (Redragon Brazil, 2024 mirror) contains:

1. `K550 -丰润MCU程序-V0115-11K09A-RGB-CS3495-20190112-132KEY-红龙专用.zip`
   → `丰润MCU程序-V0115-11K09A-RGB-CS3495-20190112-132KEY.exe`
   (2 890 752 bytes, MD5 `0de8c6ec3d9a430e9527bd8df4620ce1`) — same SONiX ISP
   tool lineage, supports `SN32F24xB`; Windows resource RCDATA 4000 is a 64 KB
   ARM image:
   - `firmware/stock/k550rgb1-v0115-2019-vs11k09a-rc4000.bin`
   - SHA-256 `04555fc43fcd9ad842caac5bc824b3c80e1ba054332a67264997eea48997eb17`
   - Vector table: SP `0x20000F30`, reset `0x00000439`.
   - USB device descriptor at `0x882E`: `VID 0C45`, `PID 5204`, **bcdDevice `0x0115`**.
   - **This matches the connected keyboard**: Windows reports
     `USB\VID_0C45&PID_5204&REV_0115`, so `V0115` is the exact stock firmware
     currently on the device (best recovery image).
   - Contains `Settings/FWFiles/SN8_USB_MCU_MAIN.SN8` (SN8F22E88B ISP-support
     blob) and `Settings/UISettings.ini`.
2. `update firmware.exe` (3 288 576 bytes, 2022-03-23) — different tool.
   RCDATA `DOWNLOAD` resources:
   - Language 0: 61 091-byte blob + config JSON (`device_VID 320f`,
     `device_PID 5000`, `device_REV 0103`, `boot_VID 0C45`, `boot_PID 7687`)
   - Language 2052: 54 528-byte blob + config JSON (`320f:503E`)
   - Both blobs start at offset `0x2800` with 8051-style code
     (`02 E0 2D 90 09 CE E0 …`), unlike the ARM vector-table images above.
     This is the **VS11K033A / 320F branch**, not our `0C45:5204` unit.

### What the vendor config app tells us

`Redragon K550RGB-1 Keyboard.exe` is an InstallShield wrapper around a
HidServ-based app (same `HidServ.dll` + `Main.ini` + `Lang0409.ini` pattern as
other EVision v1 keyboards, e.g. K550/K580). Host config protocol:
64-byte HID reports, usage page `0xFF1C`, commands `01`/`02` begin/end,
`03` config, `05`/`06` lighting, `07`/`08` key table, `09`/`0A` macros (from
Dragonize's HidServ notes — to be confirmed against 0x5204 hardware).

## Static analysis results (Ghidra headless + capstone)

Image V0110 (`k550rgb1-v0110-2021-reset-rc4000.bin` is the primary Ghidra
target; tables verified in V0115 too):

- Vector table at 0x0000: SP `0x20000F30`, reset `0x479` (V0110) / `0x439`
  (V0115). Entry points created manually for Thumb mode (`TMode=1`).
- `main` at `0x158`; init calls `0x428`, `0x440`, `0xb24` (USB), `0x4614`
  (RGB/matrix IO init), `0x20bc`, `0x8120`, `0x7c70`, `0x2d78` (first matrix
  scan). Main loop at `0x2a2`..`0x328` calls `0x2cb2`, `0x7246`, `0x79c0`,
  `0x6b4`, `0x1882`, `0x19b4`, `0x1958`, `0x4f4`, `0x3864`.
- SysTick handler `0x7c86` calls `0x4b30`, which (among PWM/LED updates) calls
  `0x2d78` to refresh the switch matrix scan into RAM `0x200001A8`.
- Key matrix scanner `0x2d78`: idle all 21 columns high; per column, call
  `0x46c8(col)` to drive that column low, precharge rows, switch rows to
  inputs, delay, read 8 row bits (low = pressed) into 21-byte buffer.
- `0x46c8` is a jump-table (21 cases) mapping column index 0..20 to GPIO pins
  P0.0–P0.7, P0.14–P0.15, P1.0–P1.4, P1.10–P1.15.
- `0x2cb2` copies raw scan buffer (`0x200001A8`) into stable state
  (`0x200001BD`) and calls `0x2a8c` when the flag at `0x20000154` bit0 is set;
  `0x2a8c` is the key-event processor (21 columns × 8 rows) using the three
  keymap tables.
- Keymap tables:
  - V0110: main `0x8B5F` (126×3), extra `0x8CD9` (28×3), special `0x8B17`
    (24×3), Fn lookup `0x8AF7` (32 bytes).
  - V0115 (device): main `0x8A78`, extra `0x8BF2`, special `0x8A30`, lookup
    `0x8A10`.
  - See `firmware/tools/decode_keymap.py` and generated
    `firmware/tools/k550-v0115-keymap.json`.
- `0x3864`: volume encoder handler; reads P3.8/P3.9, emits consumer 0xE9/0xEA.
- RGB-related functions: `0x4614` / `0x45a4` (idle/IO config for 21 columns +
  RGB row pins), `0x4b30` (SysTick PWM refresh), `0x79c0` + `0x7884` + `0x792a`
  (software PWM on P3.4–P3.7).

## Initial static analysis of the 64 KB stock firmware

- ARMv6-M Thumb code; vector table at 0x0000.
- Contains USB HID report descriptors (keyboard + vendor collection) and
  vendor strings.
- USB descriptors in `V0115` (offsets differ from V0110):
  - Device descriptor `0x882E`: `0C45:5204`, bcdDevice `0115`.
  - Interface 0 (`MI_00`): boot keyboard, report descriptor length `0x4F`
    (8-byte modifier bitmap, reserved, 5 LED output bits, 6-key input,
    64-byte feature array).
  - Interface 1 (`MI_01`): HID report descriptor length `0x71` (around
    `0x8892`): keyboard bitmap (Report ID 1), system control (ID 2), consumer
    control (ID 3), vendor-defined page `0xFF1C` usage `0x92` (ID 4,
    63-byte output + 63-byte input).
  - Strings `SONiX` / `USB DEVICE` / `DEMO` (the vendor demo string appears
    unchanged in production builds).
- End-of-flash magic `55 55 AA AA` (likely FMC/code option/option bytes or
  vendor marker).
- Images differ between V0115 and V0110 (both fit full 64 KB and share SP).
- Next analysis steps:
  1. Disassemble reset handler/main loop (capstone) to identify GPIO init and
     pin usage (matrix rows/cols, RGB rows, indicators, encoder).
  2. Parse HID report descriptors to document endpoints/report IDs.
  3. Compare with K556/K582 QMK ports to plan minimal board config.

## SonixQMK reference: K556 / K582

Fetched from `SonixQMK/qmk_firmware` (`sn32_develop`):

- K556 (TKL, 106 RGB LEDs): PID `0x50E4`, `development_board:
  sn32f240b_shared_matrix`, 6 rows × 21 cols, indicator pins B13/B14/B15,
  RGB row pins `C0,C1,C3..C12,B6..B11`.
- K582 (full-size, 104 RGB LEDs): PID `0x50D4`, same platform and matrix
  shape, `RGB_MATRIX_LED_COUNT 104`.
- Both use `MATRIX_UNSELECT_DRIVE_HIGH`, `sn32f240b_shared_matrix`,
  `SN32F2XX_PWM_OUTPUT_ACTIVE_HIGH`, `SN32F2XX_RGB_OUTPUT_ACTIVE_LOW`.

Caveat: these are templates; K550RGB-1's GPIO assignments and LED count are
different (131 keys + extra LEDs) and must be derived from the stock firmware
and continuity tests.

## Recovery / flashing tools

- Stock recovery: official `Redragon K550RGB-1 Reset.exe` (SONiX USB MCU ISP
  Tool; detects `SN32F24xB`).
- SonixQMK tools: `SonixFlasher` / `SonixQMK Toolbox` (SN32 ROM DFU
  bootloader; bootloader cannot be deleted on SN32 except 260 series).
- Hardware debug/backup: J1–J5 pads likely SWD (VDD pin 55, VSS pin 56, SWDIO
  pin 57/P0.9, SWCLK pin 58/P0.8, RESET pin 59/P3.10 on non-B VS11K09A);
  FLASH pins can also be dumped via SWD with ST-Link + `sonix_dumper`.
- QMK draft: generated port compiles for `SN32F248F` (non-B) to a 29,048-byte
  matrix-only `.bin` with RGB disabled; not flashed or hardware-tested yet.
