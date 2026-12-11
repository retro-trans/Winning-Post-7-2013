"""Allegrex variable-width advance hook for the NPJH50747 v1.02 text engine."""

import struct

from console_font import ascii_advances

HOOK_OFFSET = 0x424538
HOOK_VADDR = HOOK_OFFSET - 0xC0
ORIGINAL_SIZE = 0x74
FIRST_ASCII = 0x20
ASCII_COUNT = 95
REFERENCE_ADVANCE = 10

# Advances at the game's 10-pixel half-width setting, including letter spacing.
ADVANCES = {
    5: " !',.:;Iijl|",
    6: '"()[]ft{}',
    7: "-/\\rs" + chr(96),
    8: "*+<=>^_cekoz~",
    9: "0123456789FLPTZabdghnpquvxy",
    11: "#%&@MWmw",
}


def advance_table():
    widths = dict.fromkeys(range(FIRST_ASCII, FIRST_ASCII + ASCII_COUNT), REFERENCE_ADVANCE)
    for advance, characters in ADVANCES.items():
        for char in characters:
            widths[ord(char)] = advance
    widths.update(ascii_advances())
    return bytes(widths.values())


def r_type(rs, rt, rd, function):
    return (rs << 21) | (rt << 16) | (rd << 11) | function


def i_type(operation, rs, rt, immediate):
    return (operation << 26) | (rs << 21) | (rt << 16) | (immediate & 0xFFFF)


def pack(instructions):
    return struct.pack(f"<{len(instructions)}I", *instructions)


def install(elf, pool_address):
    """Redirect the shared width routine using position-independent code."""
    zero, v0, a0, a2 = 0, 2, 4, 6
    t0, t1, t2, t3, ra = 8, 9, 10, 11, 31
    original = bytes(elf[HOOK_OFFSET:HOOK_OFFSET + ORIGINAL_SIZE])
    if original[:8] != bytes.fromhex("ffff8430c3830734"):
        raise ValueError("Unexpected glyph advance routine")
    # bgezal stores the address after its delay slot. The trampoline uses that
    # address as a base and restores the game's caller return address.
    delta = pool_address - (HOOK_VADDR + 12)
    trampoline = pack([
        r_type(ra, zero, t0, 0x21),           # addu t0, ra, zero
        i_type(1, zero, 17, 1),              # bgezal zero, instruction after delay slot
        i_type(0x0F, zero, t1, delta >> 16),  # lui t1, high(delta)
        i_type(0x0D, t1, t1, delta),          # ori t1, t1, low(delta)
        r_type(t1, ra, t1, 0x21),            # addu t1, t1, ra
        r_type(t1, zero, zero, 8),           # jr t1
        r_type(t0, zero, ra, 0x21),           # addu ra, t0, zero
    ])
    elf[HOOK_OFFSET:HOOK_OFFSET + len(trampoline)] = trampoline
    # t1 still holds the routine address. The original routine follows the
    # ASCII path and handles Japanese characters and control glyphs.
    table_offset = 13 * 4 + len(original)
    ascii_code = pack([
        i_type(0x0C, a0, a0, 0xFFFF),                # andi a0, a0, 0xffff
        i_type(9, a0, t2, -FIRST_ASCII),             # addiu t2, a0, -32
        i_type(0x0B, t2, t3, ASCII_COUNT),            # sltiu t3, t2, 95
        i_type(4, t3, zero, 9),                      # beqz t3, original width
        r_type(t2, t1, t2, 0x21),                    # addu t2, t2, t1
        i_type(0x24, t2, t2, table_offset),          # lbu t2, table(t2)
        r_type(t2, a2, zero, 0x19),                  # multu t2, a2
        r_type(zero, zero, v0, 0x12),                # mflo v0
        i_type(9, v0, v0, REFERENCE_ADVANCE // 2),    # addiu v0, v0, 5
        i_type(9, zero, t2, REFERENCE_ADVANCE),       # addiu t2, zero, 10
        r_type(v0, t2, zero, 0x1B),                  # divu v0, t2
        r_type(ra, zero, zero, 8),                    # jr ra
        r_type(zero, zero, v0, 0x12),                # mflo v0
    ])
    return ascii_code + original + advance_table()
