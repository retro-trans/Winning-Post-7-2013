"""Rasterize Segoe UI Regular into the game's half-width bitmap font."""

from functools import cache
from math import ceil
import os
from pathlib import Path
import struct
import zlib

from PIL import Image, ImageDraw, ImageFont

from archive import entries, extract
from game_image import ARCHIVE_DATA, ARCHIVE_HEADER


FONT_PATH = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts/segoeui.ttf"
PACK = 128
HALF_WIDTH = 297
PACK_FONT_OFFSET = 446464
HALF_WIDTH_SIZE = 17920
# Native PSP pixels. The welcome textbox advances by 0.96 native pixels
# per width unit and stretches the complete 16-texel tile to that advance.
FONT_SCALE = 16
FONT_SIZE = 12.25
GLYPH_SIZE = 16
BASELINE = 13
PIXELS_PER_ADVANCE = 0.96
# Stock glyph order, as stored in pairs. The middle dot and subsequent kana
# use the original artwork.
ROMAN_GLYPHS = " !\"&'()×+,-./0123456789:=?@ABCDEFGHIJKLMNOPQRSTUVWXYZ¥·abcdefghijklmnopqrstuvwxyz"


@cache
def raster_font():
    font = ImageFont.truetype(str(FONT_PATH), round(FONT_SIZE * FONT_SCALE))
    if font.getname() != ("Segoe UI", "Regular"):
        raise ValueError(f"Expected Segoe UI Regular at {FONT_PATH}")
    return font


@cache
def glyph_strip(character):
    canvas = Image.new("L", (GLYPH_SIZE * FONT_SCALE, GLYPH_SIZE * FONT_SCALE))
    origin = 2 * FONT_SCALE
    ImageDraw.Draw(canvas).text((origin, BASELINE * FONT_SCALE), character,
                                font=raster_font(), fill=255, anchor="ls")
    bounds = canvas.getbbox()
    if bounds is None:
        return None, 0
    left, top, right, bottom = bounds
    if top == 0 or bottom == canvas.height or left == 0 or right == canvas.width:
        raise ValueError(f"Segoe UI glyph {character!r} exceeds its source canvas")
    return canvas.crop((left, 0, right, canvas.height)), left - origin


@cache
def glyph_advance(character):
    strip, _ = glyph_strip(character)
    scale = FONT_SCALE * PIXELS_PER_ADVANCE
    native = raster_font().getlength(character) / scale
    ink = ceil(strip.width / scale) if strip is not None else 1
    return max(ink, round(native))


def glyph_pixels(character, *, resolution=GLYPH_SIZE):
    strip, bearing = glyph_strip(character)
    if strip is None:
        return bytes(resolution ** 2)
    cell_width = round(glyph_advance(character) * PIXELS_PER_ADVANCE * FONT_SCALE)
    cell_height = GLYPH_SIZE * FONT_SCALE
    cell = Image.new("L", (cell_width, cell_height))
    cell.paste(strip, (max(0, min(bearing, cell_width - strip.width)), 0))
    # Invert the per-character quad transform. The PSP then restores the
    # outline to its target proportions while sampling the original tile.
    return cell.resize((resolution, resolution), Image.Resampling.LANCZOS).tobytes()


def ascii_advances():
    return {code: glyph_advance(chr(code)) for code in range(0x20, 0x7F)}


def rasterize_half_width(stock):
    if len(stock) != HALF_WIDTH_SIZE:
        raise ValueError("The stock half-width font has an unexpected size")
    result = bytearray(stock)
    for index, character in enumerate(ROMAN_GLYPHS):
        if character in " ·":
            continue
        pixels = [(value + 8) // 17 for value in glyph_pixels(character)]
        for y in range(GLYPH_SIZE):
            start = index // 2 * 256 + index % 2 * 8 + y * 16
            line = pixels[y * GLYPH_SIZE:(y + 1) * GLYPH_SIZE]
            result[start:start + 8] = bytes(a | b << 4 for a, b in zip(line[::2], line[1::2], strict=True))
    return bytes(result)


def build_patches(disc):
    index = entries(disc)
    members = (index[PACK], index[HALF_WIDTH])
    if [(member.path_hash, member.size) for member in members] != [(914834325, 466944), (2151460699, HALF_WIDTH_SIZE)]:
        raise ValueError("Unexpected stock bitmap font archive records")
    unpacked = {member.index: payload for member, payload in extract(disc, members)}
    packed = unpacked[PACK]
    half_width = unpacked[HALF_WIDTH]
    end = PACK_FONT_OFFSET + HALF_WIDTH_SIZE
    if packed[PACK_FONT_OFFSET:end] != half_width:
        raise ValueError("The packed and standalone bitmap font copies differ")
    rendered = rasterize_half_width(half_width)
    payloads = {PACK: packed[:PACK_FONT_OFFSET] + rendered + packed[end:], HALF_WIDTH: rendered}
    patches = []
    for member in members:
        next_offset = min(other.offset for other in index if other.stored_size and other.offset > member.offset)
        capacity = next_offset - member.offset
        compressed = zlib.compress(payloads[member.index], 9)
        if len(compressed) > capacity:
            from zopfli.zlib import compress

            compressed = compress(payloads[member.index], numiterations=25)
        if len(compressed) > capacity:
            raise ValueError(f"Bitmap font archive member {member.index} exceeds its original extent")
        patches.extend((
            (ARCHIVE_HEADER, 32 + member.index * 24 + 20, struct.pack("<I", len(compressed))),
            (ARCHIVE_DATA, member.offset, compressed),
        ))
    print("Segoe UI Regular rasterized into both stock half-width font copies.")
    return tuple(patches)
