"""Translate the racing news and Versus screens, preserving password alphabets."""

import json
import re
import struct

from build_preview import TEXT_FILE_START, redirect_code_pointer, string_references
from game_image import ROOT
from japanese_review import PSP_RELOCATIONS, SECTION, code_references


FORMATS = re.compile(rb"%[0-9]*[a-zA-Z]")


def versus_keys():
    """Map the original two-byte keys only when painting Versus screens."""
    rows = json.loads((ROOT / "work/translation/en/versus-keys.en.json").read_text(encoding="utf8"))
    pairs = [(a, b) for source, latin in rows.items() for a, b in zip(source, latin, strict=True)]
    if (len(pairs) != 81 or len(dict(pairs)) != 81 or len({b for a, b in pairs}) != 81
            or any(not "!" <= b <= "~" or b == "%" for a, b in pairs)
            or any(dict(pairs).get(chr(0xff10 + d)) != str(d) for d in range(10))):
        raise ValueError("Versus keys need 81 distinct printable characters and unchanged digits")
    return dict(pairs)


def versus_header():
    table = bytearray(0x97 - 0x40)
    for source, latin in versus_keys().items():
        lead, trail = source.encode("cp932")
        if lead == 0x83 and 0x40 <= trail < 0x97:
            table[trail - 0x40] = ord(latin)
        elif lead != 0x82 or not 0x4f <= trail <= 0x58:
            raise ValueError(f"Unsupported Versus key {source}")
    return ", ".join(map(str, table))


def branch_loads(elf):
    """Alternate MIPS HI16 relocations sharing one LO16 after a branch."""
    table, = struct.unpack_from("<I", elf, 32)
    count, = struct.unpack_from("<H", elf, 48)
    for i in range(count):
        _, kind, _, _, start, size, _, target, _, stride = SECTION.unpack_from(elf, table + i * SECTION.size)
        if kind != PSP_RELOCATIONS or target != 1:
            continue
        if stride != 8 or size % stride:
            raise ValueError("Unexpected PRX relocation format")
        upper = []
        for address, info in struct.iter_unpack("<II", elf[start:start + size]):
            at = address + TEXT_FILE_START
            if info == 5:
                upper.append(at)
            elif info == 6:
                if len(upper) > 1:
                    yield at, upper
                upper = []


