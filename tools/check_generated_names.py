"""Verify the installed Latin name table, both scenarios and Auto's name parts."""

import argparse
from collections import Counter
import ctypes
import json
from pathlib import Path
import re
import struct
import subprocess
import tempfile

from archive import entries, extract
from build_preview import PROGRAM
from game_image import Disc, EBOOT, ROOT
from hd_ui import LOAD_BASE, person_records
from japanese_review import PEOPLE, roster_names
from name_tables import encoded_names


def installed_people(elf):
    # Find the table using the count and first key, then follow the actual
    # linked pointers. Validate ordering independently of dictionary order.
    records = person_records()
    count = int(records[3].split()[1])
    first = bytes(map(int, records[6].removeprefix(".byte ").split(",")))
    marker = struct.pack("<I", count) + first
    if elf.count(marker) != 1:
        raise ValueError("Missing or ambiguous person table")
    start = elf.index(marker) + 4
    phoff, = struct.unpack_from("<I", elf, 28)
    stride, total = struct.unpack_from("<HH", elf, 42)
    segments = [PROGRAM.unpack_from(elf, phoff + i * stride) for i in range(total)]
    keys = []
    strings = records.index("hd_name_0:")
    for i in range(count):
        family, given, address = struct.unpack_from("<8s8sI", elf, start + 20*i)
        key = (family.rstrip(b"\0"), given.rstrip(b"\0"))
        expected = bytes(map(int, records[6 + 2*i].removeprefix(".byte ").split(",")))
        if family + given != expected or (keys and key <= keys[-1]):
            raise ValueError(f"Incorrect search key {i}")
        keys.append(key)
        v = address - LOAD_BASE
        seg, = [s for s in segments if s[0] == 1 and s[2] <= v < s[2] + s[4]]
        offset = seg[1] + v - seg[2]
        target = bytes(map(int, records[strings + 2*i + 1].removeprefix(".byte ").split(",")))
        if (not elf.startswith(target, offset) or not re.fullmatch(rb"[ -~]{1,30}\0", target)
                or not target[:-1].strip()):
            raise ValueError(f"Invalid installed spelling {i}")
        yield key, target[:-1]


def check_name_display(dll):
    """Run the dialogue conversion and ordinary label decoder on keyboard bytes."""
    display = dll.display_cells
    display.argtypes = [ctypes.c_char_p]
    display.restype = None
    glyph = dll.hd_display_glyph
    glyph.argtypes = [ctypes.c_char_p]
    glyph.restype = ctypes.c_uint
    samples = [
        ("Ｈａｎａ Farm. Is that correct?", "Hana Farm. Is that correct?"),
        ("Ｈａｎａ Ranch", "Hana Ranch"), ("ＡＢＣＤＥＦ", "ABCDEF"),
        ("Ｊ．Ｏ’Ｎｅｉｌ", "J.O'Neil"), ("Ｗｉｌｌ　ＩＩ", "Will II"),
        ("ａＢ－１２３", "aB-123"), ("Ａ＆Ｂ", "A&B"), ("Hａｎa", "Hana"),
        ("Ｈａｎａ東京", "Hana東京"), ("　あ", "　あ"), ("　", "　"),
        ("\x1bC1Ｗｉｌｌ\x1bC0\nＡＢＣ", "\x1bC1Will\x1bC0\nABC"),
        ("Ｍｉｘ１２３４５６７８９０", "Mix1234567890"),
    ]
    for source, target in samples:
        raw = source.encode("cp932")
        buf = ctypes.create_string_buffer(raw + b"\0guard")
        display(buf)
        if buf.value != target.encode("cp932") or buf.raw[len(raw)+1:] != b"guard\0":
            raise ValueError(f"Incorrect rendered name {source!r}: {buf.value!r}")
    for code in b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789":
        wide = chr(code + 0xfee0).encode("cp932")
        if glyph(wide) != code or glyph(bytes([code])) != code:
            raise ValueError(f"Unexpected glyph for {chr(code)}")
    print(f"Checked {len(samples)} formatted names and mixed strings, plus 62 Latin letters and digits.")


