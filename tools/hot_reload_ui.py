"""Reload in-place UI strings into a running preview with the same ELF layout."""

import argparse
import json
from pathlib import Path

from build_preview import IMAGE_BASE, TEXT_FILE_START, TRANSLATIONS, align, patch_elf
from game_image import ROOT
from psp_debug import session


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path, help="English catalog used to build the running image")
    parser.add_argument("--updated", type=Path, default=TRANSLATIONS)
    parser.add_argument("--elf", type=Path, default=ROOT / "work/source/EBOOT.ELF")
    parser.add_argument("--write", action="store_true", help="Apply the verified changes in emulator RAM")
    args = parser.parse_args()
    stock = args.elf.read_bytes()
    previous = json.loads(args.previous.read_text(encoding="utf-8"))
    updated = json.loads(args.updated.read_text(encoding="utf-8"))
    previous_elf, previous_plan = patch_elf(stock, previous)
    updated_elf, updated_plan = patch_elf(stock, updated)
    plans = {row["offset"]: row for row in previous_plan + updated_plan}
    changes = []
    for key, row in plans.items():
        if previous.get(key) == updated.get(key):
            continue
        if row["storage"] != "in place" or any(
            item["offset"] == key and item["storage"] != "in place" for item in previous_plan
        ):
            raise ValueError(f"Restart with a new ISO for relocated entry {key}")
        offset = int(key, 16)
        end = align(stock.index(0, offset) + 1, 4)
        changes.append((IMAGE_BASE + offset - TEXT_FILE_START,
                        previous_elf[offset:end], updated_elf[offset:end]))
    for address, before, after in changes[:8]:
        print(f"{address:#010x}: {before.rstrip(bytes(1))!r} -> {after.rstrip(bytes(1))!r}")
    print(f"{len(changes)} UI slots")
    if not args.write or not changes:
        return
    with session() as debugger:
        debugger.halt()
        for address, before, _ in changes:
            if debugger.read(address, len(before)) != before:
                raise ValueError(f"Live memory and previous build differ at {address:#x}")
        written = []
        try:
            for address, before, after in changes:
                written.append((address, before))
                debugger.write(address, after)
                if debugger.read(address, len(after)) != after:
                    raise RuntimeError(f"Read-back failed at {address:#x}")
        except Exception:
            for address, before in reversed(written):
                debugger.write(address, before)
            raise


if __name__ == "__main__":
    main()
