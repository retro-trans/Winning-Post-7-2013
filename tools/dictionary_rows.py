"""Rebuild dictionary rows from English articles with inline stock link IDs."""

import argparse
import json
from pathlib import Path
import re

from game_image import Disc, MESSAGE, ROOT, default_iso
from message_banks import DICTIONARY_BANK, LITERAL, TRAILER, WIDTH_SWITCHES, literal_spans, parse, rebuild


CATALOG = ROOT / "work/translation/en/dictionary-draft.en.json"
ARTICLE_MARKER = re.compile(r"(\{\{02[0-9A-F]{4}\}\}|\n)")


def source_sections(row):
    if not row.data.endswith(TRAILER):
        raise ValueError(f"{row.identifier} lacks the known dictionary trailer")
    finish = len(row.data) - len(TRAILER)
    spans = {start: end for start, end, _ in literal_spans(row.data)}
    markers = []
    sections = []
    literals = []
    cursor = 0
    begin = 0
    while cursor < finish:
        if cursor in spans:
            end = spans[cursor]
            literals.append((cursor, end))
            cursor = end
            continue
        control = row.data[cursor:cursor + 2]
        if control in (LITERAL, *WIDTH_SWITCHES):
            cursor += 2
            continue
        if row.data[cursor] == 0x0A:
            length = 1
            marker = "\n"
        elif row.data[cursor] == 0x02 and cursor + 3 <= finish:
            length = 3
            marker = "{{" + row.data[cursor:cursor + length].hex().upper() + "}}"
        else:
            raise ValueError(f"{row.identifier} has an unrecognized dictionary control at {cursor:#x}")
        sections.append((begin, cursor, literals))
        markers.append(marker)
        cursor += length
        begin = cursor
        literals = []
    sections.append((begin, finish, literals))
    return sections, markers


def rewrite_article(row, target):
    sections, stock_markers = source_sections(row)
    parts = ARTICLE_MARKER.split(target)
    if parts[1::2] != stock_markers:
        raise ValueError(f"{row.identifier} changes dictionary links or hard line breaks")
    output = bytearray()
    for (start, end, literals), text in zip(sections, parts[::2]):
        if text and (not text.isascii() or not text.isprintable() or "{{" in text or "}}" in text):
            raise ValueError(f"{row.identifier} contains an unsupported English article character")
        if literals and not text.strip():
            raise ValueError(f"{row.identifier} removes a section of source prose")
        cursor = start
        if text and not literals:
            output.extend(LITERAL + text.encode("ascii"))
        for index, (left, right) in enumerate(literals):
            output.extend(row.data[cursor:left])
            if index == 0:
                output.extend(text.encode("ascii"))
            cursor = right
        output.extend(row.data[cursor:end])
        if end < len(row.data) - len(TRAILER):
            length = 1 if row.data[end] == 0x0A else 3
            output.extend(row.data[end:end + length])
    output.extend(TRAILER)
    return bytes(output)


def compile_articles(source, articles):
    rows = {row.identifier: row for bank in parse(source) if bank.rows[0].bank == DICTIONARY_BANK for row in bank.rows}
    replacements = {}
    for identifier, article in articles.items():
        if identifier not in rows or not isinstance(article, str):
            raise ValueError(f"Invalid dictionary entry {identifier}")
        replacements[identifier] = rewrite_article(rows[identifier], article)
    return replacements


def pack_dictionary(source, articles):
    return rebuild(source, compile_articles(source, articles), relocate_banks=True, overflow_pages=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--iso", type=Path, default=default_iso())
    cli.add_argument("--catalog", type=Path, default=CATALOG)
    cli.add_argument("--output", type=Path, help="Write the rebuilt WP7MSG data for integration")
    args = cli.parse_args()
    source = Disc(args.iso).read(MESSAGE)
    catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
    patched = pack_dictionary(source, catalog)
    banks = parse(patched)
    pages = [bank for bank in banks if bank.rows[0].bank == DICTIONARY_BANK]
    sizes = ", ".join(str(page.end - page.offset) for page in pages)
    print(f"{len(catalog)} dictionary rows, page sizes {sizes} bytes.")
    if len(pages) > 1:
        print("The second page requires the matching executable built by tools/build_preview.py.")
    if args.output:
        with args.output.open("xb") as output:
            output.write(patched)
        print(args.output)


if __name__ == "__main__":
    main()