def check_cells(words, cc, table):
    """Exercise the same cell conversion used in the editor on the host."""
    source = (ROOT / "tools/hd_ui_draw.c").read_text(encoding="utf8")
    def function(signature):
        start = source.index(signature)
        return source[start:source.index("\n}", start) + 2]

    from hd_dialogue import segoe_metrics
    advances, _ = segoe_metrics()
    code = ("typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;\n"
            "enum { OWNER_NAME_BYTES = 6 };\n" +
            function("static int record_part(") + "\n" +
            function("static int record_parts(").removeprefix("static ") + "\n" +
            function("static u8 owner_ascii(u8 first, u8 second) {") + "\n" +
            function("static u8 display_ascii(") + "\n" +
            function("unsigned hd_display_glyph(") + "\n" +
            function("static int jockey_cells(").removeprefix("static ") + "\n" +
            function("static int latin_cells(").removeprefix("static ") + "\n" +
            function("static const char *horse_cells(").removeprefix("static ") +
            "\nstatic const unsigned short hd_dialogue_advances[] = {" +
            ",".join(map(str, advances)) + "};\n" + function("static unsigned paper_unit(") +
            "\n" + function("void hd_format_payout(") +
            "\n" + source[source.index("static char *write_balance_digits("):
                          source.index("// The name editor always divides")] +
            "\n" + function("static void display_cells(").removeprefix("static ") +
            "\n" + source[source.index("struct PaperRow {"):source.index("static void *paper_label(")]
            .replace("static int paper_rows(", "int paper_rows("))
    with tempfile.TemporaryDirectory() as directory:
        src, lib = (Path(directory) / f"cells.{ext}" for ext in ("c", "dll"))
        src.write_text(code, encoding="utf8")
        subprocess.run([cc, "-O2", "-shared", "-fPIC", "-o", lib, src], check=True)
        dll = ctypes.CDLL(str(lib))
        try:
            check_name_display(dll)
            check_result_text(dll)
            check_record_names(dll, words, table)
            check_paper_names(dll, words)
            dll.jockey_cells.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
            dll.latin_cells.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint]
            for name in (b"Barker", b"Thomas", b"O'Neil", b"Jean-P", b"A B", b"Jr.123"):
                cells = ctypes.create_string_buffer(b"!" * 14, 14)
                saved = ctypes.create_string_buffer(b"!" * 8, 8)
                if (not dll.jockey_cells(name, cells) or cells[13] != b"!" or
                        not dll.latin_cells(cells, saved, 6) or saved[7] != b"!" or saved.value != name):
                    raise ValueError(f"Failed to reopen custom name {name!r}")
            print("Six custom jockey name round trips passed")
            draw = dll.horse_cells
            draw.argtypes = [ctypes.c_char_p]
            draw.restype = ctypes.c_char_p
            prefixes = {s[:i] for s, _ in words for i in range(1, len(s)+1)}
            for prefix in prefixes:
                text = draw(prefix.encode("cp932"))
                if not re.fullmatch(rb"[ -~]{1,37}", text):
                    raise ValueError(f"Unconverted name prefix {prefix!r}")
            for word, expected in (("ヴァル", b"Varu"), ("シャン", b"Shan"),
                                   ("Cousin  Beauty", b"Cousin Beauty"), ("Wicke ", b"Wicke"),
                                   (" of the Night", b"Of the Night"),
                                   ("カット", b"Katto"), ("Side Beauty", b"Side Beauty"),
                                   ("ＡＢＣ", b"ABC"), ("ｈＡｎａ", b"hAna"), ("第一", b"Daiichi")):
                if draw(word.encode("cp932")) != expected:
                    raise ValueError(f"Unexpected name preview for {word}")
            print(f"{len(prefixes)} distinct name prefixes passed host conversion")
        finally:
            if hasattr(ctypes, "windll"):
                import _ctypes
                _ctypes.FreeLibrary(dll._handle)


