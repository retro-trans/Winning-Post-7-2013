"""Build the local NPJH50747 v1.02 English UI preview."""

import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import struct

from game_image import Disc, EBOOT, MESSAGE, ROOT, SECTOR, default_iso
from message_banks import EXPECTED_BANKS, JAPANESE, SCRIPT_DRAFTS, compile_catalog, parse, rebuild
import dialogue_reflow
import dialogue_spacing
import dialogue_slots
import guide_name
import message_pages
import vwf


VERSION = "0.4.13"
ORIGINAL_EBOOT = "724ac9a1315d7892a73a04ffc82a732c1bdf52628431471a53f28b8e57891426"
ORIGINAL_ELF = "8b44aba54073ef3988100725b9cf4f6c2b4f520a38613111302e1aa55ebbda03"
PROGRAM = struct.Struct("<8I")
SECTION = struct.Struct("<10I")
PSP_RELOCATIONS = 0x700000A0
BASE_ZERO_MIPS32 = 2
IMAGE_BASE = 0x08804000
TEXT_FILE_START = 0xC0
READ_ONLY = (0x459A00, 0x480840)
POINTERS = (0x480840, 0x4A720C)
# Address materializations with independent, verified HI16 and LO16 relocations.
CODE_POINTERS = {
    0x4629A8: ((0xA2710, 0xA2714),),
    0x4642D4: ((0xB42F4, 0xB42FC), (0xB43B0, 0xB43B8), (0xB446C, 0xB4474), (0xB44F8, 0xB4514)),
}
BANK_TABLE = 0x484398
PRINTF = re.compile(r"%(?:%|[-+# 0]*\d*(?:\.\d+)?[cdiouxXeEfFgGps])")
TRANSLATIONS = ROOT / "work/translation/en/ui.en.json"
SCRIPT_TRANSLATIONS = ROOT / "work/translation/en/message.en.json"
DICTIONARY_TRANSLATIONS = ROOT / "work/translation/en/dictionary.en.json"


def align(value, size):
    return (value + size - 1) & -size


def check_source(blob, expected, name):
    if sha256(blob).hexdigest() != expected:
        raise ValueError(f"{name} does not match the original NPJH50747 v1.02 source")


def string_references(elf):
    """Index genuine image-base-relative data words from the stock PSP relocations."""
    table, = struct.unpack_from("<I", elf, 32)
    size, count = struct.unpack_from("<HH", elf, 46)
    if size != SECTION.size:
        raise ValueError("Unexpected ELF section header size")
    sections = [SECTION.unpack_from(elf, table + index * size) for index in range(count)]
    references = defaultdict(list)
    for _, kind, _, _, offset, length, _, target, _, record_size in sections:
        if kind != PSP_RELOCATIONS:
            continue
        start = sections[target][4]
        end = start + sections[target][5]
        if (start, end) not in (READ_ONLY, POINTERS):
            continue
        if record_size != 8 or length % record_size:
            raise ValueError("Unexpected PSP relocation record size")
        for address, info in struct.iter_unpack("<2I", elf[offset:offset + length]):
            if info != BASE_ZERO_MIPS32:
                continue
            location = TEXT_FILE_START + address
            if not start <= location <= end - 4 or location % 4:
                raise ValueError("Data relocation is outside its section")
            destination, = struct.unpack_from("<I", elf, location)
            if READ_ONLY[0] <= destination + TEXT_FILE_START < READ_ONLY[1]:
                references[destination].append(location)
    return references


def redirect_code_pointer(elf, hi_offset, lo_offset, source, destination):
    hi, = struct.unpack_from("<I", elf, hi_offset)
    lo, = struct.unpack_from("<I", elf, lo_offset)
    signed_low, = struct.unpack_from("<h", elf, lo_offset)
    if hi >> 26 != 15 or lo >> 26 != 9 or ((hi >> 16) & 31) != ((lo >> 21) & 31):
        raise ValueError(f"Unexpected address instructions at {hi_offset:#x}")
    if ((hi & 0xFFFF) << 16) + signed_low != source:
        raise ValueError(f"Incorrect stock address at {hi_offset:#x}")
    struct.pack_into("<I", elf, hi_offset, (hi & 0xFFFF0000) | ((destination + 0x8000) >> 16))
    struct.pack_into("<I", elf, lo_offset, (lo & 0xFFFF0000) | (destination & 0xFFFF))


