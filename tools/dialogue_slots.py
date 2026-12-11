"""Respect the stock dialog renderer's 34 glyph slots per line."""

import struct

from vwf import i_type, pack, r_type


TEXT_START = 0xC0
WRAP_CALL = 0x2DDB8
STOCK_WRAP = 0x2A95C
SLOT_COUNT_OFFSET = 0x23C
GLYPH_SLOTS = 34
LINE_POSITION = 0x2E054


def align_baselines(elf):
    """Use a row step that snaps to 17 native pixels on all four lines."""
    original = pack([0x00063940, 0x00063080, 0x00E63023])
    origin = LINE_POSITION + 0x14
    if (elf[LINE_POSITION:LINE_POSITION + len(original)] != original
            or elf[origin:origin + 4] != pack([i_type(9, 6, 6, 44)])):
        raise ValueError("Unexpected dialogue baseline calculation")
    # y = 45 + 27 * row, in the stock 5/8-scaled coordinates. The
    # extra unit keeps rounding consistent while retaining the first row.
    elf[LINE_POSITION:LINE_POSITION + len(original)] = pack([
        i_type(9, 0, 7, 27),       # addiu a3, zero, 27
        r_type(6, 7, 0, 0x19),     # multu a2, a3
        r_type(0, 0, 6, 0x12),     # mflo a2
    ])
    elf[origin:origin + 4] = pack([i_type(9, 6, 6, 45)])


def install(elf, address):
    """Extend the normal pixel-width check to account for occupied slots."""
    hook = TEXT_START + WRAP_CALL
    original = 0x0C000000 | STOCK_WRAP >> 2
    if elf[hook:hook + 8] != struct.pack("<II", original, 0x02402825):
        raise ValueError("Unexpected stock dialog wrap call")
    if address % 4 or not 0 <= address < 0x10000000:
        raise ValueError("Dialog wrap hook is outside the MIPS jump range")

    # Keep the stock type-4 PSP relocation and delay slot on this JAL.
    struct.pack_into("<I", elf, hook, 0x0C000000 | address >> 2)
    zero, v0, t0, t1, s1, ra = 0, 2, 8, 9, 17, 31
    displacement = STOCK_WRAP - (WRAP_CALL + 8)
    return pack([
        i_type(0x23, s1, t0, SLOT_COUNT_OFFSET),      # lw t0, glyph_count(s1)
        i_type(0x0B, t0, t0, GLYPH_SLOTS),           # sltiu t0, t0, 34
        i_type(9, ra, t1, displacement),             # Stock check address.
        r_type(ra, t0, t1, 0x0A),                    # Full line returns directly.
        r_type(t1, zero, zero, 8),
        i_type(0x0D, zero, v0, 1),
    ])