def check_record_names(dll, words, table):
    """Check the actual packed HR_HN data used to resolve new course records."""
    n = len(words)
    offsets = (ctypes.c_uint * (2 * n)).from_buffer_copy(table, 2)
    data = table[2 + 8 * n:]
    keys = [data[a:b] for a, b in zip(offsets[::2], offsets[1::2])]
    if keys != sorted(set(keys)) or max(map(len, keys)) > 14:
        raise ValueError("Course record lookup requires sorted, unique packed names")
    lookup = dll.record_parts
    lookup.argtypes = [ctypes.c_char_p, ctypes.POINTER(ctypes.c_uint), ctypes.c_char_p,
                       ctypes.c_uint, ctypes.POINTER(ctypes.c_ushort)]
    ids = (ctypes.c_ushort * 2)()

    def resolve(key):
        if lookup(key, offsets, data, n, ids):
            return tuple(ids)

    for i, key in enumerate(keys):
        if resolve(key) != (i, 65535):
            raise ValueError(f"Incorrect course record component {i}")
    by_name = {word: key for (word, _), key in zip(words, keys)}
    examples = (("ニホンピロ", "ウイナー", "Nihon Pillow Winner"),
                ("ダイワ", "クリスタル", "Daiwa Crystal"),
                ("ゴールド", "ウェイ", "Gold Way"),
                ("セッテ", "ジュノー", "Sette Juno"),
                ("メジロ", "スパーブ", "Mejiro Superb"),
                ("ハロー", "コレクター", "Hello Collector"),
                ("レイカ", "トラック", "Reika Track"),
                ("マイネル", "ブランド", "Meiner Brand"),
                ("フリート", "エスケープ", "Fleet Escape"))
    for first, last, expected in examples:
        pair = resolve(by_name[first] + by_name[last] + b"\0\x40")
        if not pair or " ".join(words[i][1] for i in pair) != expected:
            raise ValueError(f"Incorrect course record holder {expected}")
    if resolve(b"") or resolve(b"\xff" * 14) or resolve(by_name["ダイワ"] + b"\xff"):
        raise ValueError("Unrecognized course record should use the fallback")
    print(f"{n} course record components and all nine Chukyo holders passed")


def check_result_text(dll):
    out = ctypes.create_string_buffer(32)
    dll.hd_format_payout.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint]
    for tens in (0, 13, 23, 29, 41, 46, 95, 97, 106, 159, 252, 573, 1557, 999999, 0xffffffff):
        dll.hd_format_payout(out, None, tens)
        assert out.value == f"{tens*10:,} yen".encode(), out.value
    dll.hd_post_rider.restype = ctypes.c_void_p
    dll.hd_post_separator.argtypes = [ctypes.c_void_p]
    dll.hd_post_separator.restype = ctypes.c_void_p
    dll.hd_post_horse.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
    dll.hd_roster_finish.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_uint]
    for rank in range(1, 19):
        row = dll.hd_post_rider(None, b"Shinji Iwagami")
        dll.hd_post_horse(dll.hd_post_separator(row), b"Noooo")
        dll.hd_roster_finish(dll.hd_post_separator(row), None, rank)
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(rank, "th")
        assert ctypes.string_at(row) == f"Shinji Iwagami / Noooo / {rank}{suffix}".encode()
    print("Checked payout amounts and all 18 rider interview places.")