def patch_elf(original, translations, proportional=True, cache_pages=None, *, guard_dialogue=False):
    check_source(original, ORIGINAL_ELF, "Decrypted ELF")
    elf = bytearray(original)
    phoff, = struct.unpack_from("<I", elf, 28)
    phsize, phcount = struct.unpack_from("<HH", elf, 42)
    headers = [PROGRAM.unpack_from(elf, phoff + index * phsize) for index in range(phcount)]
    if phsize != PROGRAM.size or any(elf[phoff + phcount * phsize:TEXT_FILE_START]):
        raise ValueError("ELF has no unused program header slot")
    vaddr = align(max(header[2] + header[5] for header in headers if header[0] == 1), 16)
    pool = bytearray(vwf.install(elf, vaddr) if proportional else b"")
    pool.extend(bytes(align(len(pool), 4) - len(pool)))
    if cache_pages is not None:
        pool.extend(message_pages.install(elf, vaddr + len(pool), cache_pages))
    if guard_dialogue:
        pool.extend(dialogue_slots.install(elf, vaddr + len(pool)))
        dialogue_slots.align_baselines(elf)
    if proportional and guard_dialogue:
        pool.extend(dialogue_spacing.install(elf, vaddr + len(pool)))
        pool.extend(guide_name.install(elf, vaddr + len(pool)))
    references = string_references(original)
    destinations = {}
    plan = []
    # Index reusable whole strings and NUL-terminated suffixes in stock
    # read-only slots. The normal pass below validates and installs them.
    for key, target in translations.items():
        offset = int(key, 16)
        if isinstance(target, str) and READ_ONLY[0] <= offset < READ_ONLY[1]:
            end = original.index(0, offset)
            encoded = target.encode("ascii") + b"\0"
            if len(encoded) <= align(end + 1, 4) - offset:
                destinations.setdefault(encoded, offset - TEXT_FILE_START)
    # Place longer strings first so shorter strings can share their
    # NUL-terminated suffix without changing any visible text.
    ordered = sorted(translations.items(), key=lambda item: -len(item[1]) if isinstance(item[1], str) else 0)
    for key, target in ordered:
        offset = int(key, 16)
        if not READ_ONLY[0] <= offset < READ_ONLY[1] or offset % 4 or original[offset - 1]:
            raise ValueError(f"Invalid string start: {key}")
        end = original.index(0, offset)
        source = original[offset:end].decode("cp932")
        if not isinstance(target, str) or not JAPANESE.search(source) or JAPANESE.search(target):
            raise ValueError(f"Invalid translation: {key}")
        if PRINTF.findall(source) != PRINTF.findall(target):
            raise ValueError(f"Changed printf placeholders: {key}")
        encoded = target.encode("ascii") + b"\0"
        if any(char < 0x20 and char not in b"\n\r\t" for char in encoded[:-1]):
            raise ValueError(f"Unsupported control character: {key}")
        capacity = align(end + 1, 4) - offset
        if len(encoded) <= capacity:
            if any(original[end + 1:offset + capacity]):
                raise ValueError(f"String {key} is followed by nonzero data")
            elf[offset:offset + capacity] = encoded.ljust(capacity, b"\0")
            plan.append({"offset": key, "target": target, "storage": "in place"})
            continue
        address = offset - TEXT_FILE_START
        matches = references.get(address, ())
        code_matches = CODE_POINTERS.get(offset, ())
        if not matches and not code_matches:
            raise ValueError(f"String {key} has no verified reference")
        if encoded not in destinations:
            for value, suffix_base in destinations.items():
                if value.endswith(encoded):
                    destination = suffix_base + len(value) - len(encoded)
                    break
            else:
                destination = vaddr + len(pool)
                pool.extend(encoded)
            destinations[encoded] = destination
        destination = destinations[encoded]
        for pointer in matches:
            struct.pack_into("<I", elf, pointer, destination)
        for high, low in code_matches:
            redirect_code_pointer(elf, high, low, address, destination)
        item = {"offset": key, "target": target, "storage": "pool" if destination >= vaddr else "shared",
                "pointers": [f"{pointer:x}" for pointer in matches], "destination": f"{destination:x}"}
        if code_matches:
            item["code_pointers"] = [[f"{high:x}", f"{low:x}"] for high, low in code_matches]
        plan.append(item)
    if pool:
        file_offset = align(len(elf), 16)
        elf.extend(bytes(file_offset - len(elf)))
        elf.extend(pool)
        PROGRAM.pack_into(elf, phoff + phcount * phsize, 1, file_offset, vaddr, vaddr,
                          len(pool), len(pool), 5 if proportional or cache_pages is not None or guard_dialogue else 4, 16)
        struct.pack_into("<H", elf, 44, phcount + 1)
    return bytes(elf), plan


