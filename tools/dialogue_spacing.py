"""Apply calibrated letter spacing in the four-line PSP dialogue renderer."""

from string import ascii_letters
import struct

from vwf import i_type, pack, r_type


CALL = 0x2E0E0
STOCK_WRAP_CHECK = 0x2AA74
OUTGOING_BIAS = 10
INCOMING_BIAS = 8


def metric_table():
    """Use the rasterized glyph bearings directly for Latin dialogue."""
    table = bytearray(ord("z") - ord("A") + 1)
    for char in ascii_letters:
        table[ord(char) - ord("A")] = OUTGOING_BIAS << 4 | INCOMING_BIAS
    return bytes(table)


def shift(source, destination, count, function=0):
    return r_type(0, source, destination, function) | (count << 6)


def install(elf, address):
    """Use the relocated stock wrap call and pass it the updated pen position."""
    hook = 0xC0 + CALL
    if (address % 4 or not 0 <= address < 0x10000000 - 256
            or elf[hook:hook + 8] != pack([0x0C000000 | (STOCK_WRAP_CHECK >> 2), 0x02803025])):
        raise ValueError("Unexpected dialogue spacing hook")
    zero, a0, a1, a2, t0, t1, t2, t3, s1, s3, ra = 0, 4, 5, 6, 8, 9, 10, 11, 17, 19, 31
    table = metric_table()
    prefix = table.ljust((len(table) + 3) & ~3, b"\0")
    struct.pack_into("<I", elf, hook, 0x0C000000 | ((address + len(prefix)) >> 2))
    delta = address - ord("A") - (CALL + 8)
    round_eighths = 4 - OUTGOING_BIAS - INCOMING_BIAS
    code = [
        i_type(13, a1, t0, 32), i_type(9, t0, t0, -97), i_type(11, t0, t0, 26),
        i_type(13, a2, t1, 32), i_type(9, t1, t1, -97), i_type(11, t1, t1, 26),
        r_type(t0, t1, t0, 0x24),                 # Both characters must be Roman letters.
        0,                                        # beqz t0, stock
        i_type(15, zero, t1, delta >> 16),
        i_type(13, t1, t1, delta),
        r_type(ra, t1, t1, 0x21),                 # Table base relative to the relocated caller.
        r_type(t1, a1, t0, 0x21), i_type(36, t0, t0, 0),
        r_type(t1, a2, t1, 0x21), i_type(36, t1, t1, 0),
        shift(t0, t0, 4, 2),  # srl t0,t0,4
        i_type(12, t1, t1, 15),
        r_type(t0, t1, t0, 0x21), i_type(9, t0, t0, round_eighths),
        shift(t0, t0, 3, 3),  # sra t0,t0,3 (round the combined correction)
        r_type(t0, s3, t0, 0x21),                 # Desired native-pixel advance.
        i_type(9, zero, t2, 5),
        shift(s3, t1, 3),      # sll t1,s3,3
        r_type(t1, t2, zero, 0x1B), r_type(0, 0, t1, 0x12),
        r_type(a0, t1, t1, 0x23),                 # Undo stock floor(width * 1.6).
        shift(t1, t3, 2),      # native = (5 * virtual + 4) >> 3
        r_type(t1, t3, t1, 0x21), i_type(9, t1, t1, 4),
        shift(t1, t1, 3, 2),
        r_type(t1, t0, t1, 0x21),
        shift(t1, t1, 3),      # virtual = (8 * native + 2) // 5
        i_type(9, t1, t1, 2), r_type(t1, t2, zero, 0x1B),
        r_type(0, 0, a0, 0x12), i_type(43, s1, a0, 0x244),
    ]
    # Preserve the original branch or wrap decision, including its delay slot.
    code[7] = i_type(4, t0, zero, len(code) - 8)
    code.extend([i_type(9, ra, t0, STOCK_WRAP_CHECK - (CALL + 8)), r_type(t0, 0, 0, 8), 0])
    return prefix + pack(code)