def check_paper_names(dll, words):
    """Exercise the PSP line planner for runner, pedigree and race labels."""
    folder = ROOT / "work/translation/en"
    def labels(filename):
        return json.loads((folder / filename).read_text(encoding="utf8")).values()

    names = set(labels("horse-names.en.json")) | {latin for _, latin in words}
    names.update(["Miss Homareshiro", "Marubutsu First", "Iron Kammuri", "Par ci Par la", "W" * 35])
    titles = set(labels("race-names.en.json")) | set(labels("results-races.en.json"))
    plan = dll.paper_rows
    plan.argtypes = [ctypes.c_char_p, ctypes.POINTER(ctypes.c_uint), ctypes.c_int,
                     ctypes.c_int, ctypes.c_int]
    rows = (ctypes.c_uint * 18)()
    for group, values, limit, width, size in (("horse", names, 5, 56, 14),
                                               ("parent", names, 3, 56, 11),
                                               ("pedigree fact", names | titles, 6, 56, 13),
                                               ("fact heading", {"Dam's Win", "Sire's Top Foal", "Sire's Win"}, 3, 56, 11),
                                               ("race", titles, 4, 64, 12)):
        checked = 0
        for name in values:
            if not name or not name.strip():
                continue
            encoded = name.encode("cp932")
            for fit in range(size, 4, -1):
                count = plan(encoded, rows, limit, width, fit)
                if count:
                    break
            if not count:
                count = plan(encoded, rows, 6, width, 5)
            parts = []
            for i in range(count):
                first, end, advance = rows[3*i:3*i+3]
                if not first < end <= len(encoded) or advance * fit > width * 1024:
                    raise ValueError(f"Overflow in Paper {group} {name!r}")
                parts.append(encoded[first:end])
            if group == "parent" and name == "Par ci Par la" and parts != [b"Par ci", b"Par la"]:
                raise ValueError(f"Unbalanced pedigree lines {parts}")
            if b"".join(parts).replace(b" ", b"") != encoded.replace(b" ", b""):
                raise ValueError(f"Lost letters in Paper {group} {name!r}")
            checked += 1
        print(f"{checked} Paper {group} labels fit their rows")


def check_jockey_editor(elf):
    """Check the installed menu order and the matching command destinations."""
    def word(at):
        return struct.unpack_from("<I", elf, at)[0]

    commands = ((112, 0x10CC00), (113, 0x10CB80), (101, 0x10CBA8),
                (109, 0x10CC10), (111, 0x10CC30), (114, 0x10CC50))
    for offset, count in ((0x10CB08, 5), (0x10CB24, 6)):
        if word(offset) != 0x34140000 + count:
            raise ValueError("Unexpected custom jockey menu length")
        for i, (caption, target) in enumerate(commands[:count]):
            if word(0x489B4C + 4*i) != caption or word(0x4679A0 + 4*i) + 0xC0 != target:
                raise ValueError(f"Wrong custom jockey command in slot {i}")
    if word(0x489B3C) != 102 or word(0x10CCDC) != 0x1480003D:
        raise ValueError("Stock reading editor or registration check changed")
    phoff = word(28)
    stride, count = struct.unpack_from("<HH", elf, 42)
    segment = PROGRAM.unpack_from(elf, phoff + (count-1)*stride)
    footer = segment[1] + word(0x48237C) - segment[2]
    if not elf.startswith(b"Select Trait\0", footer):
        raise ValueError("Missing trait command")
    for at in (0x10C2D4, 0x10C384, 0x10C2F4, 0x10C3A4, 0x1170EC, 0x118110):
        call = word(at)
        if call >> 26 != 3 or not segment[2] <= (call & 0x3ffffff)*4 < segment[2] + segment[4]:
            raise ValueError(f"Missing jockey name hook at {at:#x}")
    print("Both custom jockey menus, registration check, six name hooks and trait footer passed")


