"""Use the full dialogue panel and Segoe UI's fractional glyph advances."""

from functools import cache

from PIL import Image, ImageDraw, ImageFont

from console_font import FONT_PATH, FONT_SIZE
from vwf import pack

TILE_SIZE = 32
PHASES = 8
REFERENCE_SCALE = 4
FIRST_GLYPH = 33
LAST_GLYPH = 126
LEFT_MARGIN = 4
BASELINE = 26


@cache
def reference_font():
    return ImageFont.truetype(str(FONT_PATH), round(FONT_SIZE * 2 * REFERENCE_SCALE),
                              layout_engine=ImageFont.Layout.BASIC)


def glyph_raster(glyph, phase):
    """Rasterize one glyph with its original bearings at a 2× PSP pixel phase."""
    size = TILE_SIZE * REFERENCE_SCALE
    image = Image.new("L", (size, size))
    x = LEFT_MARGIN * REFERENCE_SCALE + phase * 2 * REFERENCE_SCALE // PHASES
    ImageDraw.Draw(image).text((x, BASELINE * REFERENCE_SCALE), glyph, font=reference_font(),
                               fill=255, anchor="ls")
    return image.resize((TILE_SIZE, TILE_SIZE), Image.Resampling.LANCZOS)


def dialogue_tiles():
    for glyph in map(chr, range(FIRST_GLYPH, LAST_GLYPH + 1)):
        for phase in range(PHASES):
            coverage = [(value + 8) // 17 for value in glyph_raster(glyph, phase).tobytes()]
            yield bytes(lo | hi << 4 for lo, hi in zip(coverage[::2], coverage[1::2], strict=True))


def race_paper_icons():
    """Blank, Square button and selection pointer in the dialogue texture format."""
    for icon in range(3):
        tile = Image.new("L", (32, 32))
        pen = ImageDraw.Draw(tile)
        if icon == 1:
            pen.rectangle((4, 4, 27, 27), outline=255, width=3)
        elif icon == 2:
            pen.polygon(((2, 7), (29, 7), (16, 24)), fill=255)
        coverage = [(value + 8) // 17 for value in tile.tobytes()]
        yield bytes(lo | hi << 4 for lo, hi in zip(coverage[::2], coverage[1::2], strict=True))


def segoe_metrics():
    chars = [chr(code) for code in range(32, 127)]
    font = reference_font()
    lengths = [font.getlength(char) for char in chars]
    # Use the same scale and font hinting as the direct 24.5-pixel reference.
    scale = 8 / (5 * 2 * REFERENCE_SCALE)
    advances = [round(length * scale * 64) for length in lengths]
    pairs = [
        round((font.getlength(first + second) - lengths[i] - lengths[j]) * scale * 16)
        for i, first in enumerate(chars) for j, second in enumerate(chars)
    ]
    if any(not -128 <= delta <= 127 for delta in pairs):
        raise ValueError("A Segoe UI kerning adjustment exceeds one signed byte")
    return advances, pairs


def patch(elf, symbols, load_base):
    def replace(at, original, updated):
        if elf[at:at + 4 * len(original)] != pack(original):
            raise ValueError(f"Unexpected dialogue renderer code at {at:#x}")
        elf[at:at + 4 * len(updated)] = pack(updated)

    def call(symbol, relocated=False):
        target = symbols[symbol]
        target = target - load_base if relocated else target & 0x0fffffff
        return 0x0c000000 | target >> 2

    def branch(at, target):
        return 0x10000000 | ((target - at - 4) // 4 & 0xffff)

    move_a0_s0 = 0x02002025
    move_a0_s1 = 0x02202025
    replace(0x2BC34, [0xAE00023C, 0xAE000240],
            [call("hd_initialize_dialogue_slots"), move_a0_s0])
    for start, end, original, helper in (
        (0x2BF20, 0x2BF54, [0x34040000, 0x02003025], "hd_destroy_dialogue_slots"),
        (0x2D3FC, 0x2D44C, [0x34110000, 0x02009825], "hd_create_dialogue_slots"),
    ):
        replace(start, original, [call(helper), move_a0_s0, branch(start + 8, end), 0])
    replace(0x2C33C, [0x0C10970B, 0x8E24000C], [
        call("hd_reset_dialogue_slots", relocated=True), move_a0_s0,
        branch(0x2C344, 0x2C364), 0,
    ])

    replace(0x2CA00, [0x34150000, 0x02C0B825], [
        call("hd_scroll_dialogue_slots"), move_a0_s0,
        branch(0x2CA08, 0x2CA54), 0,
    ])
    # The scroll loop's a1 is the flag for clearing the oldest row.
    replace(0x2C9FC, [0x0200B025], [0x03C02825])

    pointer_index = [0x8E240240, 0x8E25023C, 0x000431C0,
                     0x000420C0, 0x00C42021, 0x02242021, 0x00052880, 0x00852021]
    for start in (0x2E028, 0x2E06C, 0x2E098, 0x2E0CC):
        replace(start, pointer_index, [call("hd_dialogue_slot"), move_a0_s1, *([0] * 6)])
    for at in (0x2E048, 0x2E08C, 0x2E0BC, 0x2E0EC):
        replace(at, [0x8C84000C], [0x00402025])

    replace(0x2E0C4, [0x0C109559], [call("hd_dialogue_text", relocated=True)])
    replace(0x2DE78, [0x0C1683DD], [call("hd_dialogue_fit", relocated=True)])
    replace(0x2E1A0, [0x0C1683F2], [call("hd_dialogue_pen", relocated=True)])