def patch_bank_table(elf, original_message, rebuilt_message):
    directory = struct.Struct(f"<{EXPECTED_BANKS}I")
    old_offsets = tuple(bank.offset for bank in parse(original_message))
    new_offsets = tuple(bank.offset for bank in parse(rebuilt_message)[:EXPECTED_BANKS])
    if directory.unpack_from(elf, BANK_TABLE) != old_offsets:
        raise ValueError("ELF bank directory does not match WP7MSG.DAT")
    if old_offsets[1] != new_offsets[1]:
        raise ValueError("The fixed bank-zero buffer boundary has changed")
    if old_offsets == new_offsets:
        return elf
    patched = bytearray(elf)
    directory.pack_into(patched, BANK_TABLE, *new_offsets)
    return bytes(patched)


def main():
    from console_font import build_patches as font_patches
    from dictionary_rows import compile_articles
    from race_commentary import TRANSLATIONS as COMMENTARY_TRANSLATIONS, build_patches as commentary_patches
    from race_names import TRANSLATIONS as RACE_TRANSLATIONS, build_patches as race_patches
    from race_tracks import TRANSLATIONS as TRACK_TRANSLATIONS, build_patches as track_patches
    from start_screen import build_patches as start_patches
    from texture_text import build_patches as texture_text_patches
    from title_menu import build_patches, default_font

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iso", type=Path, default=default_iso())
    parser.add_argument("--elf", type=Path, default=ROOT / "work/source/EBOOT.ELF")
    parser.add_argument("--output", type=Path, help="Write to this ISO path instead of the versioned output")
    parser.add_argument("--write", action="store_true", help="Write the preview ISO")
    parser.add_argument("--fixed-width", action="store_true", help="Leave the stock glyph advance routine")
    parser.add_argument("--draft", action="append", type=Path, default=[],
                        help="Add a dialogue draft before applying the curated catalog. May be repeated")
    parser.add_argument("--curated-only", action="store_true",
                        help="Build with the curated dialogue catalog only")
    parser.add_argument("--append-message", action="store_true",
                        help="Allow WP7MSG.DAT to use a new final ISO extent if it outgrows its allocation")
    parser.add_argument("--runtime-dialogue-wrap", action="store_true",
                        help="Preserve authored breaks and defer automatic wrapping to the HD runtime")
    parser.add_argument("--title-font", type=Path, default=default_font(), help="Font for the indexed title-menu labels")
    parser.add_argument("--install-cache-helper", type=Path,
                        help="Update the encrypted install archive with the compiled install_cache helper")
    parser.add_argument("--localized-previews", type=Path,
                        help="Include the PREVIEWS.PMF produced by tools/localize_previews.py")
    parser.add_argument("--localized-movie", action="append", default=[], metavar="NAME=PATH",
                        help="Include a localized PMF produced by tools/localize_previews.py. Repeatable")
    args = parser.parse_args()
    if args.curated_only and args.draft:
        parser.error("--curated-only cannot be combined with individual draft catalogs")
    if (args.curated_only or args.draft) and args.write and args.output is None:
        parser.error("Writing a custom dialogue selection requires an explicit --output path")
    output = args.output or ROOT / f"work/output/Winning Post 7 2013 English v{VERSION}.iso"
    full_archive = not args.curated_only and not args.draft
    drafts = [SCRIPT_TRANSLATIONS.with_name(f"{name}.en.json") for name in SCRIPT_DRAFTS] if full_archive else args.draft
    append_message = args.append_message or full_archive
    disc = Disc(args.iso)
    check_source(disc.read(EBOOT), ORIGINAL_EBOOT, "Original EBOOT")
    replacements = {}
    pages = None
    if SCRIPT_TRANSLATIONS.exists() or DICTIONARY_TRANSLATIONS.exists() or drafts:
        original_message = disc.read(MESSAGE)
        script = {}
        for catalog in drafts + ([SCRIPT_TRANSLATIONS] if SCRIPT_TRANSLATIONS.exists() else []):
            script.update(json.loads(catalog.read_text(encoding="utf-8")))
        rows = compile_catalog(original_message, script)
        print(f"{len(rows)} translated script rows.")
        if drafts and not args.fixed_width and not args.runtime_dialogue_wrap:
            changed, verified, deferred = dialogue_reflow.wrap_rows(rows)
            print(f"Dialogue reflow: {changed} adjusted, {verified} already fit, {deferred} require scene review.")
        if DICTIONARY_TRANSLATIONS.exists():
            articles = json.loads(DICTIONARY_TRANSLATIONS.read_text(encoding="utf-8"))
            dictionary = compile_articles(original_message, articles)
            if rows.keys() & dictionary.keys():
                raise ValueError("Dialogue and dictionary catalogs overlap")
            rows.update(dictionary)
            print(f"{len(dictionary)} translated dictionary rows.")
        replacements[MESSAGE] = rebuild(original_message, rows, relocate_banks=True, overflow_pages=True)
        banks = parse(replacements[MESSAGE])
        if len(banks) > EXPECTED_BANKS:
            pages = banks
            for index, page in enumerate(pages[EXPECTED_BANKS:], EXPECTED_BANKS):
                print(f"Cache page {index}: {page.rows[0].identifier} through {page.rows[-1].identifier} "
                      f"({page.end - page.offset} bytes).")
    result, plan = patch_elf(args.elf.read_bytes(), json.loads(TRANSLATIONS.read_text(encoding="utf-8")),
                             proportional=not args.fixed_width, cache_pages=pages, guard_dialogue=bool(drafts))
    if MESSAGE in replacements:
        result = patch_bank_table(result, original_message, replacements[MESSAGE])
    replacements[EBOOT] = result
    title_patches, _ = build_patches(disc, args.title_font)
    opening_patches, _ = start_patches(disc, args.title_font)
    archive_patches = title_patches + opening_patches + texture_text_patches(disc, args.title_font)
    archive_patches += font_patches(disc)
    archive_patches += race_patches(
        disc, json.loads(RACE_TRANSLATIONS.read_text(encoding="utf-8"))
    )
    archive_patches += track_patches(disc, json.loads(TRACK_TRANSLATIONS.read_text(encoding="utf-8")))
    if COMMENTARY_TRANSLATIONS.exists():
        archive_patches += commentary_patches(
            disc, json.loads(COMMENTARY_TRANSLATIONS.read_text(encoding="utf-8"))
        )
    if args.install_cache_helper:
        from install_cache import build_patches as cache_patches, patch_validation

        archive_patches += cache_patches(disc, archive_patches, args.install_cache_helper)
        result = patch_validation(result)
        replacements[EBOOT] = result
    if args.localized_previews or args.localized_movie:
        from localize_previews import STOCK_MOVIE_HASHES, check_movie, preview_path

        movies = {"PREVIEWS.PMF": args.localized_previews} if args.localized_previews else {}
        for option in args.localized_movie:
            name, _, path = option.partition("=")
            if name not in STOCK_MOVIE_HASHES or not path or name in movies:
                parser.error(f"Invalid or duplicate localized movie option: {option}")
            movies[name] = Path(path)
        for name, source in movies.items():
            member = preview_path(disc, name)
            translated = source.read_bytes()
            check_movie(disc.read(member), translated, STOCK_MOVIE_HASHES[name])
            archive_patches += ((member, 0, translated),)
    replacement_plan = disc.replacement_plan(replacements, append_message=append_message)
    for file, blob in replacement_plan:
        if file.lba != disc.files[file.path].lba:
            print(f"{file.path} moves to final extent at sector {file.lba} ({len(blob)} bytes).")
    relocated = sum(row["storage"] != "in place" for row in plan)
    print(f"{len(plan)} UI strings, including {relocated} relocated strings. EBOOT size: {len(result)} bytes.")
    print(json.dumps([row for row in plan if row["offset"] in ("45e4c8", "46112c", "4611c8")], indent=2))
    if args.write:
        output.parent.mkdir(parents=True, exist_ok=True)
        disc.build(output, replacements, archive_patches, append_message=append_message)
        built = Disc(output)
        if any(built.files[file.path].lba != file.lba or built.read(file.path) != data
               for file, data in replacement_plan) or any(
            built.files[name] != entry for name, entry in disc.files.items() if name not in replacements
        ) or any(
            built.read(name, offset, len(data)) != data for name, offset, data in archive_patches
        ) or built.volume_sectors != (built.size // SECTOR, built.size // SECTOR):
            raise RuntimeError("Preview ISO failed the extent or payload verification")
        print(output)


if __name__ == "__main__":
    main()