def patch_labels(elf, segment):
    folder = ROOT / "work/translation/en"
    catalog = {}
    for file, ranges in (
        ("weekly", ((0x472D64, 0x472D78), (0x472ED4, 0x472FB0), (0x473274, 0x4733E0))),
        ("press", ((0x45EE40, 0x45EEA4), (0x465B2C, 0x465DF0), (0x4684E8, 0x4688B8),
                   (0x4736C0, 0x473BC8), (0x473E30, 0x473F60), (0x473F7C, 0x4745D0))),
        ("extended-ui", ((0x45E5F4, 0x45E5F8), (0x461088, 0x4614A4), (0x462210, 0x462BCC),
                         (0x463FFC, 0x4642C0), (0x465AD8, 0x465B08), (0x465DF4, 0x46631C),
                         (0x4688C4, 0x46894C), (0x46C320, 0x46C334), (0x46D558, 0x46D7C4),
                         (0x4708EC, 0x4708F0), (0x472218, 0x47221C), (0x472D54, 0x472D58),
                         (0x47386C, 0x47396C), (0x473F8C, 0x474104), (0x4745DC, 0x474658),
                         (0x479524, 0x479528), (0x479C60, 0x479CA4), (0x47B3A0, 0x47B774))),
        ("racing-news", ((0x474688, 0x474910), (0x4749E0, 0x474F54))),
        ("season", ((0x46C310, 0x46C3D0), (0x46D2C0, 0x46D320), (0x46D418, 0x46D4E8),
                    (0x46D800, 0x46D9A8), (0x46DDFC, 0x46DE28), (0x46DF14, 0x46DF3C),
                    (0x46E018, 0x46E038))),
        ("race-day", ((0x46D04C, 0x46D1B0), (0x46D1E8, 0x46D294), (0x4787CC, 0x4789CC),
                      (0x478B44, 0x478B58), (0x478FE8, 0x479324), (0x479510, 0x479520),
                      (0x4795B8, 0x479624), (0x479650, 0x479720), (0x479CBC, 0x479D28),
                      (0x479D60, 0x479E20), (0x47AF98, 0x47B164), (0x47B1B8, 0x47B39C))),
        ("versus", ((0x474F54, 0x4752D8), (0x475440, 0x475FA4))),
    ):
        for key, value in json.loads((folder / f"{file}.en.json").read_text(encoding="utf-8")).items():
            if not any(lo <= int(key, 16) < hi for lo, hi in ranges):
                raise ValueError(f"Unexpected {file} string at {key}")
            if key in catalog:
                raise ValueError(f"Duplicate race UI offset {key}")
            catalog[key] = value
    data = string_references(elf)
    code = code_references(elf)
    alternatives = {lo: highs for lo, highs in branch_loads(elf)}
    starts = set(code) | {value + TEXT_FILE_START for value in data}
    for key, label in catalog.items():
        offset = int(key, 16)
        if offset not in starts:
            raise ValueError(f"Unreferenced string at {key}")
        previous = elf[offset:elf.index(0, offset)]
        encoded = label.encode("ascii")
        formats = FORMATS.findall(previous)
        if offset == 0x475F8C and formats == [b"%2d"]:
            formats = [b"%d"]  # Race numbers no longer need leading spaces.
        if offset in (0x465B48, 0x46C3C4, 0x46D660, 0x472F38, 0x478B44) or 0x46D220 <= offset <= 0x46D288:
            # Same integer argument, Latin digits in Overseas Cards and Rotation.
            formats = [b"%d" if token == b"%y" else token for token in formats]
        if not encoded or b"\0" in encoded or formats != FORMATS.findall(encoded):
            raise ValueError(f"Invalid race UI format at {key}")
        if len(encoded) <= len(previous) and not any(pos in starts for pos in range(offset + 1, offset + len(previous))):
            elf[offset:offset + len(previous)] = encoded.ljust(len(previous), b"\0")
            continue
        # Longer names are appended to the existing English load segment.
        # Only use the game's existing PRX relocations for string pointers.
        elf.extend(bytes(-len(elf) % 4))
        address = segment[2] + len(elf) - segment[1]
        elf.extend(encoded + b"\0")
        source = offset - TEXT_FILE_START
        for at in data.get(source, []):
            if struct.unpack_from("<I", elf, at)[0] != source:
                raise ValueError(f"Unexpected race UI data pointer at {at:#x}")
            struct.pack_into("<I", elf, at, address)
        for hi, lo in code.get(offset, []):
            # All paths must construct the relocated address, including
            # the empty-record path where a different LUI is executed.
            highs = alternatives.get(lo, [hi])
            if highs[-1] != hi or any(elf[h:h+4] != elf[hi:hi+4] for h in highs):
                raise ValueError(f"Mixed address loads at {lo:#x}")
            redirect_code_pointer(elf, hi, lo, source, address)
            for other in highs[:-1]:
                elf[other:other+2] = elf[hi:hi+2]


