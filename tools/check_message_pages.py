"""Check the installed HD archive via the page loader's two tables and row map."""

import argparse
import json
from pathlib import Path
import re
import struct

from build_preview import BANK_TABLE, PROGRAM, TEXT_FILE_START
from game_image import Disc, EBOOT, MESSAGE, ROOT, SECTOR, default_iso
from message_banks import (BANK_BUFFER, EXPECTED_BANKS, EXPECTED_ROWS, JAPANESE, literal_spans,
                           parse, replace_literals)
from message_pages import DIRECTORY_HI, DIRECTORY_LO, LOOKUP


def check(disc):
    elf = disc.read(EBOOT)
    blob = disc.read(MESSAGE)
    pages = parse(blob)
    phoff, = struct.unpack_from("<I", elf, 28)
    stride, count = struct.unpack_from("<HH", elf, 42)
    segments = [PROGRAM.unpack_from(elf, phoff + stride * i) for i in range(count)]

    def locate(address):
        seg, = [s for s in segments if s[0] == 1 and s[2] <= address < s[2] + s[4]]
        return seg[1] + address - seg[2]

    def half(off):
        return struct.unpack_from("<H", elf, off)[0]

    entry = disc.files[MESSAGE]
    with disc.path.open("rb") as f:
        f.seek(entry.directory_record + 2)
        expected = b"".join(struct.pack("<I", n) + struct.pack(">I", n) for n in (entry.lba, len(blob)))
        if f.read(16) != expected or entry.offset + len(blob) > min(x for x in disc.extents if x > entry.offset):
            raise ValueError("Invalid WP7MSG directory entry or overlap")
    if disc.volume_sectors != (disc.size // SECTOR,) * 2:
        raise ValueError("Unexpected volume size")

    directory = locate((half(DIRECTORY_HI) << 16) + struct.unpack_from("<h", elf, DIRECTORY_LO)[0])
    edges = struct.unpack_from(f"<{len(pages)+1}I", elf, directory)
    if edges != tuple(p.offset for p in pages) + (len(blob),):
        raise ValueError("Cache page boundary mismatch")
    if struct.unpack_from(f"<{EXPECTED_BANKS}I", elf, BANK_TABLE) != edges[:EXPECTED_BANKS]:
        raise ValueError("Primary directory mismatch")
    hook = TEXT_FILE_START + LOOKUP
    code = locate(LOOKUP + 12 + (half(hook) << 16) + half(hook + 8))
    start = code + half(code)
    if start + (len(pages) - EXPECTED_BANKS + 1) * 8 != directory:
        raise ValueError("Unexpected map size")
    ranges = list(struct.iter_unpack("<HHI", elf[start:directory]))
    if ranges.pop() != (0, 0, 0):
        raise ValueError("Unterminated row range table")
    mapping = {}
    for first, length, adjustment in ranges:
        for key in range(first, first + length):
            if key in mapping:
                raise ValueError("Overlapping overflow ranges")
            mapping[key] = key + adjustment
    seen = set()
    for p in pages:
        if p.end - p.offset > BANK_BUFFER:
            raise ValueError("Page exceeds cache capacity")
        for row in p.rows:
            key = row.bank * 1000 + row.index
            bank, i = divmod(mapping.get(key, key), 1000)
            off = edges[bank]
            count, = struct.unpack_from("<H", blob, off)
            pos = off + struct.unpack_from("<H", blob, off + 2 + i * 2)[0]
            if i >= count or pos != row.offset or pos in seen or pos + len(row.data) > edges[bank+1]:
                raise ValueError(f"Invalid physical target for {row.identifier}")
            if key == 16377:
                for token in (b'\x02\x38\xc8\x01"', b'\x02\x39\xc8\x01"'):
                    if row.data.count(token) != 2 or token + b" yen" in row.data:
                        raise ValueError("Check both balance and bet limit units in B16.377")
            seen.add(pos)
    if len(seen) != EXPECTED_ROWS or len(mapping) != sum(len(p.rows) for p in pages[EXPECTED_BANKS:]):
        raise ValueError("Incomplete logical row map")
    print(f"{len(seen)} unique row starts, {len(pages)} cache pages, {len(mapping)} overflow rows")

    stock = parse(Disc(default_iso()).read(MESSAGE))
    manager = stock[22].rows[54]
    catalog = json.loads((ROOT / "work/translation/en/post-parade-draft.en.json").read_text(encoding="utf8"))
    line, = (r.data for page in pages for r in page.rows if r.identifier == "B22.054")
    if (line != replace_literals(manager, catalog["B22.054"])
            or line.count(b"\x02\x1d\xc8") != 6 or line.count(b"\x02\x01\xca") != 3):
        raise ValueError("Farm introduction must retain all three manager and foal variants")
    check_events(pages, stock[9], 9, "post-parade-draft.en.json", "jockey")
    check_events(pages, stock[10], 10, "auction-dialogue.en.json", "auction")
    check_events(pages, stock[59], 59, "breeding-events.en.json", "breeding and owner")
    check_sale_reports(pages[10].rows)
    check_articles(disc, pages, stock)


def check_articles(disc, pages, stock):
    """Read through the logical article links, including every split bank."""
    from archive import entries
    from horse_bios import biographies, english_articles

    rows = {r.identifier: r.data for page in pages for r in page.rows}
    records = biographies(disc, entries(disc), disc.read(EBOOT))
    missing = [x["id"] for x in records if any(
        JAPANESE.search(t) for _, _, t in literal_spans(rows[x["id"]]))]
    if missing:
        raise ValueError(f"{len(missing)} articles still contain Japanese, starting at {missing[0]}")
    catalog = json.loads((ROOT / "work/translation/en/horse-bios.en.json").read_text(encoding="utf8"))
    expected = english_articles(stock)
    for key, data in expected.items():
        if rows[key] != data:
            raise ValueError(f"Installed biography differs from the catalog at {key}")
        # Compare the literal stream independently of the distribution of
        # bytes across the original hiragana/katakana switches.
        raw = data.replace(b"\x1bH", b"").replace(b"\x1bK", b"")
        raw = raw.replace(b'\x02\x37\xd0\x01"', b"G").replace(b'\x01"', b"")
        if raw != catalog[key].encode("ascii") + b"\x05\x05\x05":
            raise ValueError(f"Biography round trip failed at {key}")
    print(f"{len(records)} English biography links, {len(expected)} new articles round-tripped")


def check_sale_reports(rows):
    """Both secretary voices grade time and market interest independently."""
    for index in (203, 204):
        reports = rows[index].data.split(b"\x05\x05\x05")
        if index == 203:
            if reports.pop(0) != b"\x05\x05\x04\x02\x19i\x01C\xdc'":
                raise ValueError("Unexpected casual voice redirect")
        if reports.pop() or len(reports) != 24:
            raise ValueError(f"Unexpected training sale branch count in {index}")
        descriptions = [
            (b"superbly", b"very well", b"reasonably well", b"unremarkable"),
            (b"fantastic", b"really well", b"fairly well", b"turn any heads"),
        ][index - 203]
        for n, report in enumerate(reports):
            speed, interest = divmod(n, 6)
            clock = (b"110", b"114", b"118", None)[speed]
            rating = (b"90", b"70", b"50", b"30", b"10", None)[interest]
            when = report.split(b'\x01"', 1)[0]
            if (re.findall(rb"\x028d\x04<%(\d+)", when) != ([clock] if clock else [])
                    or re.findall(rb"\x02\x0an\x04}%(\d+)", when) != ([rating] if rating else [])
                    or report.count(b"\x02As") != 1 or descriptions[speed] not in report):
                raise ValueError(f"Training sale mismatch in B10.{index} branch {n}")
    print("48 training sale assessments with matching time and interest brackets")


def check_events(pages, original, bank, filename, label):
    catalog = json.loads((ROOT / "work/translation/en" / filename).read_text(encoding="utf8"))
    records = {r.identifier: r.data for p in pages for r in p.rows if r.bank == bank}
    if set(records) != {r.identifier for r in original.rows}:
        raise ValueError(f"Unexpected {label} row IDs")
    links = 0
    for row in original.rows:
        text = records[row.identifier]
        edits = catalog.get(row.identifier)
        if text != (replace_literals(row, edits) if edits else row.data):
            raise ValueError(f"Unexpected {label} text or controls in {row.identifier}")
        if any(JAPANESE.search(t) for _, _, t in literal_spans(text)):
            raise ValueError(f"Japanese remains in {row.identifier}")
        calls = re.findall(rb"\x01[CJ]..", text, re.S)
        if calls != re.findall(rb"\x01[CJ]..", row.data, re.S):
            raise ValueError(f"Call target changed in {row.identifier}")
        links += len(calls)
    print(f"{len(records)} {label} rows, {links} calls, {pages[bank].end - pages[bank].offset} bytes on page {bank}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("image", type=Path)
    check(Disc(cli.parse_args().image))
