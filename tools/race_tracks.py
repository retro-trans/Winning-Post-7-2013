"""Decode the 62 fixed-width racecourse names in DATA/_ROOT/RC_TK.WP7."""

import argparse
import json
from pathlib import Path

from archive import entries, extract
from game_image import ARCHIVE_DATA, Disc, ROOT, default_iso


MEMBER = 624
PATH_HASH = 0xf9581b24
COUNT = 62
RECORD_SIZE = 48
NAME_SIZE = 24
TRANSLATIONS = ROOT / "work/translation/en/race-tracks.en.json"


def source_data(disc):
    member = entries(disc)[MEMBER]
    if member.path_hash != PATH_HASH or member.flags or member.size != member.stored_size:
        raise ValueError("Unexpected racecourse archive member")
    return next(extract(disc, [member]))


def parse_names(payload):
    if len(payload) != COUNT * RECORD_SIZE:
        raise ValueError("Invalid racecourse table size")
    names = []
    for start in range(0, len(payload), RECORD_SIZE):
        text, separator, padding = payload[start:start + NAME_SIZE].partition(b"\0")
        if not text or not separator or any(value != 0xFF for value in padding):
            raise ValueError(f"Invalid racecourse name at {start:#x}")
        names.append(text.decode("cp932"))
    return names


def rebuild(payload, translations):
    parse_names(payload)
    result = bytearray(payload)
    for key, name in translations.items():
        number = int(key)
        if key != str(number) or not 0 <= number < COUNT:
            raise ValueError(f"Unknown racecourse {key}")
        if not isinstance(name, str) or not name.strip() or not name.isascii() or not name.isprintable():
            raise ValueError(f"Invalid English racecourse name {key}")
        encoded = name.encode("ascii") + b"\0"
        if len(encoded) > NAME_SIZE:
            raise ValueError(f"Racecourse name {key} exceeds its original field")
        start = number * RECORD_SIZE
        result[start:start + NAME_SIZE] = encoded.ljust(NAME_SIZE, b"\xff")
    return bytes(result)


def build_patches(disc, translations):
    member, payload = source_data(disc)
    packed = rebuild(payload, translations)
    print(f"{len(translations)} racecourse names in the original record widths.")
    return ((ARCHIVE_DATA, member.offset, packed),)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iso", type=Path, default=default_iso())
    parser.add_argument("--write-source", action="store_true")
    args = parser.parse_args()
    _, payload = source_data(Disc(args.iso))
    names = parse_names(payload)
    print(f"{len(names)} racecourse names.")
    if args.write_source:
        path = ROOT / "work/source/race_tracks.json"
        path.write_text(json.dumps(names, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(path)


if __name__ == "__main__":
    main()
