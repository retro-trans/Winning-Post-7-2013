"""Inventory machine-readable Japanese candidates and visual review sources."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re

from archive import entries, extract
from build_preview import ORIGINAL_ELF, READ_ONLY, check_source
from game_image import Disc, MESSAGE, ROOT, default_iso
from message_banks import DICTIONARY_BANK, JAPANESE, SCRIPT_DRAFTS, compile_catalog, parse, rows_for_export


CHAR = rb"(?:[\x20-\x7e\xa1-\xdf]|[\x81-\x9f\xe0-\xfc][\x40-\x7e\x80-\xfc])"
NULL_FIELDS = re.compile(rb"(?:^|(?<=[\x00\xff]))(" + CHAR + rb"{2,512})(?=[\x00\xff]|$)")
EB_FIELDS = re.compile(rb"[^\x00]+")
UTF16_FIELDS = re.compile(
    rb"(?:^|(?<=\x00\x00))((?:[\x20-\x7e]\x00|[\x41-\xff]\x30|[\x00-\xff][\x4e-\x9f]|[\x66-\x9f]\xff){3,256})\x00\x00"
)


def candidate(text, minimum):
    return len(JAPANESE.findall(text)) >= minimum and all(
        # Full-width space, registered mark and trademark in the game's CP932 font.
        char in "\n\r\t\x1b\u3000\ue04a\ue04b" or (char.isprintable() and not 0xE000 <= ord(char) <= 0xF8FF)
        for char in text
    )


def fields(payload, expression, minimum, *, encoding="cp932", group=0):
    for match in expression.finditer(payload):
        try:
            text = match[group].decode(encoding)
        except UnicodeDecodeError:
            continue
        if candidate(text, minimum):
            yield {"offset": match.start(group), "encoding": encoding, "jp": text}


def archive_fields(payload):
    yield from fields(payload, NULL_FIELDS, 3, group=1)
    yield from fields(payload, UTF16_FIELDS, 3, encoding="utf-16-le", group=1)


def script_coverage(messages, in_image=None):
    catalogs = ROOT / "work/translation/en"
    entries = {}
    for name in ("message", *SCRIPT_DRAFTS):
        path = catalogs / f"{name}.en.json"
        entries[name] = set(json.loads(path.read_text(encoding="utf-8"))) if path.exists() else set()
    curated = entries.pop("message")
    integrated = curated if in_image is None else in_image
    drafted = curated.union(*entries.values())
    rows = {row["id"]: row["literal_candidates"] for row in messages
            if not row["id"].startswith(f"B{DICTIONARY_BANK:02}.")}
    result = {}
    for scope, include in (("non_ascii_text", lambda text: not text.isascii()),
                           ("japanese_letters_or_ideographs", JAPANESE.search)):
        source = {identifier for identifier, spans in rows.items() if any(include(span["jp"]) for span in spans)}
        result[scope] = {
            "stock_rows": len(source),
            "in_curated_catalog": len(source & curated),
            "draft_awaiting_integration": len((source & drafted) - integrated),
            "awaiting_english_draft": len(source - integrated - drafted),
        }
        if in_image is not None:
            result[scope]["in_translated_iso"] = len(source & in_image)
    return result


def installed_rows(stock, translated):
    """Find rows whose payloads match an English catalog for the stock ISO."""
    root = ROOT / "work/translation/en"
    catalogs = [root / f"{name}.en.json" for name in (*SCRIPT_DRAFTS, "message")]
    actual = {row.identifier: row.data for bank in parse(translated) for row in bank.rows}
    selected = set()
    for path in catalogs:
        if path.exists():
            catalog = json.loads(path.read_text(encoding="utf-8"))
            selected.update(
                identifier for identifier, payload in compile_catalog(stock, catalog).items()
                if actual.get(identifier) == payload
            )
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iso", type=Path, default=default_iso())
    parser.add_argument("--elf", type=Path, default=ROOT / "work/source/EBOOT.ELF")
    parser.add_argument("--baseline", action="store_true", help="Require the original decrypted executable")
    parser.add_argument("--messages-only", action="store_true", help="Count stock script rows against the English catalogs")
    parser.add_argument("--translated-iso", type=Path,
                        help="With --messages-only, verify which English catalog rows are present in this build")
    parser.add_argument("--write", action="store_true", help="Write the local candidate index")
    args = parser.parse_args()
    if args.translated_iso and not args.messages_only:
        parser.error("--translated-iso requires --messages-only")
    disc = Disc(args.iso)
    if args.messages_only:
        stock = disc.read(MESSAGE)
        installed = installed_rows(stock, Disc(args.translated_iso).read(MESSAGE)) if args.translated_iso else None
        print(json.dumps(script_coverage(rows_for_export(parse(stock)), installed), indent=2))
        return
    elf = args.elf.read_bytes()
    if args.baseline:
        check_source(elf, ORIGINAL_ELF, "Baseline ELF")
    start, end = READ_ONLY
    executable = list(fields(elf[start:end], EB_FIELDS, 1))
    for item in executable:
        item["offset"] += start
    banks = parse(disc.read(MESSAGE))
    messages = list(rows_for_export(banks))
    containers = entries(disc)
    counts = Counter()
    assets = []
    path = ROOT / "work/source/coverage-candidates.jsonl"
    handle = path.open("w", encoding="utf-8") if args.write else None
    try:
        for entry, payload in extract(disc, containers):
            detected = Counter()
            for row in archive_fields(payload):
                detected[row["encoding"]] += 1
                if handle:
                    handle.write(json.dumps({"member": entry.filename, **row}, ensure_ascii=False) + "\n")
            counts.update(detected)
            assets.append({"member": entry.filename, "first_bytes": payload[:8].hex(),
                           "size": len(payload), "candidates": dict(detected)})
    finally:
        if handle:
            handle.close()
    result = {
        "iso_files": len(disc.files),
        "message_banks": len(banks),
        "message_rows": len(messages),
        "message_japanese_literal_candidates": sum(
            bool(JAPANESE.search(span["jp"]))
            for row in messages for span in row["literal_candidates"]
        ),
        "executable_japanese_candidates": len(executable),
        "archive_records": len(containers),
        "archive_members_scanned": len(assets),
        "archive_candidate_counts": dict(counts),
        "members_with_candidates": sum(bool(asset["candidates"]) for asset in assets),
        "video_review": [name for name in disc.files if name.endswith(".PMF")],
        "disc_graphics_review": [name for name in disc.files if name.endswith(".PNG")],
        "members_needing_format_specific_review": ["PSP_GAME/INSDIR/CACHE.DNS", "PSP_GAME/PARAM.SFO"],
    }
    print(json.dumps({**result, "video_review": len(result["video_review"]),
                      "disc_graphics_review": len(result["disc_graphics_review"])}, indent=2))
    if args.write:
        for filename, data in (
            ("coverage-summary.json", {**result, "archive": assets}),
            ("executable-candidates.json", executable),
        ):
            (path.parent / filename).write_text(
                json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )


if __name__ == "__main__":
    main()
