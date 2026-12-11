"""Inventory and extract the sector-aligned DATA.UNH / DATA.UNB archive."""

import argparse
from collections import Counter
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import struct
import zlib

from game_image import ARCHIVE_DATA, ARCHIVE_HEADER, Disc, ROOT, SECTOR, default_iso


@dataclass(frozen=True)
class Entry:
    index: int
    offset: int
    path_hash: int
    flags: int
    size: int
    stored_size: int

    @property
    def filename(self):
        return f"{self.index:03d}-{self.path_hash:08x}.bin"


def entries(disc):
    header = disc.read(ARCHIVE_HEADER)
    if header[:4] != b"UNTH" or disc.read(ARCHIVE_DATA, 0, 4) != b"UNTB":
        raise ValueError("Expected an UNTH/UNTB pair")
    count, = struct.unpack_from("<I", header, 4)
    if len(header) != 32 + count * 24:
        raise ValueError("Archive index size does not match the record count")
    container_size = disc.files[ARCHIVE_DATA].size
    index = []
    for i, (offset, high_offset, key, flags, size, stored) in enumerate(
        struct.iter_unpack("<6I", memoryview(header)[32:])
    ):
        if high_offset or offset % SECTOR or offset + stored > container_size:
            raise ValueError(f"Invalid archive extent in record {i}")
        index.append(Entry(i, offset, key, flags, size, stored))
    active = sorted((entry for entry in index if entry.stored_size), key=lambda entry: entry.offset)
    for first, second in zip(active, active[1:]):
        if first.offset + first.stored_size > second.offset:
            raise ValueError(f"Overlapping active archive entries {first.index} and {second.index}")
    return index


def extract(disc, index):
    """Yield verified data one member at a time, without copying DATA.UNB."""
    base = disc.files[ARCHIVE_DATA].offset
    with disc.path.open("rb") as input_file:
        for entry in index:
            if entry.stored_size == 0:
                continue
            input_file.seek(base + entry.offset)
            blob = input_file.read(entry.stored_size)
            if entry.stored_size != entry.size:
                decompressor = zlib.decompressobj()
                blob = decompressor.decompress(blob, entry.size + 1)
                if not decompressor.eof or decompressor.unused_data:
                    raise ValueError(f"Invalid zlib stream for {entry.filename}")
            if len(blob) != entry.size:
                raise ValueError(f"Unexpected decoded length for {entry.filename}")
            yield entry, blob


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iso", type=Path, default=default_iso())
    parser.add_argument("--write", action="store_true", help="Write the verified files to work/source/archive")
    args = parser.parse_args()
    disc = Disc(args.iso)
    index = entries(disc)
    shapes = Counter()
    destination = ROOT / "work/source/archive"
    if args.write:
        destination.mkdir(parents=True, exist_ok=True)
    for entry, payload in extract(disc, index):
        shapes["raw" if entry.stored_size == entry.size else "zlib"] += 1
        if args.write:
            (destination / entry.filename).write_bytes(payload)
    print(f"{len(index)} records, {shapes['raw']} raw, {shapes['zlib']} zlib, {len(index) - shapes.total()} empty")
    if args.write:
        (destination / "index.json").write_text(
            json.dumps([asdict(entry) for entry in index], indent=2) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    main()