def check(disc, cc=None):
    elf = disc.read(EBOOT)
    check_jockey_editor(elf)
    people = dict(installed_people(elf))
    index = entries(disc)
    tables = {"HU_DOW": (371, 383, 2173), "HU_JT": (502, 556, 859),
              "HU_ROW": (398, 360, 48), "HU_SC": (506, 406, 5),
              "HU_PE": (613, 131, 25), "HU_DBR": (547, 264, 25),
              "HU_UBR": (390, 486, 19), "HU_RFM": (348, 13, 25), "HU_DFM": (322, 27, 224)}
    members = [291, 344, 520] + [i for a, b, _ in tables.values() for i in (a, b)]
    parts = {e.index: data for e, data in extract(disc, [index[i] for i in members])}
    folder = ROOT / "work/translation/en"
    farms = json.loads((folder / "stallion-names.en.json").read_text(encoding="utf8"))["farm_names"]
    sources = json.loads((ROOT / "work/glossary/stallion-display-source.json").read_text(encoding="utf8"))
    breeders = json.loads((folder / "breeders.en.json").read_text(encoding="utf8"))
    clubs = json.loads((folder / "owner-clubs.en.json").read_text(encoding="utf8"))
    total = 0
    for table, (a, b, expected) in tables.items():
        size, offset, _, _, _ = PEOPLE[table]
        for member in (a, b):
            names = list(roster_names(parts[member], table))
            if len(names) != expected:
                raise ValueError(f"Unexpected number of names in {member}: {len(names)}")
            total += len(names)
            for row in names:
                i, name = row["row"], row["jp"]
                if row["role"] == "Club":
                    target = clubs[name]
                elif table == "HU_RFM":
                    target = farms[i]
                    if sources["farm_names"][i] not in (name+"Farm", name+"Stud", name+"Stallion"):
                        raise ValueError(f"Unexpected farm at {member}/{i}")
                elif table == "HU_DFM":
                    target = breeders[str(i + 30)]
                else:
                    pos = i * size + offset
                    fields = tuple(s.split(b"\0")[0] for s in struct.unpack_from("<7s7s", parts[member], pos))
                    if fields not in people:
                        raise ValueError(f"Missing name in member {member} at {pos}")
                    continue
                if not target.strip() or target.encode("ascii") + b"\0" not in elf:
                    raise ValueError(f"Missing business name at {member}/{i}")
    print(f"{len(people)} installed name pairs, {total} roster fields across both scenarios")
    words = [tuple(f["text"] for f in r["fields"]) for r in encoded_names(parts[291])]
    if len(words) != 15846 or len(parts[520]) != 6*len(words):
        raise ValueError("Unexpected name or voice metadata count")
    # Stock assembly inserts a space only before an uppercase initial and
    # after a non-joining character. Group by the exact attributes used by
    # that rule, so the bound includes every ordered pair, even unused ones.
    classes = Counter()
    for jp, latin in words:
        if (not latin.isascii() or not latin.isprintable() or not re.search("[a-zA-Z]", latin)
                or len(latin) >= 20 or "  " in latin):
            raise ValueError(f"Invalid name component {latin!r}")
        classes[len(jp), len(latin), latin[0].isupper(), latin[-1] not in ".'-"] += 1
    longest = editor = pairs = 0
    for (n, size, _, join), left in classes.items():
        for (m, other, upper, _), right in classes.items():
            width = size + other + int(join and upper)
            longest = max(longest, width)
            pairs += left * right
            if n + m <= 9:
                editor = max(editor, width)
    if longest >= 38 or editor > 28 or pairs != len(words)**2:
        raise ValueError("A generated name exceeds the stock display buffers")
    presets = list(struct.iter_unpack("<HH", parts[344]))
    for a, b in presets:
        if a >= len(words) or (b != 65535 and b >= len(words)):
            raise ValueError("Invalid preset name ID")
    print(f"{len(words)} components, {len(presets)} presets, {pairs} ordered pair bounds. "
          f"Maximum {longest} bytes, {editor} within nine input cells.")
    if cc:
        check_cells(words, cc, parts[291])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("image", type=Path)
    cli.add_argument("--cc", help="Optional host C compiler for editor, course record and Paper checks")
    args = cli.parse_args()
    check(Disc(args.image), args.cc)
