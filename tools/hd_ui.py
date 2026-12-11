"""Compile native 2x title-menu and secretary profile sprites for PPSSPP."""

from io import BytesIO
import json
from pathlib import Path
import struct
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

from archive import entries, extract
from console_font import FONT_PATH, raster_font
from hd_dialogue import dialogue_tiles, segoe_metrics
from ftx_inventory import indexed_palette, indexed_png, texture_pages
from game_image import Disc, ROOT, default_iso
from texture_text import (
    CONFIRMATION_HASHES, NAME_ENTRY_HASHES, OWNER_FORM_HASHES, PROFILE_HASHES, panel_background, render_panel,
)
from title_menu import ATLAS, MEMBER, PAGE, TRANSLATIONS, palette_matcher, rasterize


LOAD_BASE = 0x08804000
DRAW_CALL = 0x42161C
JOIN_CALL = 0x5C448
IME_CHOICE_EXIT = 0x17C54
CALENDAR_MEMBER = 254
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
DETAIL_FONT_SIZES = {"tab": 16, "line_tab": 12, "radar": 18, "card": 17}
JOCKEY_ATLASES = {
    "215-00.png": {
        "Name", "Affil.", "L/St", "St/C", "C/DC", "Debut", "Big Race", "Wet Track",
        "Regional", "Start", "Long Rein", "New Rider", "Abroad", "Fillies/M.",
        "Settling", "Turf", "Dirt", "Longshot", "Windmill", "Strong", "Pace",
    },
    "215-01.png": {"Active Years", "1984", "2014"},
    "248-08.png": {"Lead/Stalk", "Stalk/Close", "Close/Deep"},
    "305-05.png": {"Active Years", "Train Later", "Trainable"},
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def person_records():
    from name_tables import personnel

    translations = ROOT / "work/translation/en"
    secretaries = read_json(translations / "personnel-draft.en.json")
    stock = Disc(default_iso())
    index = entries(stock)
    payloads = {entry.index: data for entry, data in extract(stock, [index[406], index[502]])}
    stock_secretaries = {row["id"]: row for row in personnel(payloads[406])}
    rows = {}
    for key, english in secretaries.items():
        if "/HU_SC2.WP7#" in key:
            source = stock_secretaries[int(key.rsplit("#", 1)[1])]
            rows[tuple(source[field].encode("cp932") for field in ("surname", "given_name"))] = (
                f"{english['given_name']} {english['surname']}")
    for surname, given_name, display in (
        ("相馬", "蘭子", "Ranko Soma"),
        ("臼井", "洋寿", "Hirotoshi Usui"),
        ("岡崎", "茂雄", "Shigeo Okazaki"),
        ("藤山", "和昭", "Kazuaki Fujiyama"),
    ):
        rows[surname.encode("cp932"), given_name.encode("cp932")] = display
    jockeys = read_json(translations / "jockey-display.en.json")
    payload = payloads[502]
    for key, target in jockeys.items():
        start = int(key) * 32
        record = payload[start:start + 32]
        fields = tuple(record[i:i + 7].split(b"\0", 1)[0] for i in (4, 11))
        if all(fields):
            rows.setdefault(fields, target)
    records = [".globl hd_person_name_count", "hd_person_name_count:", f".word {len(rows)}",
               ".globl hd_person_names", "hd_person_names:"]
    names = []
    for i, (fields, target) in enumerate(rows.items()):
        raw = b"".join(value.ljust(8, b"\0") for value in fields)
        if len(raw) != 16:
            raise ValueError("Personnel key exceeds its roster field")
        records.extend([".byte " + ", ".join(map(str, raw)), f".word hd_name_{i}"])
        names.extend([f"hd_name_{i}:", ".byte " + ", ".join(map(str, target.encode("ascii") + b"\0"))])
    return records + names


def linked_symbols(program, sections):
    for section in sections:
        if section[1] != 2:
            continue
        strings = sections[section[6]]
        names = program[strings[4]:strings[4] + strings[5]]
        for offset, value, _, _, _, _ in struct.iter_unpack("<IIIBBH", program[section[4]:section[4]+section[5]]):
            yield names[offset:names.index(0, offset)].decode("ascii"), value


def fingerprint(payload, page):
    # The game swizzles the linear archive raster in blocks of 16x8 bytes.
    width = page["width"]
    start = page["start"] + 0x70
    sample = b"".join(payload[start + y * width + x:start + y * width + x + 16]
                      for x in range(0, 64, 16) for y in range(8))
    hash_value = 2166136261
    for value, in struct.iter_unpack("<I", sample):
        hash_value = ((hash_value ^ value) * 16777619) & 0xFFFFFFFF
    return hash_value


def indexed_image(image, palette, width, height):
    expanded = Image.new("RGBA", (width, height))
    expanded.paste(image)
    match = palette_matcher(palette)
    return bytes(match(pixel) for pixel in expanded.getdata())


def palette_bytes(palette):
    """Convert the stored PS2 alpha range to the PSP CLUT used by the draw."""
    rgb = bytearray(palette)
    rgb[3::4] = bytes(min(value * 2, 255) for value in rgb[3::4])
    return rgb


def title_sprites(payload):
    page = texture_pages(payload)[PAGE]
    palette = indexed_palette(payload, page)
    signature = fingerprint(payload, page)
    labels = read_json(ATLAS)["084-02.png"]["labels"]
    translations = read_json(TRANSLATIONS)
    for label, y in zip(labels, [*range(0,130,26), *range(182,312,26)], strict=True):
        cell_width = min(page["width"], label["x"] + label["width"] + 3)
        image = rasterize(translations[label["id"]], FONT_PATH, cell_width, 26, output_scale=2)
        yield (signature, y * 16 + 8, 156, 26, 156,
               indexed_image(image, palette, 512, 64), b"", palette_bytes(palette))
    reference = Image.open(BytesIO(indexed_png(payload, page))).convert("RGBA")
    for text, y in (("PlayStation BB Unit", 130), ("Game Previews", 156)):
        # These English labels are already on the stock page. Keep their
        # visible footprint when switching them to the bundled font.
        alpha = reference.crop((0, y, 156, y + 26)).getchannel("A")
        bounds = alpha.point(lambda value: 255 if value >= 96 else 0).getbbox()
        left, top, right, bottom = bounds
        label = rasterize(text, FONT_PATH, 156, 26, output_scale=2)
        ink = label.crop(label.getbbox()).resize(((right - left) * 2, (bottom - top) * 2),
                                               Image.Resampling.LANCZOS)
        image = Image.new("RGBA", (312, 52))
        image.paste(ink, (2 * left, 2 * top))
        yield (signature, y * 16 + 8, 156, 26, 156,
               indexed_image(image, palette, 512, 64), b"", palette_bytes(palette))


def render_card_page(payload, page, labels, translations, width, height):
    palette = indexed_palette(payload, page)
    colors = [tuple(pixel) for pixel in struct.iter_unpack("4B", palette_bytes(palette))]
    low = Image.open(BytesIO(indexed_png(payload, page))).convert("RGBA")
    canvas = low.crop((0, 0, width, height)).resize((2 * width, 2 * height), Image.Resampling.NEAREST)
    for label in labels:
        x, y, w, h = (label[key] for key in ("x", "y", "width", "height"))
        background = panel_background(payload, page["start"] + 0x70, page["width"], page["height"],
                                      label, x, y, w, h)
        image = render_panel(translations[label["id"]], FONT_PATH, w, h, label, colors, background,
                             output_scale=2)
        canvas.paste(image, (x * 2, y * 2))
    return canvas, palette


def profile_sprites(payload, member, layout, translations):
    pages = texture_pages(payload)
    for spec in layout.values():
        if spec["archive_member"] != member:
            continue
        first_label = spec["labels"][0]["id"]
        page = pages[spec["page"]]
        if first_label == "new_game.normal.name":
            # Both scenario atlases share this page and its texture signature.
            if member == 132:
                yield from owner_type_sprites(payload, page, spec["labels"], translations)
            continue
        if ".secretary." not in first_label:
            continue
        canvas, palette = render_card_page(payload, page, spec["labels"], translations, 288, 235)
        yield (fingerprint(payload, page), 8, 288, 235, 240,
               indexed_image(canvas.crop((0, 0, 480, 470)), palette, 512, 512),
               indexed_image(canvas.crop((480, 0, 576, 470)), palette, 128, 512),
               palette_bytes(palette))


def owner_type_sprites(payload, page, labels, translations):
    width, height = 216, 76
    natural_labels = []
    for label in labels:
        natural = dict(label, text_width=label["width"])
        if label["id"].endswith(".description"):
            # Keep both descriptions at one size and sample the card's
            # unprinted background margin behind the four-line text area.
            # Cover the extra pixel of backing on both sides of the old copy.
            width_with_backing = label["width"] + 2
            natural.update(x=label["x"] - 1, width=width_with_backing, text_width=width_with_backing,
                           padding=3, font_size=9, minimum_size=9, max_lines=4, sample_x=212)
        natural_labels.append(natural)
    canvas, palette = render_card_page(payload, page, natural_labels, translations, width, 2 * height)
    signature = fingerprint(payload, page)
    for y in (0, height):
        card = canvas.crop((0, 2 * y, 2 * width, 2 * (y + height)))
        yield (signature, y * 16 + 8, width, height, width,
               indexed_image(card, palette, 512, 256), b"", palette_bytes(palette))


def confirmation_sprites(payload):
    spec = read_json(ROOT / "work/ui/ftx/confirmation.json")["286-01.png"]
    translations = read_json(ROOT / "work/translation/en/confirmation.en.json")
    page = texture_pages(payload)[spec["page"]]
    palette = indexed_palette(payload, page)
    reference = Image.open(BytesIO(indexed_png(payload, page))).convert("RGBA")
    signature = fingerprint(payload, page)
    font = raster_font()
    # The stock draw uses two adjacent 58-by-18 UV cells on the shared UI page.
    for label, y in zip(spec["labels"], (141, 159), strict=True):
        text = translations[label["id"]]
        stock_ink = reference.crop((0, y, 58, y + 18)).getchannel("A")
        left, top, right, bottom = stock_ink.point(lambda value: 255 if value >= 96 else 0).getbbox()
        x0, y0, x1, y1 = font.getbbox(text)
        ink = Image.new("RGBA", (x1 - x0, y1 - y0))
        ImageDraw.Draw(ink).text((-x0, -y0), text, font=font, fill=tuple(label["ink"]))
        height = 2 * (bottom - top)
        width = round(height * ink.width / ink.height)
        if width > 116 or height > 36:
            raise ValueError(f"Confirmation label exceeds its stock cell: {text}")
        ink = ink.resize((width, height), Image.Resampling.LANCZOS)
        image = Image.new("RGBA", (116, 36))
        image.paste(ink, (left + right - width // 2, 2 * top))
        yield (signature, y * 16 + 8, 58, 18, 58,
               indexed_image(image, palette, 512, 64), b"", palette_bytes(palette))


def registration_label(text, width, height, ink_height, color=(48, 39, 20)):
    font = raster_font()
    left, top, right, bottom = font.getbbox(text)
    ink = Image.new("RGBA", (right - left, bottom - top))
    ImageDraw.Draw(ink).text((-left, -top), text, font=font, fill=(*color, 255))
    target_height = min(ink_height, round(ink.height * (2 * width - 6) / ink.width))
    target_width = round(ink.width * target_height / ink.height)
    ink = ink.resize((target_width, target_height), Image.Resampling.LANCZOS)
    image = Image.new("RGBA", (2 * width, 2 * height))
    image.paste(ink, ((image.width - ink.width) // 2, (image.height - ink.height) // 2))
    return image


def registration_sprites(payload, member):
    calendar_font = None
    if member == CALENDAR_MEMBER:
        calendar_font = ImageFont.truetype(str(FONT_PATH), 4 * 24)
        months = [(i % 6 * 26, 141 + i // 6 * 18, 26, 18, label, None)
                  for i, label in enumerate(MONTHS)]
        days = [(i % 7 * 22, 177 + i // 7 * 15, 22, 15, str(i + 1), None)
                for i in range(31)]
        cells = {3: months + days}
    else:
        layout = read_json(ROOT / "work/ui/ftx/name-entry.json")
        translations = read_json(ROOT / "work/translation/en/name-entry.en.json")
        # The keyboard draws the 72-pixel label cell plus two pixels of padding.
        cells = {spec["page"]: [
            (label["x"], label["y"], 74, label["height"],
             translations[label["id"]], 22) for label in spec["labels"]]
                 for spec in layout.values()}
    pages = texture_pages(payload)
    # A single ink color and eight-bit coverage keep the small lettering clear.
    palette = bytes(channel for alpha in range(256) for channel in (48, 39, 20, alpha))
    for page_index, labels in cells.items():
        signature = fingerprint(payload, pages[page_index])
        for x, y, width, height, label, ink_height in labels:
            if calendar_font is None:
                ink = registration_label(label, width, height, ink_height).getchannel("A")
            else:
                ink = Image.new("L", (2 * width, 2 * height))
                roster_atlas_text(ink, label, calendar_font, 255)
            stride = 1 << (ink.width - 1).bit_length()
            texture = Image.new("L", (stride, 64))
            texture.paste(ink)
            yield (signature, y * 16 + 8, width, height, width, texture.tobytes(),
                   b"", palette, x * 16 + 8, stride.bit_length() - 1)


def registration_form_sprite(payload, member):
    layout = read_json(ROOT / "work/ui/ftx/owner-registration.json")
    spec = next(spec for spec in layout.values() if spec["archive_member"] == member)
    page = texture_pages(payload)[spec["page"]]
    palette = indexed_palette(payload, page)
    low = Image.open(BytesIO(indexed_png(payload, page))).convert("RGBA")
    width, height = 296, 94
    box = (59, 70, 96, 84)
    source = low.getpixel((271, 26))
    low.paste(source, box)
    canvas = low.crop((0, 0, width, height)).resize((2 * width, 2 * height), Image.Resampling.NEAREST)
    canvas.alpha_composite(registration_label("/", 10, 14, 16), (2 * 57, 2 * 70))
    yield (fingerprint(payload, page), 8, width, height, 240,
           indexed_image(canvas.crop((0, 0, 480, 2 * height)), palette, 512, 256),
           indexed_image(canvas.crop((480, 0, 2 * width, 2 * height)), palette, 128, 512),
           palette_bytes(palette))


def stallion_sprites(payload, member, layout, translations):
    pages = texture_pages(payload)
    color = (60, 74, 22)
    palette = bytes(channel for alpha in range(256) for channel in (*color, alpha))
    fonts = {group: ImageFont.truetype(str(FONT_PATH), 4 * size)
             for group, size in DETAIL_FONT_SIZES.items()}
    for label, region in layout.items():
        atlas_member, page, x, y, width, height, style = region
        if atlas_member != member:
            continue
        if isinstance(style, str):
            ink = Image.new("L", (2 * width, 2 * height))
            roster_atlas_text(ink, translations[label], fonts[style], 255)
        else:
            ink = registration_label(translations[label], width, height, style, color).getchannel("A")
        stride = 1 << (ink.width - 1).bit_length()
        raster = Image.new("L", (stride, 64))
        raster.paste(ink)
        yield (fingerprint(payload, pages[page]), y * 16 + 8, width, height, width, raster.tobytes(),
               b"", palette, x * 16 + 8, stride.bit_length() - 1)


def roster_atlas_text(image, text, font, color, *, left_aligned=False):
    # Render at 4x the HD texture size and downsample both axes equally.
    mask = Image.new("L", (image.width * 4, image.height * 4))
    ascent, descent = font.getmetrics()
    baseline = (mask.height + ascent - descent) // 2
    if font.getlength(text) > mask.width:
        raise ValueError(f"Roster label exceeds its atlas cell: {text}")
    origin, anchor = (20, "ls") if left_aligned else (mask.width // 2, "ms")
    ImageDraw.Draw(mask).text((origin, baseline), text, font=font, fill=255, anchor=anchor)
    image.paste(color, (0, 0, *image.size), mask.resize(image.size, Image.Resampling.LANCZOS))


def repainted_panel_sprites(payload, member, layouts, translations):
    matching = [spec for spec in layouts if spec["member"] == member]
    if not matching:
        return
    pages = texture_pages(payload)
    for spec in matching:
        page = pages[spec["page"]]
        x, y, width, height = spec["rect"]
        palette = indexed_palette(payload, page)
        atlas = Image.open(BytesIO(indexed_png(payload, page))).convert("RGBA")
        panel = atlas.crop((x, y, x + width, y + height))
        canvas = panel.resize((2 * width, 2 * height), Image.Resampling.NEAREST)
        for identifier, left, top, w, h, sample_x, size in spec["labels"]:
            if not (0 <= left < left + w <= width and 0 <= top < top + h <= height and 0 <= sample_x < width):
                raise ValueError(f"Invalid label region for {identifier}")
            font = ImageFont.truetype(str(FONT_PATH), 4 * size)
            if spec.get("transparent"):
                coverage = Image.new("L", (2 * w, 2 * h))
                roster_atlas_text(coverage, translations[identifier], font, 255,
                                  left_aligned=spec.get("left_aligned", False))
                label = Image.new("RGBA", coverage.size, (*spec["ink"][:3], 0))
                label.putalpha(coverage)
                canvas.paste(label, (2 * left, 2 * top))
                continue
            background = panel.crop((sample_x, top, sample_x + 1, top + h))
            if spec.get("vertical"):
                background = background.crop((0, 0, 1, 1))
            label = background.resize((2 * w, 2 * h), Image.Resampling.NEAREST)
            if spec.get("vertical"):
                label = label.transpose(Image.Transpose.ROTATE_270)
            roster_atlas_text(label, translations[identifier], font, tuple(spec["ink"]),
                              left_aligned=spec.get("left_aligned", False))
            if spec.get("vertical"):
                label = label.transpose(Image.Transpose.ROTATE_90)
            canvas.paste(label, (2 * left, 2 * top))
        first = min(width, 240)
        stride = 1 << (2 * first - 1).bit_length()
        texture_height = max(64, 1 << (2 * height - 1).bit_length())
        raster = indexed_image(canvas.crop((0, 0, 2 * first, 2 * height)), palette, stride, texture_height)
        remainder = width - first
        tail = b""
        if remainder:
            tail_stride = 1 << (2 * remainder - 1).bit_length()
            tail = indexed_image(canvas.crop((2 * first, 0, 2 * width, 2 * height)), palette,
                                 tail_stride, texture_height)
        yield (fingerprint(payload, page), y * 16 + 8, width, height, first, raster, tail,
               palette_bytes(palette), x * 16 + 8, stride.bit_length() - 1)


def office_sprites(payload, layout, translations):
    width, height = layout["cell"]
    left = layout.get("text_left", 0)
    source_x = layout.get("x", 0)
    source_y = layout.get("y", 0)
    page = texture_pages(payload)[layout["page"]]
    palette = indexed_palette(payload, page)
    atlas = Image.open(BytesIO(indexed_png(payload, page))).convert("RGBA")
    font = ImageFont.truetype(str(FONT_PATH), 4 * layout.get("font_size", 18))
    signature = fingerprint(payload, page)
    stride = 1 << (2 * width - 1).bit_length()
    ink = tuple(layout.get("ink", (32, 26, 5, 255)))
    for index, identifier in enumerate(layout["rows"]):
        y = source_y + height * index
        canvas = Image.new("RGBA", (2 * width, 2 * height))
        if left:
            icon = atlas.crop((source_x, y, source_x + left, y + height))
            canvas.paste(icon.resize((2 * left, 2 * height), Image.Resampling.NEAREST))
        label = Image.new("RGBA", (2 * (width - left), 2 * height), (*ink[:3], 0))
        coverage = Image.new("L", label.size)
        roster_atlas_text(coverage, translations[identifier], font, 255)
        label.putalpha(coverage)
        canvas.paste(label, (2 * left, 0))
        yield (signature, y * 16 + 8, width, height, width,
               indexed_image(canvas, palette, stride, 64), b"", palette_bytes(palette), source_x * 16 + 8,
               stride.bit_length() - 1)


def jockey_sprites(payload, member, layouts):
    pages = texture_pages(payload)
    green = (55, 68, 18)
    alpha_palette = bytes(channel for alpha in range(256) for channel in (*green, alpha))
    for name, (spec, translations) in layouts.items():
        if spec["archive_member"] != member:
            continue
        page = pages[spec["page"]]
        signature = fingerprint(payload, page)
        is_badge = name == "248-03.png"
        if is_badge:
            stock = Image.open(BytesIO(indexed_png(payload, page))).convert("RGBA")
        font = ImageFont.truetype(str(FONT_PATH), 4 * (16 if is_badge else 15))
        for label in spec["labels"]:
            text = translations[label["id"]]
            if not is_badge and text not in JOCKEY_ATLASES[name]:
                continue
            x, y, width, height = (label[key] for key in ("x", "y", "width", "height"))
            if name == "215-01.png":
                # The draw includes the one-pixel left margin of these cells.
                x, width = x - 1, width + 1
            elif name == "305-05.png":
                # The list draws a full 52-texel cell around each label.
                width = 52
            draw_width = width
            if is_badge:
                # A 48x14 badge includes the border around the mapped 42x12 text.
                x, y, width, height = x - 3, y - 1, 48, 14
                draw_width = width
                cell = stock.crop((x, y, x + width, y + height)).convert("RGB")
                for row in range(1, height - 1):
                    cell.paste(cell.getpixel((2, row)), (3, row, width - 3, row + 1))
                cell = cell.resize((2 * width, 2 * height), Image.Resampling.NEAREST)
                enabled = (x // 48) % 2
                roster_atlas_text(cell, text, font, (38, 50, 12) if enabled else (232, 232, 226))
                indexed = cell.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
                palette = bytes(channel for rgb in struct.iter_unpack("3B", bytes(indexed.getpalette()))
                                for channel in (*rgb, 255)).ljust(1024, b"\0")
                indexed = Image.frombytes("L", indexed.size, indexed.tobytes())
            else:
                if name == "248-08.png":
                    draw_width = 39
                indexed = Image.new("L", (2 * draw_width, 2 * height))
                roster_atlas_text(indexed, text, font, 255, left_aligned=text in {"Name", "Affil."})
                palette = alpha_palette
            stride = 1 << (indexed.width - 1).bit_length()
            raster = Image.new("L", (stride, 64))
            raster.paste(indexed)
            yield (signature, y * 16 + 8, width, height, draw_width, raster.tobytes(),
                   b"", palette, x * 16 + 8, stride.bit_length() - 1)


def stallion_name_records():
    sources = read_json(ROOT / "work/glossary/stallion-display-source.json")
    translations = read_json(ROOT / "work/translation/en/stallion-names.en.json")
    if sources.keys() != translations.keys():
        raise ValueError("The English stallion name catalog and stock tables differ")
    records = []
    strings = []
    for group, size in (("farm_names", 25), ("sire_lines", 60)):
        if len(sources[group]) != size or len(translations[group]) != size:
            raise ValueError(f"Incorrect stock stallion name count for {group}")
        records.extend([".balign 4", f".globl hd_{group}", f"hd_{group}:"])
        for i, (source, english) in enumerate(zip(sources[group], translations[group], strict=True)):
            symbol = f"{group}_{i}"
            records.append(f".word {symbol}_source, {symbol}_english")
            for tag, value in (("source", source.encode("cp932")), ("english", english.encode("ascii"))):
                strings.extend([f"{symbol}_{tag}:", ".byte " + ", ".join(map(str, value + b"\0"))])
    return records + strings


def course_record_names(disc, index, translations):
    from name_tables import horse_name_charset

    charset = horse_name_charset()
    names = set()
    for _, payload in extract(disc, [index[170], index[528]]):
        if len(payload) != 353 * 16:
            raise ValueError("Unexpected course record table size")
        for offset in range(0, 352 * 16, 16):
            encoded = payload[offset:offset + 14].split(b"\0", 1)[0]
            if encoded:
                names.add("".join(charset[byte] for byte in encoded))
    missing = names - translations.keys()
    if missing:
        raise ValueError(f"Missing course record translations: {', '.join(sorted(missing))}")

    rows = [".balign 4", ".globl hd_course_record_count", "hd_course_record_count:",
            f".word {len(names)}", ".globl hd_course_record_names", "hd_course_record_names:"]
    strings = []
    for number, source in enumerate(sorted(names)):
        english = translations[source]
        if not english.strip() or len(english) >= 40:
            raise ValueError(f"Invalid course record translation for {source}")
        symbol = f"course_record_{number}"
        rows.append(f".word {symbol}_source, {symbol}_english")
        for tag, value in (("source", source.encode("cp932")), ("english", english.encode("ascii"))):
            strings.extend([f"{symbol}_{tag}:", ".byte " + ", ".join(map(str, value + b"\0"))])
    return rows + strings


def compile_ui(disc, start, compiler, standard_uv):
    index = entries(disc)
    layout = read_json(ROOT / "work/ui/ftx/new-game-profiles.json")
    translations = read_json(ROOT / "work/translation/en/new-game-profiles.en.json")
    stallion_layout = read_json(ROOT / "work/ui/ftx/stallion-detail.json")
    stallion_translations = read_json(ROOT / "work/translation/en/stallion-detail.en.json")
    stallion_members = {region[0] for region in stallion_layout.values()}
    auction_layouts = read_json(ROOT / "work/ui/ftx/auction-panels.json")
    auction_translations = read_json(ROOT / "work/translation/en/auction-panels.en.json")
    auction_members = {spec["member"] for spec in auction_layouts}
    office_layout = read_json(ROOT / "work/ui/ftx/office.json")
    office_translations = read_json(ROOT / "work/translation/en/office.en.json")
    records_menu = read_json(ROOT / "work/ui/ftx/records-menu.json")
    records_panels = read_json(ROOT / "work/ui/ftx/records-panels.json")
    records_translations = read_json(ROOT / "work/translation/en/records.en.json")
    course_records = read_json(ROOT / "work/translation/en/course-record-horses.en.json")
    horse_panels = read_json(ROOT / "work/ui/ftx/horse-card-panels.json")
    jockey_layouts = {}
    for catalog in ("editor", "report-cards"):
        atlas_layout = read_json(ROOT / f"work/ui/ftx/{catalog}.json")
        atlas_text = read_json(ROOT / f"work/translation/en/{catalog}.en.json")
        jockey_layouts.update({name: (spec, atlas_text) for name, spec in atlas_layout.items()
                               if name in JOCKEY_ATLASES or name == "248-03.png"})
    jockey_members = {spec["archive_member"] for spec, _ in jockey_layouts.values()}
    sprites = []
    members = {MEMBER, *PROFILE_HASHES, *CONFIRMATION_HASHES, *NAME_ENTRY_HASHES, *OWNER_FORM_HASHES,
               CALENDAR_MEMBER, *stallion_members, *jockey_members, *auction_members, office_layout["member"],
               *(spec["member"] for spec in records_panels)}
    for entry, data in extract(disc, [index[i] for i in sorted(members)]):
        if entry.index == MEMBER:
            sprites.extend(title_sprites(data))
        elif entry.index in CONFIRMATION_HASHES:
            sprites.extend(confirmation_sprites(data))
        if entry.index in NAME_ENTRY_HASHES or entry.index == CALENDAR_MEMBER:
            sprites.extend(registration_sprites(data, entry.index))
        if entry.index in OWNER_FORM_HASHES:
            sprites.extend(registration_form_sprite(data, entry.index))
        if entry.index in PROFILE_HASHES:
            sprites.extend(profile_sprites(data, entry.index, layout, translations))
        if entry.index in stallion_members:
            sprites.extend(stallion_sprites(data, entry.index, stallion_layout, stallion_translations))
        if entry.index in auction_members:
            sprites.extend(repainted_panel_sprites(data, entry.index, auction_layouts, auction_translations))
        if entry.index == office_layout["member"]:
            sprites.extend(office_sprites(data, office_layout, office_translations))
            for menu in records_menu:
                if menu["member"] == entry.index:
                    sprites.extend(office_sprites(data, menu, records_translations))
        if entry.index in stallion_members:
            sprites.extend(repainted_panel_sprites(data, entry.index, horse_panels, stallion_translations))
        if entry.index in jockey_members:
            sprites.extend(jockey_sprites(data, entry.index, jockey_layouts))
        sprites.extend(repainted_panel_sprites(data, entry.index, records_panels, records_translations))
    if len({(*item[:4], item[8] if len(item) > 8 else 8) for item in sprites}) != len(sprites):
        raise ValueError("Two HD sprites match the same stock draw")
    with tempfile.TemporaryDirectory(prefix="wp7-hd-ui-") as temp:
        folder = Path(temp)
        raster = bytearray()
        asm = [".section .rodata.hd", ".globl hd_sprite_count", "hd_sprite_count:",
               f".word {len(sprites)}", ".globl hd_sprites", "hd_sprites:"]
        offsets = {}
        for signature, y, width, height, first_width, first, second, palette, *region in sprites:
            x, log_width = region or (8, 9)
            addresses = []
            for data in (first, second, bytes(palette)):
                if not data:
                    addresses.append("0")
                    continue
                if data not in offsets:
                    offsets[data] = len(raster)
                    raster.extend(data)
                addresses.append(f"hd_rasters + {offsets[data]}")
            asm.extend([f".word {signature}", f".short {y}, {width}, {height}, {first_width}, {x}, {log_width}",
                        ".word " + ", ".join(addresses)])
        blob = folder / "rasters.bin"
        blob.write_bytes(raster)
        dialogue_blob = folder / "dialogue.bin"
        dialogue_blob.write_bytes(b"".join(dialogue_tiles()))
        asm.extend(person_records())
        asm.extend(stallion_name_records())
        asm.extend(course_record_names(disc, index, course_records))
        from reference_ui import dictionary_data
        asm.extend(dictionary_data(disc))
        advances, kerning = segoe_metrics()
        asm.extend([".balign 2", ".globl hd_dialogue_advances", "hd_dialogue_advances:",
                    ".short " + ", ".join(map(str, advances)),
                    ".globl hd_dialogue_kerning", "hd_dialogue_kerning:"])
        for offset in range(0, len(kerning), 95):
            asm.append(".byte " + ", ".join(map(str, kerning[offset:offset + 95])))
        asm.extend([".balign 64", ".globl hd_dialogue_tiles", "hd_dialogue_tiles:",
                    f'.incbin "{dialogue_blob.as_posix()}"',
                    ".globl hd_dialogue_tiles_end", "hd_dialogue_tiles_end:"])
        asm.extend([".balign 64", "hd_rasters:", f'.incbin "{blob.as_posix()}"'])
        data_source = folder / "sprites.s"
        data_source.write_text("\n".join(asm) + "\n", encoding="ascii")
        common = [str(compiler), "cc", "-target", "mipsel-freestanding-none", "-march=mips2",
                  "-mno-abicalls", "-fno-pic", "-ffreestanding", "-fno-builtin", "-fno-stack-protector", "-Os"]
        objects = []
        for i, source in enumerate((ROOT / "tools/hd_ui_draw.c", ROOT / "tools/hd_ui_bind.s", data_source)):
            obj = folder / f"part{i}.o"
            subprocess.run([*common, "-c", str(source), "-o", str(obj)], check=True)
            objects.append(str(obj))
        linker = folder / "hd.ld"
        linker.write_text(f"ENTRY(hd_draw)\nhd_standard_uv = {standard_uv:#x};\nSECTIONS {{ .hd {start:#x} : "
                          "{ *(.text.entry) *(.text .text.*) *(.rodata .rodata.*) } "
                          "/DISCARD/ : { *(.reginfo .MIPS.abiflags .pdr .comment .note*) } }\n", encoding="ascii")
        output = folder / "hd.elf"
        subprocess.run([str(compiler), "ld.lld", "-m", "elf32ltsmip", "-T", str(linker),
                        *objects, "-o", str(output)], check=True)
        program = output.read_bytes()
        entry, = struct.unpack_from("<I", program, 24)
        offset, = struct.unpack_from("<I", program, 32)
        row_size, count = struct.unpack_from("<HH", program, 46)
        sections = [struct.unpack_from("<10I", program, offset + i * row_size) for i in range(count)]
        for _, _, _, address, file_offset, size, *_ in sections:
            if address == start and entry == start and size >= len(raster):
                return program[file_offset:file_offset + size], dict(linked_symbols(program, sections))
        raise ValueError(f"HD section address mismatch, entry {entry:#x}, expected {start:#x}")
