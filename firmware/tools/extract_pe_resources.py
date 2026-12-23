#!/usr/bin/env python3
"""Extract firmware payloads from a Redragon SONiX ISP tool (PE .exe).

Two payload layouts have been seen:
  * RCDATA id 4000 -> raw 64 KB SN32 firmware image (2021 K550RGB-1 Reset.exe)
    and smaller RCDATA ids with strings / ZIP settings (ZIP contains
    Settings/... files).
  * RCDATA type "DOWNLOAD" -> language 0 / 2052 blobs + JSON config (2022
    update firmware.exe, VS11K033A / 320f branch).

Requires: pip install pefile
"""
from __future__ import annotations

import argparse
import hashlib
import io
import re
import zipfile
from pathlib import Path

import pefile


def safe_name(value) -> str:
    if isinstance(value, bytes):
        value = value.decode("utf-8", "replace")
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", str(value))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("exe", type=Path, help="installer / ISP tool .exe")
    ap.add_argument("-o", "--out", type=Path, default=Path("extracted"), help="output dir")
    args = ap.parse_args()

    pe = pefile.PE(str(args.exe))
    args.out.mkdir(parents=True, exist_ok=True)
    stem = safe_name(args.exe.stem)

    for type_entry in pe.DIRECTORY_ENTRY_RESOURCE.entries:
        rtype = type_entry.name.string.decode("utf-8", "replace") if type_entry.name else type_entry.id
        for name_entry in type_entry.directory.entries:
            rname = name_entry.name.string.decode("utf-8", "replace") if name_entry.name else name_entry.id
            for lang_entry in name_entry.directory.entries:
                data = pe.get_data(lang_entry.data.struct.OffsetToData, lang_entry.data.struct.Size)
                if not (str(rtype) == "DOWNLOAD" or rtype == 10 or str(rtype).upper() == "RCDATA"):
                    continue
                is_zip = data[:4] == b"PK\x03\x04"
                is_text = data[:1] in (b"{", b"[") or b'"device"' in data[:2000]
                ext = ".zip" if is_zip else ".json" if is_text else ".bin"
                out = args.out / f"{stem}__{safe_name(rtype)}__{safe_name(rname)}__{lang_entry.id}{ext}"
                out.write_bytes(data)
                md5 = hashlib.md5(data).hexdigest()
                print(f"{out}  size={len(data)} md5={md5}")
                if is_zip:
                    with zipfile.ZipFile(io.BytesIO(data)) as z:
                        for info in z.infolist():
                            if info.is_dir():
                                continue
                            member = args.out / f"{stem}__zip__{safe_name(info.filename)}"
                            member.write_bytes(z.read(info))
                            print(f"  -> {member}  size={info.file_size}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
