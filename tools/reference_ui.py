"""Localize the dictionary index without changing its article and link IDs."""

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
    ):
        if elf[at:at + 4] != pack([0x0C000000 | stock >> 2]):
            raise ValueError(f"Unexpected dictionary call at {at:#x}")
        elf[at:at + 4] = pack([0x0C000000 | (symbols[symbol] - load_base) >> 2])
