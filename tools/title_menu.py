"""Render the English title-menu labels into the original indexed FTX cells."""

import argparse
from functools import lru_cache
import json
from pathlib import Path
import struct
import zlib

from PIL import Image, ImageDraw, ImageFont

from archive import entries, extract
from console_font import FONT_PATH
from ftx_inventory import indexed_palette, indexed_png, texture_pages
from game_image import ARCHIVE_DATA, ARCHIVE_HEADER, Disc, ROOT, default_iso


MEMBER = 84
PAGE = 2
PATH_HASH = 0x1FEEDDD6
ATLAS = ROOT / "work/ui/ftx/layout.json"
TRANSLATIONS = ROOT / "work/translation/en/title-graphics.en.json"


def default_font():
    return FONT_PATH


def rasterize(text, font_path, width, height, *, output_scale=1):
    available = width - 5
    for size in range(14, 10, -1):
        font = ImageFont.truetype(str(font_path), size)
        left, top, right, bottom = font.getbbox(text, stroke_width=1)
        visible_width, visible_height = right - left, bottom - top
        if visible_width * 0.84 <= available and visible_height <= height - 4:
            break
    else:
        if visible_width * 0.8 > available or visible_height > height - 4:
            raise ValueError(f"Label {text!r} exceeds the available texture cell")
    stroke = output_scale
    if output_scale != 1:
        font = ImageFont.truetype(str(font_path), size * output_scale)
        left, top, right, bottom = font.getbbox(text, stroke_width=stroke)
    glyphs = Image.new("RGBA", (right - left, bottom - top))
    ImageDraw.Draw(glyphs).text((-left, -top), text, font=font, fill=(255, 255, 255, 255),
                                stroke_width=stroke, stroke_fill=(8, 8, 8, 224))
    target = (min(visible_width, available) * output_scale, visible_height * output_scale)
    if glyphs.size != target:
        glyphs = glyphs.resize(target, Image.Resampling.LANCZOS)
    result = Image.new("RGBA", (width * output_scale, height * output_scale))
    result.paste(glyphs, (5 * output_scale, (height - visible_height) // 2 * output_scale))
    return result


def palette_matcher(palette):
    def color(r, g, b, alpha):
        return r * alpha // 255, g * alpha // 255, b * alpha // 255, alpha

    candidates = [color(r, g, b, min(alpha * 2, 255)) for r, g, b, alpha in struct.iter_unpack("4B", palette)]

    @lru_cache(maxsize=None)
    def find(rgba):
        if rgba[3] == 0:
            return 0
        sample = color(*rgba)
        return min(range(256), key=lambda index: sum((a - b) ** 2 for a, b in zip(sample, candidates[index])))

    return find


def localize(payload, font):
    page = texture_pages(payload)[PAGE]
    width, height = page["width"], page["height"]
    if (width, height) != (256, 512):
        raise ValueError("Unexpected title-menu atlas dimensions")
    match = palette_matcher(indexed_palette(payload, page))
    labels = json.loads(ATLAS.read_text(encoding="utf-8"))["084-02.png"]["labels"]
    translations = json.loads(TRANSLATIONS.read_text(encoding="utf-8"))
    result = bytearray(payload)
    start = page["start"] + 0x70
    # The original renderer uses 26-pixel rows. The two English-only stock rows
    # between these blocks and all other atlas pages keep their original indices.
    rows = [*range(0, 130, 26), *range(182, 312, 26)]
    if len(labels) != len(rows):
        raise ValueError("The label catalog does not match the title-menu rows")
    for label, y in zip(labels, rows):
        if not y <= label["y"] <= label["y"] + label["height"] <= y + 26:
            raise ValueError(f"Invalid texture cell for {label['id']}")
        text = translations[label["id"]]
        if not text or not text.isascii() or not text.isprintable():
            raise ValueError(f"Unsupported title-menu label {label['id']}")
        cell_width = min(width, label["x"] + label["width"] + 3)
        pixels = rasterize(text, font, cell_width, 26).tobytes()
        for row in range(26):
            raster = pixels[row * cell_width * 4:(row + 1) * cell_width * 4]
            indexed_row = bytes(match(rgba) for rgba in struct.iter_unpack("4B", raster))
            index = start + (y + row) * width
            result[index:index + width] = indexed_row.ljust(width, b"\0")
    return bytes(result), page, len(labels)


def build_patches(disc, font):
    index = entries(disc)
    member, original = next(extract(disc, [index[MEMBER]]))
    if member.path_hash != PATH_HASH or member.flags or member.size == member.stored_size:
        raise ValueError("Unexpected title-menu archive record")
    edited, page, labels = localize(original, font)
    stored = zlib.compress(edited, 9)
    end = min(entry.offset for entry in index if entry.stored_size and entry.offset > member.offset)
    if len(stored) > end - member.offset:
        raise ValueError("Compressed title-menu atlas would cross the next archive member")
    patches = (
        (ARCHIVE_HEADER, 32 + MEMBER * 24 + 20, struct.pack("<I", len(stored))),
        (ARCHIVE_DATA, member.offset, stored),
    )
    print(f"{labels} title-menu labels. Atlas stream: {len(stored)} bytes within a {end - member.offset}-byte extent.")
    return patches, indexed_png(edited, page)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--iso", type=Path, default=default_iso())
    cli.add_argument("--font", type=Path, default=default_font())
    cli.add_argument("--export", type=Path, help="Write the edited atlas page as a PNG")
    args = cli.parse_args()
    _, png = build_patches(Disc(args.iso), args.font)
    if args.export:
        args.export.write_bytes(png)
        print(args.export)


if __name__ == "__main__":
    main()
