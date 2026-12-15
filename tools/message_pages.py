"""Redirect logical row IDs to additional stock-sized message-cache pages."""

import struct

from message_banks import BANK_BUFFER, EXPECTED_BANKS
from vwf import i_type, pack, r_type


TEXT_START = 0xC0
LOOKUP = 0x2F994
DIRECTORY_HI = TEXT_START + 0x2EF78
DIRECTORY_LO = TEXT_START + 0x2EF80


def update_directories(program, before, after):
    """Update both directories and regenerate the page map if ranges changed."""
    from build_preview import BANK_TABLE, PROGRAM
    from message_banks import parse

    old, new = parse(before), parse(after)
    def layout(pages):
        return [(p.rows[0].identifier, len(p.rows)) for p in pages]

    if old[1].offset != new[1].offset:
        raise ValueError("Fixed bank-zero size changed")
    if any(p.end - p.offset > BANK_BUFFER for p in new):
        raise ValueError("Page exceeds the message cache")
    # Follow the loader's relocated LUI/ADDIU pair to the active directory.
    high, = struct.unpack_from("<I", program, DIRECTORY_HI)
    low, = struct.unpack_from("<I", program, DIRECTORY_LO)
    if (high >> 16, low >> 16) != (0x3C05, 0x24A5):
        raise ValueError("Unknown page loader")
    addr = ((high & 65535) << 16) + (low & 65535) - (0x10000 if low & 0x8000 else 0)
    phoff, = struct.unpack_from("<I", program, 28)
    stride, count = struct.unpack_from("<HH", program, 42)
    segments = [PROGRAM.unpack_from(program, phoff + i * stride) for i in range(count)]
    directory = struct.Struct(f"<{len(old) + 1}I")
    offsets = [s[1] + addr - s[2] for s in segments
               if s[0] == 1 and s[2] <= addr and addr + directory.size <= s[2] + s[4]]
    if len(offsets) != 1:
        raise ValueError("Cannot locate the page directory")
    head = struct.Struct(f"<{EXPECTED_BANKS}I")
    edges = tuple(page.offset for page in old) + (len(before),)
    if (head.unpack_from(program, BANK_TABLE) != edges[:EXPECTED_BANKS]
            or directory.unpack_from(program, offsets[0]) != edges):
        raise ValueError("Message archive does not match the installed page directories")
    result = bytearray(program)
    head.pack_into(result, BANK_TABLE, *(p.offset for p in new[:EXPECTED_BANKS]))
    if layout(old) != layout(new):
        # Validate the installed hook and its range table before redirecting
        # the same relocated instructions to the enlarged final segment.
        hook = TEXT_START + LOOKUP
        hi, _, lo = struct.unpack_from("<3I", program, hook)
        original = LOOKUP + 12 + ((hi & 65535) << 16) + (lo & 65535)
        body = install(result, original, old, replacing=True)
        start = offsets[0] + directory.size - len(body)
        if (program[start:start+len(body)] != body or
                program[hook:hook+24] != result[hook:hook+24]):
            raise ValueError("Unknown installed page remap")
        last = list(segments[-1])
        if last[0] != 1 or last[1] + last[4] != len(result) or last[4] != last[5]:
            raise ValueError("Expected a contiguous final load segment")
        result.extend(bytes(-len(result) % 4))
        address = last[2] + len(result) - last[1]
        result.extend(install(result, address, new, replacing=True))
        last[4] = last[5] = len(result) - last[1]
        PROGRAM.pack_into(result, phoff + (count - 1) * stride, *last)
        return bytes(result)
    directory.pack_into(result, offsets[0], *(p.offset for p in new), len(after))
    return bytes(result)


def install(elf, address, pages, *, replacing=False):
    """Install the row-ID remap and replace the loader's relocated table address."""
    if len(pages) <= EXPECTED_BANKS or any(page.end - page.offset > BANK_BUFFER for page in pages[1:]):
        raise ValueError("Expected additional pages that fit the stock cache")
    hook = TEXT_START + LOOKUP
    if not replacing and elf[hook:hook + 24] != bytes.fromhex("e80312341b001202080a248e12b00000ffffd6320400c412"):
        raise ValueError("Unexpected message row lookup")
    hi, = struct.unpack_from("<I", elf, DIRECTORY_HI)
    lo, = struct.unpack_from("<I", elf, DIRECTORY_LO)
    if not replacing and (hi, lo) != (0x3C050048, 0x24A542D8):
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