def patch_versus(elf, segment, symbols, load_base):
    patch_labels(elf, segment)

    def word(at, stock, updated):
        if struct.unpack_from("<I", elf, at)[0] != stock:
            raise ValueError(f"Unexpected Versus instruction at {at:#x}")
        struct.pack_into("<I", elf, at, updated)

    for at, original, name in (
        (0x17EA4, 0x1CF5C, "hd_versus_preview"),
        (0x3B4B7C, 0x425624, "hd_versus_cell"),
        (0x425370, 0x424930, "hd_versus_symbol_slot"),
        (0x3ADAB8, 0x35A72C, "hd_versus_horse"),
        *((site, 0x3FA2B0, "hd_paired_name_length") for site in (0x176FC, 0x188A0, 0x18934, 0x19448)),
        # This call follows the complete copy at 0x189F4. The other callers
        # are used during editing, before that buffer is ready.
        (0x18A10, 0x1968C, "hd_confirm_stock_name"),
        (0x375290, 0x3F98F0, "hd_schedule_entry"),
        (0x377628, 0x3F98F0, "hd_debut_race"),
        (0x376890, 0x1CF5C, "hd_weekly_person"),
        (0x376E68, 0x1CF5C, "hd_weekly_person"),
        (0x31CD4, 0x9C65C, "hd_secretary_first"),
        (0x326A8, 0x6E514, "hd_staff_family"),
        (0x326CC, 0x6E540, "hd_staff_first"),
        (0x35E44, 0x5CFE8, "hd_jockey_first"),
        (0x36CB0, 0x6955C, "hd_owner_family"),
        (0x36CF0, 0x6962C, "hd_owner_first"),
        (0x35DE0, 0x5CD60, "hd_weekly_jockey"),
        *((site, 0x5CEB4, "hd_weekly_jockey") for site in (0x35E20, 0x38C9BC, 0x38ED4C, 0x38FCA0)),
        # Keep race comparison and search keys in their stock encoding.
        *((site, 0x56180, "hd_farm_runner") for site in (
            0x3449C, 0x374954, 0x378A74, 0x378AA8, 0x378B78, 0x378BBC, 0x37EA94, 0x37ED5C)),
        (0x375BBC, 0x1D030, "hd_stallion_text"),
        *((site, 0x1D030, "hd_weekly_heading") for site in (
            0x36E358, 0x36F080, 0x373844, 0x374248, 0x37427C, 0x3745B0, 0x374A0C,
            0x374A7C, 0x374CE4, 0x374D70, 0x375124, 0x375174, 0x375FA0, 0x37608C,
            0x3763B8, 0x3763E4, 0x377C64, 0x377D40, 0x3787FC, 0x378A90, 0x378AC4,
            0x378B94, 0x378BD8, 0x37D698, 0x37D700, 0x37D888, 0x37D98C,
            0x37DCB8, 0x38B514, 0x38C9D8, 0x38CA10, 0x38ED68,
            0x38EDA4, 0x38FCC4, 0x391D80, 0x391EB4, 0x392018, 0x3920A8, 0x392560,
            0x392598, 0x3926AC, 0x3926FC, 0x39273C, 0x392858, 0x3928A8, 0x3928E8, 0x392928,
            0x39FC70, 0x39FFE8, 0x3A012C)),
        (0x39FD84, 0x1D7E0, "hd_panel_money"),
        (0x3A00A8, 0x1D7E0, "hd_panel_money"),
        (0x3A0110, 0x75914, "hd_results_race"),
        *((site, 0x75914, "hd_results_race") for site in (
            0x374A60, 0x375108, 0x375158, 0x377C48, 0x377D24, 0x392544, 0x392690, 0x39283C)),
        *((site, 0x76BAC, "hd_news_grade") for site in (0x373E5C, 0x375130, 0x375180)),
        (0x37C78C, 0x4245AC, "hd_news_path"),
        (0x391D9C, 0x1CF5C, "hd_record_value"),
        (0x298B78, 0x56308, "hd_farm_runner"),
        (0x298BC8, 0x75914, "hd_results_race"),
        *((site, 0x1E230, "hd_stallion_text") for site in (0x298A94, 0x298B94, 0x298BF4)),
        *((site, 0x42E80, "hd_stallion_line") for site in (0x374260, 0x374CC8, 0x376070)),
        (0x374594, 0x4C210, "hd_stallion_farm"),
        (0x3749EC, 0x6955C, "hd_owner_family"),
        *((site, 0xA4008, "hd_news_trainer") for site in (0x38C9F4, 0x38ED88)),
        *((site, 0xA2F5C, "hd_news_style") for site in (0x38CA34, 0x38EDC8)),
        (0x1D85C, 0x1CF5C, "hd_weekly_formatted"),
        (0x36EE18, 0x379094, "hd_article_lines"),
        (0x36EE40, 0x1CF5C, "hd_article_draw"),
        (0x375BA0, 0x75914, "hd_results_race"),
        (0x375BC4, 0x76BAC, "hd_news_grade"),
        (0x38B4A0, 0x76BAC, "hd_news_grade"),
        (0x37DC74, 0x3FA2B0, "hd_news_width"),
        (0x3A7740, 0x1D7E0, "hd_region_entry"),
        (0x3B7484, 0x75914, "hd_results_race"),
        *((site, 0x1D030, "hd_stallion_text") for site in (
            0x3A71D0, 0x3B74A0, 0x3B74E4, 0x3B751C, 0x3B757C, 0x3B7684, 0x3B7FC4)),
    ):
        word(at, 0x0C000000 | (original - TEXT_FILE_START) >> 2,
             0x0C000000 | (symbols[name] - load_base) >> 2)

    # Imported horses have a name in the record itself, without name IDs.
    word(0x3ADA88, 0x3406000A, 0x34060007)
    word(0x3ADADC, 0x3406000A, 0x34060007)
    word(0x475070, 0x77257325, 0x64257325)  # %s%w -> %s%d

    # The three autumn labels use a fixed displacement from their spring
    # counterparts. Keep both halves of each pair at their stock addresses.
    for location, size, label in ((0x4732DC, 24, b"Autumn Distance"),
                                  (0x473308, 20, b"Autumn Sprints"),
                                  (0x47332C, 16, b"Autumn Dirt")):
        if elf[location:location + 2] != bytes.fromhex("8f48") or elf[location + size - 1]:
            raise ValueError(f"Unexpected autumn heading at {location:#x}")
        elf[location:location + size] = label.ljust(size, b"\0")

    # Select the stock Latin name in sires, damsires and top sires.
    for at in (0x374230, 0x374D58, 0x375F88, 0x39FC48, 0x39FFC0):
        word(at, 0x00002825, 0x34050001)
    # Koei Sports submenus. These widths drive the highlight, text and
    # arrow positions together. Keep the eight Leading tabs on one line.
    for at, old, new in (
        (0x49B068, 112, 72), (0x49B07C, 48, 80), (0x49B090, 32, 56),
        (0x49B098, 64, 40), (0x49B09C, 96, 68), (0x49B0A0, 80, 72),
        (0x49B0B4, 32, 54), (0x49B0B8, 32, 54), (0x49B0BC, 48, 54),
        (0x49B0C0, 48, 60), (0x49B0D4, 32, 54), (0x49B0D8, 48, 60),
        (0x49B0DC, 32, 56),
    ):
        word(at, old, new)

    # New Sires to Watch. Give major wins and stud fees room within the
    # same 558-unit grid used by the heading and the ten body rows.
    for at, reg, old, new in (
        (0x39FE3C, 4, 54, 42), (0x39FE40, 5, 238, 174), (0x39FE48, 4, 34, 42),
        (0x39FE50, 5, 46, 66), (0x39FE58, 4, 72, 84), (0x39FE60, 5, 114, 150),
    ):
        register = 0x34000000 | reg << 16
        word(at, register | old, register | new)
    # Reuse right padding when measuring headings. The text fitter reserves
    # three pixels, including the remainder of the left inset.
    word(0x36E330, 0x2484FFF0, 0x2484FFFC)
    # Keep the trainer card's values inside the 328-unit panel and clear
    # of its two caption sprites. Fitted calls take native pixel widths.
    # Keep 12/7/12 like the farm introduction. Reserve room for Female.
    word(0x298AD0, 0x340500A2, 0x3405009E)
    word(0x298AFC, 0x340500EA, 0x340500DD)
    word(0x298B24, 0x34050112, 0x34050117)
    word(0x298A8C, 0x34070078, 0x34070055)
    word(0x298B4C, 0x34050062, 0x3405006C)
    word(0x298B84, 0x34050062, 0x3405006C)
    word(0x298B8C, 0x340700C8, 0x34070082)
    word(0x298BEC, 0x340700C8, 0x34070082)
    # The 32-byte course scratch field formerly held six bytes. Pass full
    # metres to the card formatter instead of discarding the last two digits.
    word(0x3751C4, 0x34060006, 0x34060018)
    word(0x37526C, 0x34040064, 0x34040001)
    # Match the twelve-unit title inset for both centred and paired cards.
    word(0x3752C0, 0x24A50007, 0x24A5000C)
    word(0x3752DC, 0x26450007, 0x2645000C)
    # Graded race list. Keep the surface and distance in the same eight bytes.
    word(0x473764, 0x34257325, 0x25207325)
    word(0x473768, 0x00000064, 0x006D6434)
    # The path helper measures the rendered face. Allow the full span between
    # the frame ends before resorting to the stock long-label fallback.
    word(0x37C774, 0x34060008, 0x34060006)
    word(0x37C798, 0x2A24016B, 0x2A240200)
    # Shared 12/6/12 grid. Keep owner names at the body size by giving them
    # ten units of the purse column. The grid and the row use the same widths.
    word(0x3747C0, 0x34040044, 0x3404004E)
    word(0x3747C8, 0x34050076, 0x3405006C)
    word(0x374A04, 0x34070025, 0x3407002B)
    word(0x374940, 0x3405000A, 0x3405000C)
    word(0x38B9BC, 0x3405000B, 0x3405000C)
    word(0x3921E4, 0x26050004, 0x26050008)
    for at in (0x374944, 0x375B3C, 0x375FBC, 0x3768AC, 0x376E84):
        word(at, 0x34060007, 0x34060006)
    for at in (0x391D5C, 0x391FF8, 0x392088, 0x392178):
        word(at, 0x3406000A, 0x34060006)
    word(0x377634, 0x3405000B, 0x3405000C)
    word(0x377638, 0x34060005, 0x34060006)
    for at in (0x38C9D0, 0x38CA08, 0x38ED60, 0x38ED9C):
        word(at, 0x34070025, 0x3407002B)
    word(0x38ECAC, 0x3405000A, 0x3405000C)

    # Keep the four types of data and the top row on the same 12/6/12 face.
    # Both layouts share widths with the table grid and the highlight.
    word(0x38F810, 0x34040024, 0x34040030)
    word(0x38F814, 0x340500D6, 0x340500B8)
    word(0x38F81C, 0x34040036, 0x34040030)
    word(0x38F82C, 0x3407004A, 0x34070062)
    word(0x38FCBC, 0x34070025, 0x34070033)
    word(0x38FBE0, 0x340900C8, 0x340900AA)
    # The news tables share this sex and age format. Use regular digits.
    word(0x4740B0, 0x79257325, 0x64257325)
    word(0x36ED94, 0x34060007, 0x34060006)
    word(0x36EE10, 0x34070007, 0x34070006)

    # Replace the float multiply/truncate with an exact pixel step. No PRX
    # relocation exists at this site, so the new JAL takes a loaded address.
    start = 0x4269FC
    before = bytes.fromhex("240004862063804600688444606b80461c0004860263164600630d460d63004600600544212085001c0004a6")
    if elf[start:start + len(before)] != before:
        raise ValueError("Unexpected text pen advance")
    struct.pack_into("<5I", elf, start, 0x02002025,
                     0x0C000000 | (symbols["hd_step_pen"] & 0x0FFFFFFF) >> 2,
                     0x02602825, 0x10000007, 0)

    # Leave a gutter after Nakayama and use the whole remaining race column.
    word(0x375A98, 0x266400AA, 0x266400CC)
    word(0x375BB4, 0x34070057, 0x3407004C)
    word(0x375C6C, 0x24910042, 0x2491003C)
    word(0x37DC54, 0x3405000A, 0x3405000C)
    word(0x37DC58, 0x34060005, 0x34060006)
    word(0x37DC64, 0x3407000A, 0x3407000C)
    word(0x37DC7C, 0x000220C0, 0x00402025)

    # Track names, region header, course distances, and both Series tables.
    for at, reg, old, new in (
        (0x3A719C, 5, 16, 14), (0x3A71A0, 6, 10, 8), (0x3A71A8, 7, 16, 14),
        (0x3A71C8, 7, 71, 79), (0x3A770C, 6, 8, 10),
        (0x3AC320, 5, 12, 14), (0x3AC324, 6, 7, 9), (0x3AC32C, 7, 16, 14),
        *((site, 6, 10, 8) for site in (0x3A8A7C, 0x3A8ABC, 0x3A8AFC, 0x3A8B3C, 0x3A8C3C, 0x3A8D74)),
        (0x3B7498, 7, 104, 112), (0x3B74D4, 5, 430, 438), (0x3B750C, 5, 527, 539),
        (0x3B7470, 5, 16, 14), (0x3B7474, 6, 10, 8), (0x3B747C, 7, 16, 14),
        (0x3B7634, 5, 16, 14), (0x3B7638, 6, 10, 8), (0x3B7640, 7, 16, 14),
        (0x3B7538, 5, 16, 14), (0x3B753C, 6, 10, 8), (0x3B7544, 7, 16, 14),
        (0x3B7F94, 6, 10, 8),
    ):
        ori = 0x34000000 | reg << 16
        word(at, ori | old, ori | new)
    # Centre the smaller face in the original row. Keep signed offsets when
    # a translated going label is wider than the original two characters.
    word(0x3A71C0, 0x26460002, 0x26460003)
    word(0x3AC36C, 0x27C60002, 0x27C60003)
    word(0x3A8D88, 0x00042842, 0x00042843)
