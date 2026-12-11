"""Decode and repack the race-name directory in DATA.UNB member 422."""

import argparse
import json
from pathlib import Path
import struct

from archive import entries, extract
from game_image import ARCHIVE_DATA, Disc, ROOT, default_iso
from message_banks import JAPANESE


INDEX = 422
PATH_HASH = 0xB05B6CB9
COUNT = 4076
TABLE_SIZE = COUNT * 2
STOCK_SIZE = TABLE_SIZE + 0x11428
TRANSLATIONS = ROOT / "work/translation/en/race-names.en.json"


def parse_race_names(payload):
    offsets = struct.unpack_from(f"<{COUNT}H", payload)
    if offsets[0] != 0:
        raise ValueError("Unexpected first race-name offset")
    positions = sorted({TABLE_SIZE + offset * 2 for offset in offsets})
    if positions[-1] >= len(payload):
        raise ValueError("The last race name is outside the member")
    names = {}
    for start, end in zip(positions, positions[1:] + [len(payload)]):
        terminator = payload.find(b"\0", start, end)
        if terminator <= start or any(memoryview(payload)[terminator:end]):
            raise ValueError(f"Invalid race name at {start:#x}")
        if end != len(payload) and end != ((terminator + 2) & ~1):
            raise ValueError(f"Invalid race-name alignment at {start:#x}")
        value = payload[start:terminator].decode("cp932")
        if not value.isprintable():
            raise ValueError(f"Invalid race name at {start:#x}")
        names[start] = value
    rows = []
    for index, offset in enumerate(offsets):
        position = TABLE_SIZE + offset * 2
        rows.append({"id": index, "offset": position, "jp": names[position]})
    return rows


def rebuild_race_names(payload, translations):
    rows = parse_race_names(payload)
    remaining = dict(translations)
    names = bytearray()
    offsets = []
    pool = {}
    for row in rows:
        key = str(row["id"])
        if key in remaining:
            target = remaining.pop(key)
            if not isinstance(target, str) or not target.strip() or not target.isascii() or not target.isprintable():
                raise ValueError(f"Invalid English race label {key}")
            name = target.encode("ascii")
        else:
            start = row["offset"]
            name = payload[start:payload.index(b"\0", start)]
        if name not in pool:
            pool[name] = len(names) // 2
            names.extend(name)
            names.extend(bytes(2 - len(name) % 2))
        offsets.append(pool[name])
    if remaining:
        raise ValueError(f"Unknown race IDs: {', '.join(remaining)}")
    # The game copies the name area into a fixed buffer at startup. The
    # lookup routines index individual offsets and read NUL-terminated names.
    used = TABLE_SIZE + len(names)
    if used > STOCK_SIZE:
        raise ValueError(f"Race table needs {used} bytes in its {STOCK_SIZE}-byte runtime allocation")
    packed = struct.pack(f"<{COUNT}H", *offsets) + names
    return packed.ljust(STOCK_SIZE, b"\0")


def build_patches(disc, translations):
    member = entries(disc)[INDEX]
    if member.path_hash != PATH_HASH or member.flags or (member.size, member.stored_size) != (STOCK_SIZE, STOCK_SIZE):
        raise ValueError("Unexpected raw archive record for the race-name table")
    _, payload = next(extract(disc, [member]))
    rebuilt = rebuild_race_names(payload, translations)
    rows = parse_race_names(rebuilt)
    last = max(row["offset"] for row in rows)
    used = (rebuilt.index(b"\0", last) + 2) & ~1
    print(f"{len(translations)} race labels. Pool uses {used} of {STOCK_SIZE} bytes in the stock table.")
    return ((ARCHIVE_DATA, member.offset, rebuilt),)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iso", type=Path, default=default_iso())
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    disc = Disc(args.iso)
    member = entries(disc)[INDEX]
    if member.path_hash != PATH_HASH:
        raise ValueError("Unexpected archive member identity for the race-name table")
    _, payload = next(extract(disc, [member]))
    races = parse_race_names(payload)
    names = {row["jp"] for row in races}
    print(f"{len(races)} race-name records, {len(names)} distinct strings, "
          f"{sum(bool(JAPANESE.search(name)) for name in names)} distinct Japanese strings")
    if args.write:
        path = ROOT / "work/source/race_names.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(races, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(path)


if __name__ == "__main__":
    main()
