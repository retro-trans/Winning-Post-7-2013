"""Extract and rebuild the in-race commentary subtitles from racemsg.wpr."""

import argparse
import json
from pathlib import Path
import struct

from archive import entries, extract
from archive_catalog import nested_payload
from game_image import ARCHIVE_DATA, ARCHIVE_HEADER, Disc, ROOT, default_iso
from message_banks import JAPANESE, PRINTF_ARGUMENT


MEMBER = 189
PATH_HASH = 0x51718917
ROW_COUNT = 1023
TRAILER = b"\x05\x05\x05"
LOOKUPS = frozenset((3, 4, 6, 28, 30, 32))
TRANSLATIONS = ROOT / "work/translation/en/race-commentary.en.json"


def read_member(disc, entry):
    if entry.path_hash != PATH_HASH or entry.flags or entry.size != entry.stored_size:
        raise ValueError("Unexpected racemsg.wpr.zlib archive entry")
    _, payload = next(extract(disc, [entry]))
    return nested_payload(payload)


def source_data(disc):
    return read_member(disc, entries(disc)[MEMBER])


def parse_rows(blob):
    count, = struct.unpack_from("<I", blob)
    if count != ROW_COUNT:
        raise ValueError(f"Unexpected race commentary row count {count}")
    starts = struct.unpack_from(f"<{count}I", blob, 4)
    if starts[0] != (count + 1) * 4:
        raise ValueError("Unexpected race commentary table size")
    ends = starts[1:] + (len(blob),)
    if any(start >= end for start, end in zip(starts, ends)):
        raise ValueError("Invalid race commentary row bounds")
    rows = [blob[start:end] for start, end in zip(starts, ends)]
    if not rows[-1].endswith(TRAILER + b"\0") or any(not row.endswith(TRAILER) for row in rows[:-1]):
        raise ValueError("Invalid race commentary terminator")
    return rows


def text_spans(row):
    """Yield CP932 text runs between hard breaks and two-byte lookups."""
    end = len(row) - len(TRAILER) - row.endswith(b"\0")
    start = cursor = 0
    while cursor < end:
        code = row[cursor]
        if code >= 0x20 and code != 0x7F:
            cursor += 1
            continue
        if cursor > start:
            yield start, cursor, row[start:cursor].decode("cp932")
        if code == 0x0A:
            cursor += 1
        elif code == 0x02 and cursor + 1 < end and row[cursor + 1] in LOOKUPS:
            cursor += 2
        else:
            raise ValueError(f"Unrecognized race commentary control at {cursor:#x}")
        start = cursor
    if start < end:
        yield start, end, row[start:end].decode("cp932")


def rebuild(blob, translations):
    rows = parse_rows(blob)
    for key, edits in translations.items():
        number = int(key)
        if key != str(number) or not 0 <= number < len(rows) or not isinstance(edits, dict) or not edits:
            raise ValueError(f"Invalid race commentary row {key}")
        row = rows[number]
        spans = {str(start): (end, source) for start, end, source in text_spans(row)}
        patched = bytearray(row)
        for offset, target in sorted(edits.items(), key=lambda item: int(item[0]), reverse=True):
            if offset not in spans:
                raise ValueError(f"Invalid literal offset {offset} in race commentary row {key}")
            end, source = spans[offset]
            if not JAPANESE.search(source) or not isinstance(target, str) or not target.strip():
                raise ValueError(f"Invalid source or target in race commentary row {key} at {offset}")
            if not target.isascii() or not target.isprintable():
                raise ValueError(f"Unsupported English text in race commentary row {key} at {offset}")
            if PRINTF_ARGUMENT.findall(source) != PRINTF_ARGUMENT.findall(target):
                raise ValueError(f"Changed format arguments in race commentary row {key} at {offset}")
            patched[int(offset):end] = target.encode("ascii")
        rows[number] = bytes(patched)
    start = (len(rows) + 1) * 4
    offsets = []
    for row in rows:
        offsets.append(start)
        start += len(row)
    return struct.pack(f"<{len(rows) + 1}I", len(rows), *offsets) + b"".join(rows)


def pack_nested(blob):
    from zopfli.zlib import compress

    return struct.pack("<I", len(blob)) + compress(blob, numiterations=25)


def build_patches(disc, translations):
    index = entries(disc)
    member = index[MEMBER]
    rebuilt = rebuild(read_member(disc, member), translations)
    stored = pack_nested(rebuilt)
    capacity = min(entry.offset for entry in index if entry.stored_size and entry.offset > member.offset) - member.offset
    if len(stored) > capacity:
        raise ValueError(f"Race commentary needs {len(stored)} bytes in a {capacity}-byte extent")
    print(f"{len(translations)} race commentary rows, {len(stored)} nested bytes within a {capacity}-byte extent.")
    return (
        (ARCHIVE_HEADER, 32 + MEMBER * 24 + 16, struct.pack("<2I", len(stored), len(stored))),
        (ARCHIVE_DATA, member.offset, stored),
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--iso", type=Path, default=default_iso())
    cli.add_argument("--catalog", type=Path, help="English literal edits keyed by row and original byte offset")
    cli.add_argument("--write-source", action="store_true", help="Export the Japanese inventory under work/source")
    cli.add_argument("--output", type=Path, help="Write the rebuilt raw subtitle stream")
    args = cli.parse_args()
    if args.output and not args.catalog:
        cli.error("--output requires --catalog")
    blob = source_data(Disc(args.iso))
    inventory = [
        {"id": i, "literals": [{"start": a, "end": b, "jp": jp} for a, b, jp in text_spans(row)]}
        for i, row in enumerate(parse_rows(blob))
    ]
    count = sum(any(JAPANESE.search(span["jp"]) for span in row["literals"]) for row in inventory)
    print(f"{len(inventory)} commentary rows, {count} with Japanese text.")
    if args.write_source:
        path = ROOT / "work/source/race_commentary.json"
        path.write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(path)
    if args.catalog:
        catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
        output = rebuild(blob, catalog)
        print(f"{len(catalog)} translated rows, {len(output)} raw bytes, {len(pack_nested(output))} nested bytes.")
        if args.output:
            with args.output.open("xb") as file:
                file.write(output)
            print(args.output)


if __name__ == "__main__":
    main()
