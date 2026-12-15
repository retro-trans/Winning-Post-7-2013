"""Match every historical horse to its article, independently of display order."""

import json
import struct

from archive import extract
from game_image import ROOT
from name_tables import encoded_names


GROUPS = ("AB", "CD", "EFG", "HIJ", "KL", "M", "N-R", "S", "T", "U-Z")
COUNT = 1474
RECORD = struct.Struct("<I6H4H")


def biographies(disc, index, elf):
    data = {r.index: payload for r, payload in extract(disc, [index[291], index[343]])}
    if len(data[343]) != RECORD.size * COUNT:
        raise ValueError("Unexpected PH_HD record count")
    words = [tuple(f["text"] for f in n["fields"]) for n in encoded_names(data[291])]
    overrides = {}
    for catalog in ("legends", "course-record-horses"):
        path = ROOT / f"work/translation/en/{catalog}.en.json"
        overrides.update({k.strip(): v for k, v in json.loads(path.read_text(encoding="utf-8")).items()})

    def spelling(ids):
        parts = [words[n] for n in ids if n != 0xffff]
        jp = "".join(part[0] for part in parts)
        latin = " ".join(" ".join(part[1] for part in parts).split())
        return jp, overrides.get(jp, latin)

    # 0x4E3D8 uses 100-row chunks with two additional article ranges.
    bases = struct.unpack_from("<15I", elf, 0x484AC4)
    if bases != (*range(46000, 59000, 1000), 7000, 30086):
        raise ValueError("Unexpected biography message directory")
    articles = []
    for i, record in enumerate(RECORD.iter_unpack(data[343])):
        link = (record[0] >> 18) & 0xfff
        if link >= COUNT:
            raise ValueError(f"Invalid biography link for entry {i}")
        bank, row = divmod(bases[link // 100] + link % 100, 1000)
        names = [spelling(record[n:n + 2]) for n in (1, 3, 5)]
        if not all(english.isascii() and english.isprintable() and english for _, english in names):
            raise ValueError(f"Missing Latin spelling for biography {i}")
        articles.append(dict(id=f"B{bank:02}.{row:03}", horse=i, jp=names[0][0],
                             name=names[0][1], sire=names[1][1], dam=names[2][1]))
    if len({a["id"] for a in articles}) != COUNT:
        raise ValueError("Duplicate biography article link")
    articles.sort(key=lambda row: (row["name"].casefold(), row["horse"]))
    for item in articles:
        initial = item["name"][0].upper()
        item["group"] = next(group for group in GROUPS if group[0] <= initial <= group[-1])
    return articles


def english_articles(stock):
    """Keep all article controls in order, including the five gelding glyph calls."""
    import re
    from console_font import ascii_advances
    from message_banks import literal_spans

    catalog = json.loads((ROOT / "work/translation/en/horse-bios.en.json").read_text(encoding="utf-8"))
    rows = {r.identifier: r for page in stock for r in page.rows
            if "B46.014" <= r.identifier <= "B58.099"}
    if len(rows) != 1286 or rows.keys() != catalog.keys():
        raise ValueError("Incomplete historical horse article catalog")
    advances = ascii_advances()
    edits = {}
    glyph = b'\x02\x37\xd0\x01"'
    paragraph = b'\n\x1bH\x01"'
    for key, row in rows.items():
        text = catalog[key]
        visible = text.replace("{G}", "gelding")
        if (not visible or len(visible) >= 2048 or not visible.isascii()
                or not visible.replace("\n", "").isprintable() or re.search(r"[{}%]", visible)):
            raise ValueError(f"Invalid article text in {key}")
        # Reproduce the seven-line page break in hd_bio_pages.
        lines = []
        for block in visible.split("\n"):
            line, width = "", 0
            for word in block.split():
                size = sum((advances[ord(c)] * 7 + 5) // 10 for c in word)
                if size > 238:
                    raise ValueError(f"Unbreakable word in {key}")
                gap = (advances[32] * 7 + 5) // 10
                if width + gap + size > 238 and line:
                    lines.append(line)
                    line, width = "", 0
                width += size + (gap if line else 0)
                line += (" " if line else "") + word
            lines.append(line)
        if len(lines) > 63 or any(len("\n".join(lines[i:i+7])) > 1000 for i in range(0, len(lines), 7)):
            raise ValueError(f"Article exceeds the panel buffers in {key}")

        groups = re.split(rb'(\x02\x37\xd0\x01"|\n\x1bH\x01")', row.data)
        sections = re.split(r"(\{G\}|\n)", text)
        if len(groups) != len(sections):
            raise ValueError(f"Missing article control in {key}")
        data = bytearray()
        for i in range(0, len(groups), 2):
            if i:
                expected = glyph if sections[i - 1] == "{G}" else paragraph
                if groups[i - 1] != expected:
                    raise ValueError(f"Unexpected article command in {key}")
                # Bracket the stock sex glyph for the English panel renderer.
                data.extend(b"{" + glyph + b"}" if expected == glyph else paragraph)
            chunk = groups[i]
            prefix = b'\x01"' if i else b""
            spans = list(literal_spans(prefix + chunk))
            total = sum(b - a for a, b, _ in spans)
            left = prev = used = 0
            part = sections[i].encode("ascii")
            for a, b, _ in spans:
                control = chunk[prev:a-len(prefix)]
                if control not in (b"", b'\x01"', b'\x1bH\x01"', b'\x1bK', b'\x1bH', b'\x01"\x1bK', b'\x1bH\x01"\x1bK'):
                    raise ValueError(f"Unknown article control in {key}")
                data.extend(control)
                used += b - a
                end = len(part) * used // total
                data.extend(part[left:end])
                left, prev = end, b - len(prefix)
            if left != len(part) or chunk[prev:] not in (b"", b"\x05\x05\x05"):
                raise ValueError(f"Unexpected article tail in {key}")
            data.extend(chunk[prev:])
        edits[key] = bytes(data)
    return edits


def biography_data(disc, index, elf):
    rows = biographies(disc, index, elf)
    order = [r["horse"] for r in rows]
    inverse = [0] * COUNT
    for ordinal, original in enumerate(order):
        inverse[original] = ordinal
    counts = [sum(r["group"] == group for r in rows) for group in GROUPS]
    if not all(counts) or sorted(order) != list(range(COUNT)):
        raise ValueError("Invalid alphabetical biography menu")
    asm = []
    for label, values in (("order", order), ("inverse", inverse), ("counts", counts)):
        asm.extend([".balign 4", f".globl hd_bio_{label}", f"hd_bio_{label}:"])
        for start in range(0, len(values), 48):
            asm.append(".short " + ", ".join(map(str, values[start:start + 48])))
    asm.extend([".balign 4", ".globl hd_bio_names", "hd_bio_names:"])
    names = {}
    for row in rows:
        for key in ("name", "sire", "dam"):
            number = names.setdefault(row[key], len(names))
            asm.append(f".word bio_name_{number}")
    for name, number in names.items():
        asm.extend([f"bio_name_{number}:", ".byte " + ", ".join(map(str, name.encode("ascii") + b"\0"))])
    return asm
