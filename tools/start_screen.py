"""Localize the genre and publisher labels in the indexed start-screen artwork."""

import argparse
import json
from pathlib import Path
import struct
import zlib

from PIL import Image, ImageDraw, ImageFont

from archive import entries, extract
from ftx_inventory import indexed_palette, indexed_png, texture_pages
from game_image import ARCHIVE_DATA, ARCHIVE_HEADER, Disc, default_iso
from title_menu import ATLAS, TRANSLATIONS, default_font, palette_matcher


MEMBER = 503
PATH_HASH = 0xCE97BF2F
PAGE = 0


def repaint_label(original, patch, font_path, text, publisher):
    left, top, cell_width, height = (patch[key] for key in ("x", "y", "width", "height"))
    if not text or not text.isascii() or not text.isprintable():
        raise ValueError(f"Invalid start-screen label {patch['id']}")
    if not (0 <= left < left + cell_width <= original.width and 0 < top < top + height <= original.height):
        raise ValueError(f"Invalid start-screen cell {patch['id']}")
    tile = Image.new("RGBA", (cell_width, height))
    if publisher:
        # Continue the grass beneath this part of the copyright line. The
        # adjacent year and rights notice remain the original indexed pixels.
        source_top = top - height
        if source_top < 0:
            raise ValueError("Publisher cell has no background strip above it")
        background = original.crop((left, source_top, left + cell_width, top))
        tile.paste(background)
    else:
        if top + height == original.height:
            raise ValueError("Genre cell has no background strip beneath it")
        previous = original.crop((left, top - 1, left + cell_width, top))
        following = original.crop((left, top + height, left + cell_width, top + height + 1))
        for row in range(height):
            tile.paste(Image.blend(previous, following, (row + 1) / (height + 1)), (0, row))
    ink = (250, 250, 250, 255) if publisher else (9, 17, 24, 255)
    stroke = 1 if publisher else 0
    for size in range(11, 5, -1):
        font = ImageFont.truetype(str(font_path), size)
        x0, y0, x1, y1 = font.getbbox(text, stroke_width=stroke)
        if x1 - x0 <= cell_width - 1 and y1 - y0 <= height:
            break
    else:
        raise ValueError(f"Label {patch['id']} exceeds the original artwork cell")
    offset = ((cell_width - (x1 - x0)) // 2 - x0, (height - (y1 - y0)) // 2 - y0)
    ImageDraw.Draw(tile).text(offset, text, font=font, fill=ink, stroke_width=stroke,
                              stroke_fill=(43, 64, 45, 255))
    return tile


def localize(payload, font):
    page = texture_pages(payload)[PAGE]
    width, height = page["width"], page["height"]
    if (width, height) != (512, 256):
        raise ValueError("Unexpected start-screen page dimensions")
    palette = indexed_palette(payload, page)
    rgba = [(r, g, b, min(alpha * 2, 255)) for r, g, b, alpha in struct.iter_unpack("4B", palette)]
    start = page["start"] + 0x70
    pixels = payload[start:start + width * height]
    original = Image.frombytes("RGBA", (width, height), bytes(channel for index in pixels for channel in rgba[index]))
    find_color = palette_matcher(palette)
    layout = json.loads(ATLAS.read_text(encoding="utf-8"))["503-00.png"]["labels"]
    labels = json.loads(TRANSLATIONS.read_text(encoding="utf-8"))
    updated = bytearray(payload)
    for cell in layout:
        name = cell["id"]
        x, y = cell["x"], cell["y"]
        tile = repaint_label(original, cell, font, labels[name], publisher=name == "title.publisher")
        tile_width, tile_height = tile.size
        indices = bytes(find_color(pixel) for pixel in struct.iter_unpack("4B", tile.tobytes()))
        for row in range(tile_height):
            destination = start + (y + row) * width + x
            updated[destination:destination + tile_width] = indices[row * tile_width:(row + 1) * tile_width]
    return bytes(updated), page, len(layout)


def build_patches(disc, font):
    index = entries(disc)
    member, original = next(extract(disc, [index[MEMBER]]))
    if member.path_hash != PATH_HASH or member.flags or member.size == member.stored_size:
        raise ValueError("Unexpected start-screen archive record")
    updated, page, labels = localize(original, font)
    stored = zlib.compress(updated, 9)
    end = min(entry.offset for entry in index if entry.stored_size and entry.offset > member.offset)
    capacity = end - member.offset
    if len(stored) > capacity:
        raise ValueError(f"Start screen needs {len(stored)} bytes in its {capacity}-byte archive extent")
    patches = (
        (ARCHIVE_HEADER, 32 + MEMBER * 24 + 20, struct.pack("<I", len(stored))),
        (ARCHIVE_DATA, member.offset, stored),
    )
    print(f"{labels} start-screen labels. Atlas stream: {len(stored)} bytes within a {capacity}-byte extent.")
    return patches, indexed_png(updated, page)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--iso", type=Path, default=default_iso())
    cli.add_argument("--font", type=Path, default=default_font())
    cli.add_argument("--export", type=Path, help="Write the localized indexed page as a PNG")
    args = cli.parse_args()
    _, png = build_patches(Disc(args.iso), args.font)
    if args.export:
        args.export.write_bytes(png)
        print(args.export)


if __name__ == "__main__":
    main()
