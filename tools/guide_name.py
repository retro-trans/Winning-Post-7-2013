"""Return the English guide name from the game's personnel name join."""
import json
import struct

from game_image import ROOT
from vwf import HOOK_OFFSET, ORIGINAL_SIZE, i_type, pack, r_type

JOIN_CALL = 0x5C388
STOCK_CONCAT = 0x3FA178
CAVE = HOOK_OFFSET + 7 * 4


def install(elf, pool_address):
    source = ROOT / "work/translation/en/personnel-draft.en.json"
    name = json.loads(source.read_text(encoding="utf-8"))["DATA/_ROOT/HU_SC2.WP7#2924"]
    english = f"{name['given_name']} {name['surname']}".encode("ascii") + b"\0"
    at = JOIN_CALL + 0xC0
    if elf[at:at + 8] != pack([0x0C000000 | STOCK_CONCAT >> 2, 0x02002825]):
        raise ValueError("Unexpected personnel name join call")
    zero, a0, a1, t0, t1, t2, s1, ra = 0, 4, 5, 8, 9, 10, 17, 31
    delta = pool_address - (JOIN_CALL + 8)
    fallback = STOCK_CONCAT - (JOIN_CALL + 8)
    # The stock routine has already copied the surname. Replace its return
    # pointer for this name, so the fixed 13-byte ring holds only stock text.
    code = pack([
        i_type(0x22, a0, t0, 3), i_type(0x26, a0, t0, 0),
        i_type(0x0F, zero, t1, 0x6393), i_type(0x0D, t1, t1, 0xC088),
        i_type(5, t0, t1, 11), i_type(0x22, a1, t0, 3),
        i_type(0x26, a1, t0, 0), i_type(0x0F, zero, t1, 0x8E8C),
        i_type(0x0D, t1, t1, 0xDC8C), i_type(5, t0, t1, 6),
        i_type(0x24, a1, t2, 4), i_type(5, t2, zero, 4),
        i_type(0x0F, zero, t0, delta >> 16), i_type(0x0D, t0, t0, delta),
        r_type(ra, zero, zero, 8), r_type(ra, t0, s1, 0x21),
        i_type(0x0F, zero, t0, fallback >> 16), i_type(0x0D, t0, t0, fallback),
        r_type(ra, t0, t0, 0x21), r_type(t0, zero, zero, 8), 0,
    ])
    end = HOOK_OFFSET + ORIGINAL_SIZE
    if CAVE + len(code) > end:
        raise ValueError("Guide hook exceeds the retired stock width code")
    struct.pack_into("<I", elf, at, 0x0C000000 | ((CAVE - 0xC0) >> 2))
    elf[CAVE:CAVE + len(code)] = code
    return english
