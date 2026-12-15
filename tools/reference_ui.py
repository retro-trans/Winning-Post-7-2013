"""Localize reference menus while preserving the game's record IDs."""

import struct

from build_preview import PROGRAM, redirect_code_pointer
from game_image import EBOOT
from vwf import pack


DICTIONARY_GROUPS = ("AB", "CD", "EF", "GHI", "JKL", "MNO", "PQR", "S", "TU", "VWXYZ", "#")
DICTIONARY_WORDS = 0x48F46C
DICTIONARY_COUNT = 236


def dictionary_data(disc):
    elf = disc.read(EBOOT)
    header, = struct.unpack_from("<I", elf, 28)
    size, count = struct.unpack_from("<HH", elf, 42)
    segments = [PROGRAM.unpack_from(elf, header + number * size) for number in range(count)]
    names = []
    for address in struct.unpack_from(f"<{DICTIONARY_COUNT}I", elf, DICTIONARY_WORDS):
        segment = next(s for s in segments if s[0] == 1 and s[2] <= address < s[2] + s[4])
        offset = segment[1] + address - segment[2]
        names.append(elf[offset:elf.index(0, offset)].decode("cp932"))
    starts, lengths, entries = [], [], []
    for letters in DICTIONARY_GROUPS:
        starts.append(len(entries))
        members = [i for i, name in enumerate(names)
                   if (name[:1].upper().isascii() and name[:1].isalpha() and name[0].upper() in letters)
                   or (letters == "#" and not (name[:1].isascii() and name[:1].isalpha()))]
        entries.extend(sorted(members, key=lambda i: (names[i].casefold(), i)))
        lengths.append(len(members))
    if sorted(entries) != list(range(DICTIONARY_COUNT)) or not all(lengths):
        raise ValueError("Dictionary index does not cover every stock term exactly once")
    inverse = [0] * DICTIONARY_COUNT
    for group, (start, length) in enumerate(zip(starts, lengths, strict=True)):
        for ordinal in range(start, start + length):
            inverse[entries[ordinal]] = (group << 16) | ordinal
    output = [".balign 4"]
    for name, directive, values in (
        ("counts", "word", lengths), ("starts", "word", starts),
        ("order", "byte", entries), ("inverse", "word", inverse),
    ):
        output.extend([".balign 4", f".globl hd_dictionary_{name}", f"hd_dictionary_{name}:",
                       f".{directive} " + ", ".join(map(str, values))])
    return output


def patch_reference_ui(elf, symbols, load_base):
    patch_biographies(elf, symbols)
    for hi, lo, original, replacement in (
        (0x28685C, 0x286864, 0x48F354, "counts"),
        (0x286874, 0x286878, 0x48F380, "starts"),
        (0x286ABC, 0x286AC4, 0x48F354, "counts"),
        (0x287714, 0x287734, 0x48F380, "starts"),
    ):
        redirect_code_pointer(elf, hi, lo, original, symbols[f"hd_dictionary_{replacement}"] - load_base)
    for at, stock, symbol in (
        (0x286684, 0x2857A4, "hd_dictionary_list_start"),
        (0x286740, 0x28578C, "hd_dictionary_label"),
        (0x28675C, 0x1CF70, "hd_stallion_text"),
        (0x286854, 0x2857C0, "hd_dictionary_initial"),
        (0x2877D0, 0x2857A4, "hd_dictionary_selection"),
        (0x2877F0, 0x2857C0, "hd_dictionary_jump"),
        (0x287148, 0x28580C, "hd_dictionary_wrap_entry"),
        (0x28B778, 0x3F9830, "hd_format_stud_fee"),
        (0x28BC80, 0x3F9830, "hd_finance_axis"),
        (0x28BCCC, 0x3F9830, "hd_finance_axis"),
        (0x28C65C, 0x4E318, "hd_bio_article"),
        (0x28C66C, 0x3339C, "hd_bio_pages"),
        (0x28CA98, 0x4E1D8, "hd_bio_model"),
        (0x28CAF8, 0x4E104, "hd_bio_name"),
        (0x28CB54, 0x4E104, "hd_bio_name"),
        (0x28CB8C, 0x4E194, "hd_bio_sex"),
        (0x28CC00, 0x4E134, "hd_bio_sire"),
        (0x28CC28, 0x4E164, "hd_bio_dam"),
        (0x28CC60, 0x4E368, "hd_bio_race"),
        (0x28CCA4, 0x4E410, "hd_bio_win_entry"),
        *((at, 0x1CF70, "hd_stallion_text")
          for at in (0x28CB14, 0x28CB70, 0x28CC1C, 0x28CC44, 0x28CCC0)),
    ):
        if elf[at:at + 4] != pack([0x0C000000 | stock >> 2]):
            raise ValueError(f"Unexpected reference menu call at {at:#x}")
        elf[at:at + 4] = pack([0x0C000000 | (symbols[symbol] - load_base) >> 2])


def patch_biographies(elf, symbols):
    def replace(at, old, new):
        if elf[at:at + len(old)] != old or len(old) != len(new):
            raise ValueError(f"Unexpected reference menu data at {at:#x}")
        elf[at:at + len(old)] = new

    # New call has no PRX relocation. Skip the kana scan and preselect the
    # English ordinal when opening the menu from a specific horse.
    replace(0x28D15C, pack([0xAEDE25A8, 0x12600020, 0x34120000, 0x03C02025]),
            pack([0x0C000000 | (symbols["hd_bio_init"] & 0x0FFFFFFF) >> 2,
                  0x02002025, 0x10000029, 0x00408825]))
    # Pass the panel to the wrapper. Only run the stock loop for non-null text.
    for at, old, new in (
        (0x28C670, 0x34060005, 0x02603025),
        (0x28C678, 0x80440000, 0x10400081),
        (0x28C690, 0x0080B825, 0x80570000),
        (0x28C6A0, 0x308400FF, 0x32E400FF),
        (0x28CCB8, 0x34070038, 0x00603825),  # width from hd_bio_win_entry
    ):
        replace(at, pack([old]), pack([new]))
    for at, register, old, new in (
        (0x28B708, 6, 10, 8), (0x28BC44, 6, 10, 8),
        (0x28BC8C, 5, 39, 32), (0x28BCD8, 5, 39, 32),
        (0x28BC94, 7, 50, 61), (0x28BCE0, 7, 50, 61),
        (0x28C5A4, 6, 10, 8), (0x28C5C4, 5, 0x140, 0x14A),
        (0x28CAC0, 5, 10, 12), (0x28CAC4, 6, 7, 8),
        (0x28CB44, 6, 8, 10), (0x28CB80, 6, 6, 8),
        (0x28CBEC, 5, 7, 12), (0x28CBF0, 6, 6, 8),
        (0x28CC0C, 5, 0x1AE, 0x1B6), (0x28CC34, 5, 0x1AE, 0x1B6),
        (0x28CC14, 7, 105, 100), (0x28CC3C, 7, 105, 100),
    ):
        ori = 0x34000000 | register << 16
        replace(at, pack([ori | old]), pack([ori | new]))
    replace(0x46CF80, b"%w\x81^%w\0\0", b"%d/%d\0\0\0")
    replace(0x46CF88, b"%4d\x94N\x90\xb6\0", b"b. %4d\0\0")
