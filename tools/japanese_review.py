"""Inventory remaining Japanese in a built ISO. Reports stay in work/source."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import struct

from PIL import Image
from archive import entries, extract
from archive_catalog import DATA_PATH, nested_payload, path_hash, review_type
from build_preview import PSP_RELOCATIONS, READ_ONLY, SECTION, TEXT_FILE_START, string_references
from coverage import EB_FIELDS, NULL_FIELDS, UTF16_FIELDS, candidate, fields
from ftx_inventory import indexed_png, texture_pages
from game_image import Disc, EBOOT, MESSAGE, ROOT
from message_banks import JAPANESE, literal_spans, parse
from name_tables import encoded_names
from horse_bios import biographies


OUT = ROOT / "work/source/japanese-review"
RESIDUAL = re.compile(rb"(?:[\x81-\x9f\xe0-\xfc][\x40-\x7e\x80-\xfc]|[\xa1-\xdf])+")

# Fixed-width fields, followed by a compressed kana sort key. Bounds come
# from the v1.02 tables. Both scenario copies use the same layouts.
# Each tuple is (bytes per record, surname, given name, reading, kind).
PEOPLE = {
    "HU_DFM": (28, 2, None, 15, "Breeder"),
    "HU_RFM": (48, 16, None, 29, "Farm"),
    "HU_JT": (32, 4, 11, 18, "Jockey / trainer"),
    "HU_DBR": (32, 4, 11, 18, "Breeding staff"),
    "HU_UBR": (40, 12, 19, 26, "Breeding staff"),
    "HU_DOW": (44, 16, 23, 30, "Owner"),
    "HU_ROW": (100, 30, 37, 44, "Owner"),
    "HU_SC": (32, 4, 11, 18, "Secretary"),
    "HU_PE": (32, 4, 11, 18, "Personnel"),
}


def roster_names(payload, table):
    stride, surname, given, kana, role = PEOPLE[table]
    if len(payload) % stride:
        raise ValueError(f"Incomplete record in {table}")
    for pos in range(0, len(payload), stride):
        record = payload[pos:pos + stride]
        row = pos // stride
        identifier = row + (30 if table == "HU_DFM" else 0)
        if table in ("HU_SC", "HU_PE"):
            identifier, = struct.unpack_from("<H", record)
        if table == "HU_ROW" and record[57]:
            club = record[57:71].split(b"\0", 1)[0].decode("cp932")
            yield dict(id=identifier, row=row, offset=pos + 57, role="Club", jp=club)
        family = record[surname:given or kana].split(b"\0", 1)[0].decode("cp932")
        first = record[given:kana].split(b"\0", 1)[0].decode("cp932") if given else ""
        if not family and not first:
            continue
        text = (family + " " + first).strip()
        reading = record[kana:kana + 13].split(b"\0", 1)[0]
        if not text.isprintable() or any(c > 0x56 and c != 0xfe for c in reading):
            raise ValueError(f"Unexpected {table} name at {pos:#x}")
        # This key can encode a racing alias instead of the printed name.
        sort_key = "".join("ー" if c == 0xfe else chr(0x3040 + c) for c in reading)
        yield dict(id=identifier, row=row, offset=pos + surname, role=role, jp=text, kana=sort_key)


def short_context(prefix):
    # A nearby command is a classification hint, not a full script decoder.
    for skip in (0, 1):
        before = prefix[:len(prefix) - skip]
        if before.endswith(b"\x02"):
            return "02"
        if before.endswith((b"\x01C", b"\x01J")):
            return before[-2:].hex().upper()
    return "unclassified"


def scripts(disc, short_hits=None):
    for page in parse(disc.read(MESSAGE)):
        for row in page.rows:
            raw = bytearray(row.data)
            spans = []
            for start, end, jp in literal_spans(row.data):
                raw[start:end] = bytes(end - start)
                if JAPANESE.search(jp):
                    spans.append(dict(start=start, end=end, jp=jp))
            for match in RESIDUAL.finditer(raw):
                jp = match[0].decode("cp932", "replace")
                length = len(JAPANESE.findall(jp))
                if length >= 3:
                    spans.append(dict(start=match.start(), end=match.end(), jp=jp, unparsed=True))
                elif length and short_hits is not None:
                    start = match.start()
                    prefix = bytes(raw[max(0, start - 3):start])
                    short_hits.append(dict(id=row.identifier, start=start, prefix=prefix.hex(),
                                           data=match[0].hex(), context=short_context(prefix)))
            if spans:
                yield dict(id=row.identifier, offset=row.offset, spans=sorted(spans, key=lambda s: s["start"]))


def code_references(elf):
    # Restrict this hint to base-zero LUI / ADDIU or loads with matching
    # registers and paired relocation records in the executable section.
    table, = struct.unpack_from("<I", elf, 32)
    count, = struct.unpack_from("<H", elf, 48)
    result = defaultdict(list)
    for i in range(count):
        _, kind, _, _, start, size, _, target, _, stride = SECTION.unpack_from(elf, table + i * SECTION.size)
        if kind != PSP_RELOCATIONS or target != 1:
            continue
        if stride != 8 or size % stride:
            raise ValueError("Unexpected text relocation list")
        upper = {}
        for address, info in struct.iter_unpack("<2I", elf[start:start + size]):
            if info not in (5, 6):
                continue
            at = TEXT_FILE_START + address
            instruction, = struct.unpack_from("<I", elf, at)
            opcode = instruction >> 26
            if info == 5 and opcode == 15:
                upper[instruction >> 16 & 31] = (at, (instruction & 0xffff) << 16)
            if info == 6 and opcode in (9, 32, 33, 35, 36, 37):
                reg = instruction >> 21 & 31
                if reg not in upper:
                    continue
                hi, value = upper[reg]
                low, = struct.unpack_from("<h", elf, at)
                dest = value + low + TEXT_FILE_START
                if 0 < at - hi <= 128 and READ_ONLY[0] <= dest < READ_ONLY[1]:
                    result[dest].append([hi, at])
    return result


FULLWIDTH_LATIN = re.compile(r"[\uff10-\uff19\uff21-\uff3a\uff41-\uff5a]")


def executable(elf):
    start, end = READ_ONLY
    pointers = string_references(elf)
    code = code_references(elf)
    # Keep even single-character units. These include lookup keys, strings
    # shadowed by HD code and inactive assets. Do not patch them in bulk.
    by_offset = {}
    for item in fields(elf[start:end], EB_FIELDS, 0):
        if not (JAPANESE.search(item["jp"]) or FULLWIDTH_LATIN.search(item["jp"])):
            continue
        item["offset"] += start
        by_offset[item["offset"]] = item
    # A string can follow a nonzero binary field with no delimiter. Probe
    # referenced starts too, retaining their provenance for manual review.
    starts = set(code) | {addr + TEXT_FILE_START for addr in pointers}
    for at in starts - by_offset.keys():
        stop = elf.find(b"\0", at, end)
        if stop <= at:
            continue
        try:
            value = elf[at:stop].decode("cp932")
        except UnicodeDecodeError:
            continue
        if candidate(value, 0) and (JAPANESE.search(value) or FULLWIDTH_LATIN.search(value)):
            by_offset[at] = dict(offset=at, encoding="cp932", jp=value, referenced_start=True)
    for offset, item in sorted(by_offset.items()):
        if not JAPANESE.search(item["jp"]):
            item["fullwidth_only"] = True
        item["id"] = f"ELF-{offset:06X}"
        item["code_pairs"] = code.get(offset, [])
        item["data_pointers"] = pointers.get(offset - TEXT_FILE_START, [])
        yield item


def review_images(data, page):
    """Read the offset list of each palette variant and direct RGBA page."""
    if page["indexed8"]:
        yield "", indexed_png(data, page)
        return
    start, end = page["start"], page["end"]
    width, height = page["width"], page["height"]
    count, = struct.unpack_from("<H", data, start + 2)
    offsets = [start + 16 * n for n in struct.unpack_from(f"<{count + 1}I", data, start + 0x50)]
    pixels = offsets[0] + 16
    if page["format"] == 0 and not count and pixels + 4 * width * height == end:
        rgba = bytearray(data[pixels:end])
        rgba[3::4] = bytes(min(255, a * 2) for a in rgba[3::4])
        yield "", Image.frombytes("RGBA", (width, height), bytes(rgba))
        return
    if page["format"] != 19 or not count or offsets[1] != pixels + width * height:
        raise ValueError(f"Unknown FTX layout {page}")
    for i, (a, b) in enumerate(zip(offsets[1:], offsets[2:] + [end])):
        if b - a != 0x410 or data[a:a + 4] != b"\x40\x80\0\0":
            raise ValueError(f"Invalid palette {i} for {page}")
        variant = dict(page, indexed8=True, start=pixels - 0x70, end=b)
        yield f"-clut{i:02}", indexed_png(data, variant)


def scan(disc, write=False, pictures=False):
    elf = disc.read(EBOOT)
    names = {path_hash(name): name.decode("ascii") for name in DATA_PATH.findall(elf)}
    if write:
        OUT.mkdir(parents=True, exist_ok=True)
    images = OUT / "images"
    if pictures:
        images.mkdir(parents=True, exist_ok=True)

    def save(name, records):
        if write:
            (OUT / name).write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def picture(name, data):
        if pictures:
            if isinstance(data, bytes):
                (images / name).write_bytes(data)
            else:
                data.save(images / name)

    short_hits = []
    messages = sorted(scripts(disc, short_hits), key=lambda r: r["id"])
    save("short-runs.json", short_hits)
    script_rows = sum(len(bank.rows) for bank in parse(disc.read(MESSAGE)))
    ui = list(executable(elf))
    save("messages.json", messages)
    save("executable.json", ui)
    bios = biographies(disc, entries(disc), elf)
    missing = {r["id"] for r in messages}
    for item in bios:
        item["japanese"] = item["id"] in missing
    save("biographies.json", bios)
    print("Sample IDs", [r["id"] for r in messages[:3]], [r["id"] for r in ui[:3]])
    counts = Counter()
    counts["biographies"] = len(bios)
    counts["japanese_biographies"] = sum(r["japanese"] for r in bios)
    assets = []
    names_for_review = []
    tables = OUT / "tables"
    if write:
        tables.mkdir(exist_ok=True)
    for entry, payload in extract(disc, entries(disc)):
        name = names[entry.path_hash]
        row = dict(member=entry.index, path=name, kind=review_type(name))
        assets.append(row)
        if name.lower().endswith(".zlib"):
            payload = nested_payload(payload)
        if name.lower().removesuffix(".zlib").endswith(".ftx"):
            pages = texture_pages(payload)
            counts["ftx_files"] += 1
            counts["ftx_pages"] += len(pages)
            row["pages"] = len(pages)
            for page in pages:
                if page["indexed8"] and not pictures:
                    counts["ftx_images"] += 1
                    continue
                for suffix, png in review_images(payload, page):
                    counts["ftx_images"] += 1
                    picture(f"{entry.index:03}-{page['page']:02}{suffix}.png", png)
        elif row["kind"] in ("game data", "broadcast data"):
            stem = name.rsplit("/", 1)[-1].upper()
            if stem == "HR_HN.WP7":
                for horse in encoded_names(payload):
                    jp, latin = horse["fields"]
                    names_for_review.append(dict(member=entry.index, id=horse["id"], offset=jp["offset"],
                                                 jp=jp["text"], latin=latin["text"]))
                    counts["horse_names"] += 1
            table = stem.removesuffix(".WP7").removesuffix("2")
            if table == "HR_LH":
                # Two printed names and a blank terminator record. The bytes
                # preceding the names do not follow the HU_* reading scheme.
                if len(payload) != 96 or any(payload[64:]):
                    raise ValueError("Unexpected HR_LH layout")
                for i in range(2):
                    at = i * 32 + 18
                    printed, end, _ = payload[at:at + 13].partition(b"\0")
                    name = printed.decode("cp932")
                    if not end or not name or not name.isprintable():
                        raise ValueError(f"Invalid HR_LH name at {at:#x}")
                    names_for_review.append(dict(member=entry.index, id=i, offset=at,
                                                 role="HR_LH name", jp=name))
                    counts["extra_names"] += 1
            if table in PEOPLE:
                for item in roster_names(payload, table):
                    names_for_review.append(dict(member=entry.index, **item))
                    counts["roster_fields"] += 1
            hits = list(fields(payload, NULL_FIELDS, 1, group=1))
            hits.extend(fields(payload, UTF16_FIELDS, 3, encoding="utf-16-le", group=1))
            row["possible_fields"] = len(hits)
            counts["tables"] += 1
            counts["possible_fields"] += len(hits)
            if hits:
                save(f"tables/{entry.index:03}.json", hits)
    save("archive.json", assets)
    save("names.json", names_for_review)
    movies = []
    for path in disc.files:
        if path.endswith(".PMF"):
            movies.append(path)
        if path.endswith(".PNG"):
            counts["png"] += 1
            if pictures:
                picture(path.replace("/", "-"), disc.read(path))
    save("movies.json", movies)
    summary = dict(image=disc.path.name, script_rows=script_rows, japanese_rows=len(messages),
                   fullwidth_only=sum(bool(i.get("fullwidth_only")) for i in ui),
                   japanese_spans=sum(len(m["spans"]) for m in messages),
                   short_contexts=dict(Counter(hit["context"] for hit in short_hits)),
                   banks=dict(Counter(m["id"][:3] for m in messages)),
                   unparsed_runs=sum(s.get("unparsed", False) for m in messages for s in m["spans"]),
                   executable_candidates=len(ui), members=len(assets), movies=len(movies),
                   reference_hints=sum(bool(i["code_pairs"] or i["data_pointers"]) for i in ui), **counts)
    print(json.dumps(summary, indent=2))
    save("summary.json", summary)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("image", type=Path)
    cli.add_argument("--write", action="store_true")
    cli.add_argument("--pictures", action="store_true", help="Also export all FTX palettes and disc PNGs")
    args = cli.parse_args()
    if args.pictures and not args.write:
        cli.error("--pictures requires --write")
    scan(Disc(args.image), args.write, args.pictures)
