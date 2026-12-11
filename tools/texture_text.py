"""Render English labels and captions inside their original indexed FTX cells."""

import argparse
from collections import defaultdict
import json
from math import ceil
from pathlib import Path
import struct
import zlib

from PIL import Image, ImageDraw, ImageFont

from archive import entries, extract
from ftx_inventory import indexed_palette, indexed_png, texture_pages
from game_image import ARCHIVE_DATA, ARCHIVE_HEADER, Disc, ROOT, default_iso
from title_menu import default_font, palette_matcher


OPENING_HASHES = {25: 0x0BBE8CBB, 156: 0x4403EE76, 287: 0x7C495031, 370: 0x9B33C945, 516: 0xD3792B00}
PROFILE_HASHES = {132: 0x37C43D1B, 199: 0x552392D5}
LIST_HASHES = {48: 0x126261CF, 72: 0x1AB0F258, 163: 0x462EB013}
AWARD_HASHES = {49: 0x12C85FF5}
TACK_HASHES = {606: 0xF0844759}
OWNER_FORM_HASHES = {254: 0x70099ED6, 541: 0xDEB6CAF7}
HORSE_PANEL_HASHES = {12: 0x058770A6, 453: 0xBB8A4196, 481: 0xC69DCD2B}
AUTO_ADVANCE_HASHES = {483: 0xC7B5175C}
SETTINGS_HASHES = {217: 0x5C63D3B3}
REPORT_HASHES = {218: 0x5CA6A996, 295: 0x7FC9E75D}
BET_RESULT_HASHES = {629: 0xFB9C7252}
FARM_FACILITY_HASHES = {251: 0x6EEEB5A3}
RACE_SUMMARY_HASHES = {323: 0x8A2093BE, 339: 0x8FD9A2A2, 467: 0xC108E789}
SILKS_HASHES = {392: 0xA22D7B28}
FARM_MAP_HASHES = {573: 0xE7BAECBB}
EDITOR_HASHES = {305: 0x8391CF7B}
CONFIRMATION_HASHES = {286: 0x7BC16B00}
NAME_ENTRY_HASHES = {33: 0x0D4B5F5E}
REPORT_CARD_HASHES = {
    201: 0x55DDF93E, 204: 0x56BE209E, 236: 0x668338CB, 248: 0x6CC35A18, 263: 0x74CF934E,
    215: 0x5B0AF9AB, 277: 0x79C27F4F, 313: 0x86D4528A,
    332: 0x8E4E7117, 369: 0x9B2D9291, 380: 0x9DE82CC6, 395: 0xA2F92A45, 411: 0xAB57544A,
}
LIGHT_INK = {
    25: ((251, 247, 242, 255), (35, 19, 12, 232)),
    370: ((237, 232, 223, 255), (63, 33, 19, 240)),
}
DARK_INK = ((22, 22, 22, 255), (212, 212, 212, 240))
RASTER_SCALE = 4


