"""Resolve DATA.UNH file names and identify members that may carry text."""

import argparse
from collections import Counter
from dataclasses import asdict
import json
from pathlib import Path
import re
import struct
import zlib

from archive import entries, extract
from build_preview import ORIGINAL_ELF, check_source
from game_image import Disc, ROOT, default_iso


DATA_PATH = re.compile(rb"(?<![!-~])DATA/[A-Za-z0-9_./-]+\.[A-Za-z0-9]{2,6}(?=\0)")
TEXT_TABLES = (".wp7", ".wp6", ".wpr", ".dat")
GRAPHICS = (".ftx", ".fts", ".sdf", ".bin")
SOUND = (".sd", ".at3")


def path_hash(path):
    """Match the filename hash at PSP address 0x08c2fc30."""
    root, sep, relative = path.partition(b"/")
    if root.upper() != b"DATA" or not sep or not relative:
        raise ValueError("Expected an archive name rooted at DATA/")
    value = 0x7D2B89DD
    for index, char in enumerate(relative.upper()):
        value = ((value + char + index) * 0x6C078965 + 7) & 0xFFFFFFFFFFFFFFFF
    return (value >> 8) & 0xFFFFFFFF


def resolve_names(index, elf):
    check_source(elf, ORIGINAL_ELF, "Decrypted ELF")
    hashes = {}
    for name in sorted(set(DATA_PATH.findall(elf))):
        key = path_hash(name)
        if hashes.setdefault(key, name) != name:
            raise ValueError(f"Several embedded archive paths match 0x{key:08x}")
    names = {}
    for entry in index:
        if entry.path_hash not in hashes:
            raise ValueError(f"No embedded archive path for member {entry.filename}")
        names[entry.index] = hashes[entry.path_hash].decode("ascii")
    return names


def review_type(name):
    normalized = name.lower().removesuffix(".zlib")
    if normalized.startswith("data/font/"):
        return "font"
    if normalized.startswith("data/broadcast/") or normalized.endswith("kvs.dat"):
        return "broadcast data"
    if normalized.endswith(TEXT_TABLES):
        return "game data"
    if normalized.endswith(GRAPHICS):
        return "visual or binary asset"
    if normalized.endswith(SOUND):
        return "audio"
    return "unclassified"


def nested_payload(payload):
    if len(payload) < 6:
        raise ValueError("Empty inner archive member")
    size, = struct.unpack_from("<I", payload)
    decoder = zlib.decompressobj()
    output = decoder.decompress(payload[4:], size + 1)
    if len(output) != size or not decoder.eof or decoder.unused_data:
        raise ValueError("Invalid size or end marker in inner zlib member")
    return output


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--iso", type=Path, default=default_iso())
    cli.add_argument("--elf", type=Path, default=ROOT / "work/source/EBOOT.ELF")
    cli.add_argument("--write", action="store_true", help="Write the named inventory and inner payloads")
    args = cli.parse_args()
    disc = Disc(args.iso)
    index = entries(disc)
    names = resolve_names(index, args.elf.read_bytes())
    result = [{**asdict(entry), "path": names[entry.index], "review": review_type(names[entry.index])}
              for entry in index]
    nested = [entry for entry in index if names[entry.index].lower().endswith(".zlib")]
    directory = ROOT / "work/source"
    for entry, payload in extract(disc, nested):
        decoded = nested_payload(payload)
        result[entry.index]["inner_size"] = len(decoded)
        if args.write:
            target = directory / "nested-archive" / names[entry.index].removesuffix(".zlib")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(decoded)
    active = [row for row in result if row["stored_size"]]
    print(f"{len(active)} populated and {len(index) - len(active)} empty records named, "
          f"{len(set(row['path'] for row in active))} populated paths, {len(nested)} nested zlib streams.")
    print(json.dumps(Counter(row["review"] for row in active), sort_keys=True))
    if args.write:
        target = directory / "archive-files.json"
        target.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(target)


if __name__ == "__main__":
    main()
