"""Redirect logical row IDs to additional stock-sized message-cache pages."""

import struct

from message_banks import BANK_BUFFER, EXPECTED_BANKS
from vwf import i_type, pack, r_type


TEXT_START = 0xC0
LOOKUP = 0x2F994
DIRECTORY_HI = TEXT_START + 0x2EF78
DIRECTORY_LO = TEXT_START + 0x2EF80


def install(elf, address, pages):
    """Install the row-ID remap and replace the loader's relocated table address."""
    if len(pages) <= EXPECTED_BANKS or any(page.end - page.offset > BANK_BUFFER for page in pages[1:]):
        raise ValueError("Expected additional pages that fit the stock cache")
    hook = TEXT_START + LOOKUP
    if elf[hook:hook + 24] != bytes.fromhex("e80312341b001202080a248e12b00000ffffd6320400c412"):
        raise ValueError("Unexpected message row lookup")
    hi, = struct.unpack_from("<I", elf, DIRECTORY_HI)
    lo, = struct.unpack_from("<I", elf, DIRECTORY_LO)
    if (hi, lo) != (0x3C050048, 0x24A542D8):
        raise ValueError("Unexpected message cache directory reference")

    zero, a0, t0, t1, t2, s0, s1, s2, s6, ra = 0, 4, 8, 9, 10, 16, 17, 18, 22, 31
    delta = address - (LOOKUP + 12)
    # The parent routine has already saved ra. The trampoline uses its local
    # link address as a known reference for both positions in the stock code.
    elf[hook:hook + 24] = pack([
        i_type(0x0F, zero, t0, delta >> 16),           # lui t0, high(delta)
        i_type(1, zero, 17, 1),                       # bgezal zero, next instruction pair
        i_type(0x0D, t0, t0, delta),                  # ori t0, t0, low(delta)
        r_type(t0, ra, t0, 0x21),                     # addu t0, t0, ra
        r_type(t0, zero, zero, 8),                    # jr t0
        i_type(0x0D, zero, s2, 1000),                 # ori s2, zero, 1000
    ])
    lookup = [
        r_type(s0, s2, zero, 0x1B),                   # divu zero, s0, s2
        i_type(0x23, s1, a0, 0xA08),                 # lw a0, cached_bank(s1)
        r_type(zero, zero, s6, 0x12),                 # mflo s6
        i_type(0x0C, s6, s6, 0xFFFF),                # andi s6, s6, 0xffff
        i_type(5, s6, a0, 3),                        # bne s6, a0, load uncached bank
        i_type(9, ra, t0, 0x1C),                     # cached path at original offset 0x2f9bc
        r_type(t0, zero, zero, 8),                    # jr t0
        0,
        i_type(9, ra, t0, 0x0C),                     # bank load path at original offset 0x2f9ac
        r_type(t0, zero, zero, 8),                    # jr t0
        0,
    ]
    scan = [
        0,                                           # addiu t0, t0, range table offset
        i_type(0x25, t0, t1, 2),                      # loop: lhu t1, row_count(t0)
        i_type(4, t1, zero, 7),                       # beqz t1, lookup
        i_type(0x25, t0, t2, 0),                      # lhu t2, first_row_id(t0)
        r_type(s0, t2, t2, 0x23),                    # subu t2, s0, t2
        r_type(t2, t1, t2, 0x2B),                    # sltu t2, t2, t1
        i_type(4, t2, zero, -6),                      # beqz t2, loop
        i_type(9, t0, t0, 8),                         # addiu t0, t0, range record size
        i_type(0x23, t0, t1, -4),                     # lw t1, previous record's adjustment
        r_type(s0, t1, s0, 0x21),                    # addu s0, s0, t1
    ]
    scan[0] = i_type(9, t0, t0, 4 * (len(scan) + len(lookup)))
    ranges = bytearray()
    for page_number, page in enumerate(pages[EXPECTED_BANKS:], EXPECTED_BANKS):
        start = page.rows[0]
        first = start.bank * 1000 + start.index
        ranges.extend(struct.pack("<HHI", first, len(page.rows), page_number * 1000 - first))
    ranges.extend(bytes(8))                           # zero row count ends the scan
    body = pack(scan + lookup) + ranges
    bank_edges = tuple(page.offset for page in pages) + (pages[-1].end,)
    directory = address + len(body)
    # The stock HI16/LO16 relocations remain on these two words. The ADDIU
    # sign-extends the low half, so round the high half before writing it.
    struct.pack_into("<I", elf, DIRECTORY_HI, (hi & 0xFFFF0000) | ((directory + 0x8000) >> 16))
    struct.pack_into("<I", elf, DIRECTORY_LO, (lo & 0xFFFF0000) | (directory & 0xFFFF))
    return body + struct.pack(f"<{len(bank_edges)}I", *bank_edges)