def render_line(text, font_path, width, height, style, *, align="center", font_size=17, minimum_size=11, stroke=2):
    if not text.isascii() or not text.isprintable():
        raise ValueError(f"Invalid English caption {text!r}")
    ink, outline = style
    for size in range(font_size, minimum_size - 1, -1):
        font = ImageFont.truetype(str(font_path), size * RASTER_SCALE)
        left, top, right, bottom = font.getbbox(text, stroke_width=stroke * RASTER_SCALE)
        glyph_width = ceil((right - left) / RASTER_SCALE)
        glyph_height = ceil((bottom - top) / RASTER_SCALE)
        if glyph_width <= width - 2 and glyph_height <= height - 2:
            break
    if glyph_width <= 0 or glyph_height > height - 2 or glyph_width * 0.66 > width - 2:
        raise ValueError(f"Caption {text!r} exceeds a {width} by {height} pixel cell")
    crop = Image.new("RGBA", (right - left, bottom - top))
    ImageDraw.Draw(crop).text((-left, -top), text, font=font, fill=ink,
                              stroke_width=stroke * RASTER_SCALE, stroke_fill=outline)
    crop = crop.resize((min(glyph_width, width - 2), glyph_height), Image.Resampling.LANCZOS)
    result = Image.new("RGBA", (width, height))
    left = (width - crop.width) // 2 if align == "center" else 1
    result.paste(crop, (left, (height - crop.height) // 2))
    return result


def render_panel(text, font_path, width, height, spec, colors, background, *, output_scale=1):
    if not text or not text.isascii() or any(not line.isprintable() for line in text.splitlines()):
        raise ValueError(f"Invalid text in panel {spec['id']}")
    if not all(colors[index][3] for index in background):
        raise ValueError(f"Panel {spec['id']} needs a visible background sample")
    padding = spec.get("padding", 2)
    text_width = spec.get("text_width", width)
    if not 2 * padding < text_width <= width:
        raise ValueError(f"Invalid text width for panel {spec['id']}")
    available = text_width - 2 * padding
    layout_width = available * RASTER_SCALE
    if "text_width" not in spec:
        layout_width /= 0.72
    for size in range(spec["font_size"], spec.get("minimum_size", 9) - 1, -1):
        font = ImageFont.truetype(str(font_path), size * RASTER_SCALE)
        lines = []
        for paragraph in text.splitlines():
            line = ""
            for word in paragraph.split():
                extended = f"{line} {word}" if line else word
                if line and font.getlength(extended) > layout_width:
                    lines.append(line)
                    line = word
                else:
                    line = extended
            lines.append(line)
        spacing = size + 1
        if len(lines) <= spec.get("max_lines", height) and (len(lines) - 1) * spacing + size <= height - 2 and all(
            font.getlength(line) <= layout_width for line in lines
        ):
            break
    else:
        raise ValueError(f"Text does not fit panel {spec['id']}")
    rgba = tuple(map(bytes, colors))
    tile = Image.frombytes("RGBA", (width, height), b"".join(rgba[index] for index in background))
    if output_scale != 1:
        tile = tile.resize((width * output_scale, height * output_scale), Image.Resampling.NEAREST)
    inset = 2 if len(lines) > 1 else max(1, (height - size) // 2)
    for number, line in enumerate(lines):
        left, top, right, bottom = font.getbbox(line, anchor="lt")
        glyphs = Image.new("RGBA", (right - left, bottom - top))
        ImageDraw.Draw(glyphs).text((-left, -top), line, fill=spec["color"], font=font, anchor="lt")
        logical_width = min(available, ceil(glyphs.width / RASTER_SCALE))
        logical_height = ceil(glyphs.height / RASTER_SCALE)
        glyphs = glyphs.resize((logical_width * output_scale, logical_height * output_scale),
                               Image.Resampling.LANCZOS)
        x = (text_width - logical_width) // 2 if spec.get("align") == "center" else padding
        tile.alpha_composite(glyphs, (x * output_scale, (inset + number * spacing) * output_scale))
    return tile


def panel_background(original, begin, stride, height, label, x, y, w, h):
    sample_x = label.get("sample_x")
    sample_y = label.get("sample_y")
    if (sample_x is not None and not 0 <= sample_x < stride) or (
        sample_y is not None and not 0 <= sample_y < height
    ):
        raise ValueError(f"Invalid background sample for {label['id']}")
    if sample_x is None:
        if sample_y is None:
            raise ValueError(f"Missing background sample for {label['id']}")
        sample = begin + sample_y * stride + x
        return original[sample:sample + w] * h
    if sample_y is not None:
        return bytes((original[begin + sample_y * stride + sample_x],)) * (w * h)
    sample = begin + y * stride + sample_x
    return b"".join(bytes((index,)) * w for index in original[sample:sample + h * stride:stride])


def replace_page(original, result, page, spec, translations, font, opening):
    width, height = page["width"], page["height"]
    if (width, height) != (spec["width"], spec["height"]):
        raise ValueError("Unexpected FTX text page dimensions")
    palette = indexed_palette(original, page)
    alpha = palette[3::4]
    full_transparent = opening or spec.get("all_visible_pixels_are_text", False)
    if (full_transparent or any("ink" in label for label in spec["labels"])) and alpha[0]:
        raise ValueError("The transparent text page has no transparent zero index")
    colors = tuple((r, g, b, min(a * 2, 255)) for r, g, b, a in struct.iter_unpack("4B", palette))
    match = palette_matcher(palette)
    begin = page["start"] + 0x70
    covered = bytearray(width * height)
    for label in spec["labels"]:
        name = label["id"]
        x, y, w, h = (label[key] for key in ("x", "y", "width", "height"))
        if not (0 <= x < x + w <= width and 0 <= y < y + h <= height):
            raise ValueError(f"Invalid FTX text cell {name}")
        if opening:
            style = LIGHT_INK.get(spec["archive_member"], DARK_INK)
            tile = render_line(translations[name], font, w, h, style, font_size=17, minimum_size=9)
        elif "ink" in label:
            style = tuple(label["ink"]), tuple(label["outline"])
            rotated = label.get("vertical", False)
            line_width, line_height = (h, w) if rotated else (w, h)
            tile = render_line(translations[name], font, line_width, line_height, style,
                               align=label.get("align", "center"),
                               font_size=label["font_size"], minimum_size=label.get("minimum_size", 9),
                               stroke=label.get("stroke", 1))
            if rotated:
                tile = tile.transpose(Image.Transpose.ROTATE_270)
            if "sample_x" in label or "sample_y" in label:
                indices = panel_background(original, begin, width, height, label, x, y, w, h)
                background = Image.frombytes("RGBA", (w, h), b"".join(bytes(colors[i]) for i in indices))
                tile = Image.alpha_composite(background, tile)
        else:
            background = panel_background(original, begin, width, height, label, x, y, w, h)
            tile = render_panel(translations[name], font, w, h, label, colors, background)
        pixels = bytes(match(rgba) for rgba in struct.iter_unpack("4B", tile.tobytes()))
        for row in range(h):
            start = (y + row) * width + x
            if any(covered[start:start + w]):
                raise ValueError(f"FTX text cell {name} overlaps another cell")
            covered[start:start + w] = b"\1" * w
            result[begin + start:begin + start + w] = pixels[row * w:(row + 1) * w]
    if full_transparent and any(alpha[pixel] and not marked for pixel, marked in zip(
        original[begin:begin + width * height], covered
    )):
        raise ValueError("The caption manifest leaves visible source pixels outside its cells")


GROUPS = {
    "opening-captions": OPENING_HASHES,
    "new-game-profiles": PROFILE_HASHES,
    "list-headers": LIST_HASHES,
    "awards": AWARD_HASHES,
    "tack": TACK_HASHES,
    "owner-registration": OWNER_FORM_HASHES,
    "horse-management": HORSE_PANEL_HASHES,
    "auto-advance": AUTO_ADVANCE_HASHES,
    "settings": SETTINGS_HASHES,
    "management-reports": REPORT_HASHES,
    "bet-results": BET_RESULT_HASHES,
    "farm-facilities": FARM_FACILITY_HASHES,
    "race-summary": RACE_SUMMARY_HASHES,
    "silks": SILKS_HASHES,
    "farm-map": FARM_MAP_HASHES,
    "editor": EDITOR_HASHES,
    "confirmation": CONFIRMATION_HASHES,
    "name-entry": NAME_ENTRY_HASHES,
    "report-cards": REPORT_CARD_HASHES,
}


def compile_group(disc, font, group, member_hashes, export):
    by_member = defaultdict(list)
    layout = json.loads((ROOT / "work/ui/ftx" / f"{group}.json").read_text(encoding="utf-8"))
    translations = json.loads((ROOT / "work/translation/en" / f"{group}.en.json").read_text(encoding="utf-8"))
    ids = {label["id"] for spec in layout.values() for label in spec["labels"]}
    if ids != translations.keys():
        raise ValueError(f"The English catalog and FTX layout differ for {group}")
    for name, spec in layout.items():
        by_member[spec["archive_member"]].append((name, spec))
    if by_member.keys() != member_hashes.keys():
        raise ValueError(f"Unexpected FTX member list for {group}")
    index = entries(disc)
    patches = []
    for number, cells in sorted(by_member.items()):
        member = index[number]
        if member.path_hash != member_hashes[number] or member.flags or member.size == member.stored_size:
            raise ValueError(f"Unexpected FTX atlas record {number}")
        _, original = next(extract(disc, [member]))
        result = bytearray(original)
        pages = texture_pages(original)
        used = set()
        for name, spec in cells:
            page_number = spec["page"]
            if name != f"{number:03d}-{page_number:02d}.png" or page_number in used or not 0 <= page_number < len(pages):
                raise ValueError(f"Unexpected FTX text page {name}")
            used.add(page_number)
            page = pages[page_number]
            replace_page(original, result, page, spec, translations, font, opening=group == "opening-captions")
            if export is not None:
                (export / name).write_bytes(indexed_png(result, page))
        limit = min(entry.offset for entry in index if entry.stored_size and entry.offset > member.offset)
        capacity = limit - member.offset
        compressed = zlib.compress(result, 9)
        if len(compressed) > capacity:
            from zopfli.zlib import compress

            compressed = compress(bytes(result), numiterations=25)
        if len(compressed) > capacity:
            raise ValueError(f"FTX atlas {number} needs {len(compressed)} of {capacity} available bytes")
        patches.extend((
            (ARCHIVE_HEADER, 32 + number * 24 + 20, struct.pack("<I", len(compressed))),
            (ARCHIVE_DATA, member.offset, compressed),
        ))
    print(f"{len(ids)} English entries on {len(layout)} indexed pages for {group}.")
    return tuple(patches)


def build_patches(disc, font, export=None, groups=GROUPS):
    return tuple(
        patch for group in groups for patch in compile_group(disc, font, group, GROUPS[group], export)
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iso", type=Path, default=default_iso())
    parser.add_argument("--font", type=Path, default=default_font())
    parser.add_argument("--group", action="append", choices=GROUPS, help="Choose an atlas group to process")
    parser.add_argument("--export", type=Path, help="Export the edited pages as PNGs")
    args = parser.parse_args()
    if args.export:
        args.export.mkdir(parents=True, exist_ok=True)
    build_patches(Disc(args.iso), args.font, args.export, args.group or GROUPS)


if __name__ == "__main__":
    main()
