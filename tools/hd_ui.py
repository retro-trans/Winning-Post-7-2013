"""Compile native 2x title-menu and secretary profile sprites for PPSSPP."""

from io import BytesIO
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

from archive import entries, extract
from atlas_type import plan
from console_font import FONT_PATH
from hd_dialogue import dialogue_tiles, race_paper_icons, segoe_metrics
from ftx_inventory import indexed_palette, indexed_png, texture_pages
from game_image import Disc, EBOOT, ROOT, default_iso
from horse_bios import GROUPS as BIO_GROUPS, biography_data
from texture_text import (
    CONFIRMATION_HASHES, NAME_ENTRY_HASHES, OWNER_FORM_HASHES, PROFILE_HASHES, panel_background, render_panel,
)
from title_menu import ATLAS, MEMBER, PAGE, TRANSLATIONS, palette_matcher


LOAD_BASE = 0x08804000
DRAW_CALL = 0x42161C
JOIN_CALL = 0x5C448
IME_CHOICE_EXIT = 0x17C54
CALENDAR_MEMBER = 254
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
DETAIL_FONT_SIZES = {"tab": 14, "radar": 18, "card": 15, "column": 15}
ROSTER_PAGES = {"215-00.png", "215-01.png", "248-01.png", "248-02.png", "248-03.png",
                "248-08.png", "305-03.png", "305-04.png", "305-05.png"}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def person_records():
    from name_tables import personnel

    translations = ROOT / "work/translation/en"
    secretaries = read_json(translations / "personnel-draft.en.json")
    stock = Disc(default_iso())
    index = entries(stock)
    staff = read_json(translations / "staff-display.en.json")
    staff_tables = {"HU_DBR": (264, 547, 32, 4), "HU_UBR": (390, 486, 40, 12), "HU_PE": (131, 613, 32, 4)}
    members = [224, 353, 360, 371, 383, 398, 406, 502, 506, 556] + [
        i for a, b, _, _ in staff_tables.values() for i in (a, b)]
    payloads = {entry.index: data for entry, data in extract(stock, [index[i] for i in members])}
    stock_secretaries = {row["id"]: row for row in personnel(payloads[406])}
    rows = {}
    for key, english in secretaries.items():
        if "/HU_SC2.WP7#" in key:
            source = stock_secretaries[int(key.rsplit("#", 1)[1])]
            rows[tuple(source[field].encode("cp932") for field in ("surname", "given_name"))] = (
                f"{english['given_name']} {english['surname']}")
    def names(member, stride, start):
        payload = payloads[member]
        if len(payload) % stride:
            raise ValueError(f"Unexpected staff record size for {member}")
        result = {}
        for offset in range(0, len(payload), stride):
            record = payload[offset:offset + stride]
            fields = tuple(record[i:i + 7].split(b"\0", 1)[0] for i in (start, start + 7))
            if fields[0]:
                key = int.from_bytes(record[:2], "little") if member in (131, 613) else offset // stride
                result[str(key)] = fields
        return result

    for table, (a, b, stride, start) in staff_tables.items():
        original = names(a, stride, start)
        if original != names(b, stride, start) or original.keys() != staff[table].keys():
            raise ValueError(f"Check the two {table} tables and the English roster")
        for key, fields in original.items():
            rows[fields] = staff[table][key]
    owners = read_json(translations / "owner-display.en.json")
    clubs = read_json(translations / "owner-clubs.en.json")
    for member in (360, 398):
        companies = {payloads[member][offset:offset + 13].split(b"\0", 1)[0].decode("cp932")
                     for offset in range(57, len(payloads[member]), 100) if payloads[member][offset]}
        if companies != clubs.keys():
            raise ValueError("Check the club names for both HU_ROW scenarios")
    first, second = names(398, 100, 30), names(360, 100, 30)
    if (first.keys() != second.keys() or len(first) != len(owners["HU_ROW"]) or
            {k for k in first if first[k] != second[k]} != owners["HU_ROW2"].keys()):
        raise ValueError("Unexpected scenario differences in owner rosters")
    for owner, fields in first.items():
        default = owners["HU_ROW"][int(owner)]
        for pair, target in ((fields, default), (second[owner], owners["HU_ROW2"].get(owner, default))):
            if rows.setdefault(pair, target) != target:
                raise ValueError(f"Conflicting display name for owner {owner}")
    jockeys = read_json(translations / "jockey-display.en.json")
    original = names(502, 32, 4)
    if original != names(556, 32, 4) or original.keys() != jockeys.keys():
        raise ValueError("Check the two HU_JT tables and the English roster")
    for key, target in jockeys.items():
        rows.setdefault(original[key], target)
    if names(506, 32, 4) != names(406, 32, 4):
        raise ValueError("Secretary name fields differ between scenarios")
    # HU_DOW includes firms and foreign names split between two cells.
    # Resolve the pair before deciding whether there is a given name.
    pool = read_json(translations / "owner-pool.en.json")
    original = names(371, 44, 16)
    if original != names(383, 44, 16) or original.keys() != pool.keys() or len(pool) != 2173:
        raise ValueError("Check both owner pools against the display catalog")
    for key, fields in original.items():
        target = pool[key]
        if not target or not target.isascii() or not target.isprintable() or len(target) >= 31:
            raise ValueError(f"Invalid owner display name at {key}")
        if rows.setdefault(fields, target) != target:
            raise ValueError(f"Conflicting owner pool spelling at {key}")
    records = [".balign 4", ".globl hd_person_name_count", "hd_person_name_count:", f".word {len(rows)}",
               ".globl hd_person_names", "hd_person_names:"]
    names = []
    for i, (fields, target) in enumerate(sorted(rows.items())):
        raw = b"".join(value.ljust(8, b"\0") for value in fields)
        if len(raw) != 16:
            raise ValueError("Personnel key exceeds its roster field")
        records.extend([".byte " + ", ".join(map(str, raw)), f".word hd_name_{i}"])
        names.extend([f"hd_name_{i}:", ".byte " + ", ".join(map(str, target.encode("ascii") + b"\0"))])
    # The two HR_LH display fields store a concatenated owner name instead
    # of a pair of IDs. Use the same spellings as their roster entries.
    for member in (224, 353):
        for i, pair in enumerate((first["1"], original["331"])):
            combined = payloads[member][18 + 32*i:32 + 32*i].split(b"\0", 1)[0]
            if combined != b"".join(pair):
                raise ValueError("Unexpected historical owner name")
            clubs[combined.decode("cp932")] = rows[pair]
    records.extend([".globl hd_clubs", "hd_clubs:"])
    for i, (source, english) in enumerate(clubs.items()):
        records.append(f".word club_{i}, club_en_{i}")
        names.extend([f"club_{i}:", ".byte " + ", ".join(map(str, source.encode("cp932") + b"\0")),
                      f"club_en_{i}: .asciz {json.dumps(english)}"])
    records.append(".word 0, 0")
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


def tactics_header_sprites(payload, compiler):
    folder = ROOT / "work/ui/ftx"
    spec = read_json(folder / "tactics-header.json")
    cells = read_json(folder / "race-and-versus.json")["407-00.png"]["labels"]
    terms = read_json(ROOT / "work/translation/en/race-and-versus.en.json")
    if [terms[cell["id"]] for cell in cells] != list(spec["labels"]):
        raise ValueError("Tactics lettering differs from the native header")
    with tempfile.TemporaryDirectory(prefix="wp7-tactics-") as temp:
        src, dst, exe = (Path(temp) / name for name in ("sheet.rgb", "header.bin", "pack.exe"))
        with Image.open(folder / spec["sheet"]) as sheet:
            if sheet.size != (1024, 1536):
                raise ValueError("Unexpected tactics sheet dimensions")
            layout = "".join(" ".join(map(str, a + b)) + "\n" for a, b in spec["labels"].values())
            src.write_bytes(sheet.convert("RGB").tobytes() + layout.encode("ascii"))
        subprocess.run([compiler, "cc", ROOT / "tools/pack_tactics.c", "-o", exe], check=True)
        subprocess.run([exe, src, dst], check=True)
        palette, left, right = struct.unpack("<1024s32768s32768s", dst.read_bytes())
    signature = fingerprint(payload, texture_pages(payload)[0])
    for y, width, pixels in ((0, 226, left), (18, 132, right)):
        yield (signature, y * 16 + 8, width, 18, width, pixels, b"", palette)


def farm_district_sprites(payload, compiler):
    folder = ROOT / "work/ui/ftx"
    spec = read_json(folder / "farm-districts.json")
    labels = spec["labels"]
    cells = read_json(folder / "farm-map.json")["573-00.png"]["labels"]
    names = read_json(ROOT / "work/translation/en/farm-map.en.json")
    if [names[c["id"]] for c in cells] != [row[0] for row in labels]:
        raise ValueError("English district sheet no longer matches the map")
    with tempfile.TemporaryDirectory(prefix="wp7-districts-") as temp:
        src, dst, exe = (Path(temp) / name for name in ("sheet.rgb", "map.bin", "pack.exe"))
        with Image.open(folder / spec["sheet"]) as sheet:
            if sheet.size != (1774, 887):
                raise ValueError("Unexpected district sheet dimensions")
            layout = [spec["map"][2:], *(row[1:4] for row in labels)]
            src.write_bytes(sheet.convert("RGB").tobytes() +
                            "".join(" ".join(map(str, row)) + "\n" for row in layout).encode())
        subprocess.run([compiler, "cc", ROOT / "tools/pack_farm_map.c", "-o", exe], check=True)
        subprocess.run([exe, src, dst], check=True)
        palette, left, right, *active = struct.unpack("<1024s262144s262144s" + "8192s"*11, dst.read_bytes())
    markers, background = texture_pages(payload)[:2]
    yield (fingerprint(payload, background), 8, 386, 218, 240, left, right, palette)
    for cell, label in zip(cells, active, strict=True):
        yield (fingerprint(payload, markers), cell["y"]*16+8, 38, 22, 60, label,
               b"", palette, cell["x"]*16+8, 7)


def title_sprites(payload):
    page = texture_pages(payload)[PAGE]
    palette = indexed_palette(payload, page)
    signature = fingerprint(payload, page)
    labels = read_json(ATLAS)["084-02.png"]["labels"]
    translations = read_json(TRANSLATIONS)
    rows = [translations[label["id"]] for label in labels]
    rows[5:5] = ["PlayStation BB Unit", "Game Previews"]
    font = ImageFont.truetype(str(FONT_PATH), 4 * 28)
    for text, y in zip(rows, range(0, 312, 26), strict=True):
        image = Image.new("RGBA", (312, 52))
        roster_atlas_text(image, text, font, "white", left_aligned=True, inset=10, stroke=2)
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
    plan("new-game-profiles", {"owner": {"labels": natural_labels}}, translations, FONT_PATH)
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
    signature = fingerprint(payload, page)
    font = ImageFont.truetype(str(FONT_PATH), 4 * 24)
    # The stock draw uses two adjacent 58-by-18 UV cells on the shared UI page.
    for label, y in zip(spec["labels"], (141, 159), strict=True):
        text = translations[label["id"]]
        image = Image.new("RGBA", (116, 36))
        roster_atlas_text(image, text, font, tuple(label["ink"]))
        yield (signature, y * 16 + 8, 58, 18, 58,
               indexed_image(image, palette, 512, 64), b"", palette_bytes(palette))


def registration_label(text, width, height, size):
    image = Image.new("RGBA", (2 * width, 2 * height))
    roster_atlas_text(image, text, ImageFont.truetype(str(FONT_PATH), 4 * size), (48, 39, 20, 255))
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
        if member == 33 and page_index == 0:
            # Adjacent name cells share a continuous writing surface. The
            # game draws the caret separately at its own one-pixel UV.
            ink = Image.new("L", (32, 64))
            ink.paste(1, (0, 0, 30, 30))
            ink.paste(2, (0, 2, 30, 28))
            paper = bytes((0,0,0,0, 113,112,63,255, 197,196,167,255)).ljust(1024, b"\0")
            yield (signature, 8, 15, 15, 15, ink.tobytes(), b"", paper, 79 * 16 + 8, 5)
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
        ink = Image.new("L", (2 * width, 2 * height))
        roster_atlas_text(ink, translations[label], fonts[style], 255)
        stride = 1 << (ink.width - 1).bit_length()
        raster = Image.new("L", (stride, 64))
        raster.paste(ink)
        yield (fingerprint(payload, pages[page]), y * 16 + 8, width, height, width, raster.tobytes(),
               b"", palette, x * 16 + 8, stride.bit_length() - 1)


def roster_atlas_text(image, text, font, color, *, left_aligned=False, inset=5, stroke=0,
                      min_scale=.85, outline=(8, 8, 8, 224)):
    # Measure in the same supersampled coordinates used to draw. Centre the
    # visible ink horizontally, but use font metrics for the shared baseline.
    ascent, descent = font.getmetrics()
    baseline = (4 * image.height + ascent - descent) // 2
    left, top, right, bottom = font.getbbox(text, anchor="ls", stroke_width=4 * stroke)
    if baseline + top < 0 or baseline + bottom > 4 * image.height or right <= left:
        raise ValueError(f"Vertical overflow or empty label {text!r} in {image.size}")
    mask = Image.new("L", (right - left, 4 * image.height))
    draw = ImageDraw.Draw(mask)
    draw.text((-left, baseline), text, font=font, fill=255, anchor="ls", stroke_width=4 * stroke)
    x0, _, x1, _ = mask.getbbox()
    available = image.width - (inset + 1 if left_aligned else 2)
    width = min(available, round((x1 - x0) / 4))
    if width * 4 < (x1 - x0) * min_scale:
        raise ValueError(f"Label {text!r} too wide for {image.size}")
    x = inset if left_aligned else (image.width - width) // 2
    def paint(fill):
        tile = mask.crop((x0, 0, x1, mask.height)).resize((width, image.height), Image.Resampling.LANCZOS)
        image.paste(fill, (x, 0, x + width, image.height), tile)
    if stroke:
        paint(outline)
        draw.rectangle((0, 0, *mask.size), fill=0)
        draw.text((-left, baseline), text, font=font, fill=255, anchor="ls")
    paint(color)


def betting_sprites(payload, member):
    """Typeset the paper slips at 2x while keeping the game's mark positions."""
    pages = texture_pages(payload)
    layouts = read_json(ROOT / "work/ui/ftx/entry-and-betting.json")
    text = read_json(ROOT / "work/translation/en/entry-and-betting.en.json")

    def label(canvas, box, value, size, color, *, left=False, vertical=False):
        x, y, w, h = box
        tile = Image.new("L", (2*h, 2*w) if vertical else (2*w, 2*h))
        font = ImageFont.truetype(str(FONT_PATH), 4 * size)
        padded = Image.new("L", (tile.width, tile.height + 10))
        roster_atlas_text(padded, value, font, 255, left_aligned=left, inset=2, min_scale=.75)
        _, top, _, bottom = padded.point(lambda p: 255 if p > 24 else 0).getbbox()
        offset = max(0, min(5, top, padded.height - tile.height))
        offset = max(offset, bottom - tile.height)
        if top < offset:
            raise ValueError(f"Betting text too tall: {value}")
        tile = padded.crop((0, offset, tile.width, tile.height + offset))
        if vertical:
            tile = tile.transpose(Image.Transpose.ROTATE_270)
        canvas.paste(color, (2*x, 2*y, 2*(x+w), 2*(y+h)), tile)

    def encode(canvas, page, u=0, v=0):
        # Preserve the translucent outside edges in the slip's own CLUT.
        w, h = canvas.width // 2, canvas.height // 2
        first = min(240, w)
        stride = 1 << (2*first - 1).bit_length()
        rows = max(64, 1 << (2*h - 1).bit_length())
        indexed = canvas.quantize(256, Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
        palette = bytes(indexed.getpalette("RGBA")).ljust(1024, b"\0")
        def part(x, pitch):
            return indexed.crop((x, 0, x + pitch, rows)).tobytes()
        tail = part(first*2, max(128, 1 << (2*(w-first)-1).bit_length())) if w > first else b""
        return (fingerprint(payload, pages[page]), v*16+8, w, h, first, part(0, stride), tail,
                palette, u*16+8, stride.bit_length()-1)

    def surface(i, w, h):
        atlas = Image.open(BytesIO(indexed_png(payload, pages[i]))).convert("RGBA")
        return atlas.crop((0, 0, w, h)).resize((2*w, 2*h), Image.Resampling.NEAREST)

    if member == 477:
        odds = read_json(ROOT / "work/translation/en/racing-menus.en.json")
        for i in range(3):
            tile = Image.new("RGBA", (60, 40), (32, 45, 9, 0))
            label(tile, (0, 0, 30, 20), odds[f"odds.{i}"], 19, (32, 45, 9, 255))
            yield encode(tile, 2, i*30)
        return

    board = surface(0, 480, 248)
    for c in layouts["463-00.png"]["labels"]:
        x, y, w, h = (c[key] for key in ("x", "y", "width", "height"))
        kind = c["category"]
        # Restore the stripe behind each caption, including the full area
        # formerly occupied by the long names in the four count columns.
        sample = 152 if kind == "bet-title" else c["sample_x"]
        stripe = board.crop((2*sample, 2*y, 2*sample+1, 2*(y+h)))
        board.paste(stripe.resize((2*w, 2*h), Image.Resampling.NEAREST), (2*x, 2*y))
        color, size = (35, 33, 16, 255), 20
        if kind == "bet-title":
            color, size = (255, 255, 240, 255), 26
        elif kind == "bet-header":
            color, size = (255, 242, 182, 255), 20
        elif kind == "bet-type":
            w, size = 44, 18
        label(board, (x, y, w, h), text[c["id"]], size, color, left=kind != "bet-mode")
    yield encode(board, 0)
    for i, c in enumerate(layouts["463-09.png"]["labels"]):
        tile = Image.new("RGBA", (132, 36), (35, 33, 16, 0))
        label(tile, (0, 0, 66, 18), text[c["id"]], 20, (35, 33, 16, 255))
        yield encode(tile, 9, 0, 18*i)

    positions = read_json(ROOT / "work/ui/ftx/bet-marks.json")
    for page in range(2, 7):
        slip = surface(page, 368, 124)
        theme = {2: "#173a2c", 3: "#302f53", 4: "#302f53", 5: "#641d2d", 6: "#641d2d"}[page]
        for c in layouts[f"463-{page:02}.png"]["labels"]:
            x, y, w, h = (c[key] for key in ("x", "y", "width", "height"))
            kind = c["category"]
            value = text[c["id"]]
            bg = slip.getpixel((2*c["sample_x"], 2*c["sample_y"]))
            ink, size = theme, 16
            if kind == "card-title":
                w, size = (93 if page in (2, 5, 6) else w), 22
            if kind == "card-types":
                if page in (2, 5, 6):
                    x, w = 102, 252
                size = 17
            if kind == "card-band":
                bg, ink = theme, "white"
            if kind == "card-box":
                size = 14
            if kind == "card-instructions":
                ink, bg = "#17221b", "#ece8d3"
            slip.paste(bg, (2*x, 2*y, 2*(x+w), 2*(y+h)))
            label(slip, (x, y, w, h), value, size, ink, vertical=c.get("vertical", False),
                  left=kind in ("card-title", "card-instructions"))

        # Source centers are in half-pixels. The game's pencil and red
        # overlays stay separate from the stock printed selection boxes.
        for x, y, count, start in positions[str(page)]:
            for i in range(count):
                value = str(start + i) if start else ("30", "20", "10", "5", "4", "3", "2", "1")[i]
                cx = x + 20*(i % 4 if not start else i)
                cy = y + (40 if not start and i >= 4 else 0)
                slot = Image.new("RGBA", (18, 22), "#f4efd9")
                label(slot, (0, 0, 9, 11), value, 16, "#56340e")
                slip.paste(slot, (cx - 9, cy - 11))
        if page == 5:
            # The printed Box reference table is fixed for two to ten picks.
            for n in range(2, 11):
                pairs = n*(n-1)//2
                triples = pairs*(n-2)//3
                for j, count in enumerate((pairs, pairs*2, triples, triples*6)):
                    if count:
                        x, y = 55 + (n-2)*21, 81 + j*9
                        slip.paste("#e4ddc7", (2*x, 2*y, 2*(x+19), 2*(y+7)))
                        label(slip, (x, y, 19, 7), str(count), 14, theme)
        yield encode(slip, page)


def race_board_sprites(payload, member):
    """Use the native paddock and finish draw rectangles, including margins."""
    catalog = "horse-management" if member == 453 else "race-summary"
    text = read_json(ROOT / f"work/translation/en/{catalog}.en.json")
    ink = [42, 52, 12, 255]
    if member == 453:
        panels = [dict(member=453, page=0, rect=[0, 0, 480, 64], ink=ink,
                       labels=[["paddock.jockey", 77, 36, 51, 17, 350, 18],
                               ["paddock.weight", 174, 36, 52, 17, 350, 18],
                               ["paddock.win_odds", 248, 36, 65, 17, 350, 18]])]
    else:
        panels = [dict(member=339, page=3, rect=[0, 0, 392, 224], ink=ink, left_aligned=True,
                       labels=[["result.winner", 11, 161, 56, 18, 111, 18],
                               ["result.stable", 11, 181, 56, 17, 86, 18],
                               ["result.owner", 11, 199, 56, 17, 86, 18],
                               ["result.sire", 211, 181, 36, 17, 274, 18],
                               ["result.dam", 211, 199, 36, 17, 274, 18]])]
        for x, y, w in ((0, 0, 18), (18, 0, 18), (36, 0, 30), (0, 19, 30),
                        (31, 19, 18), (49, 19, 30), (0, 38, 43), (45, 38, 18)):
            panels.append(dict(member=339, page=2, rect=[x, y, w, 19], ink=ink, transparent=True,
                               labels=[[f"finish.339-02.{x}.{y}", 0, 0, w, 19, 0, 16]]))
    yield from repainted_panel_sprites(payload, member, panels, text)


def jockey_race_board():
    cells = read_json(ROOT / "work/ui/ftx/race-summary.json")["467-00.png"]["labels"]
    # Each half has a trailing space for the game's live win markers.
    columns = {14: (11, 99), 113: (110, 53), 189: (186, 99), 288: (285, 53)}
    labels = [[c["id"], columns[c["x"]][0], c["y"], columns[c["x"]][1],
               c["height"], c["sample_x"], 17 if c["id"] == "calendar.arc" else 18] for c in cells]
    return dict(member=467, page=0, rect=[0, 0, 360, 220], left_aligned=True,
                ink=[40, 50, 10, 255], labels=labels,
                clean_columns=[(10, 164, 167), (185, 339, 343)],
                inks={row[0]: [38, 30, 20, 255] for row in labels if row[0].startswith("venue.")})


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
        # Clear the gaps between rows too. The original type extends
        # beyond some cells on panels with a fractional row pitch.
        for left, right, sample in spec.get("clean_columns", ()):
            strip = panel.crop((sample, 0, sample + 1, height))
            panel.paste(strip.resize((right - left, height), Image.Resampling.NEAREST), (left, 0))
        if spec.get("legend"):
            # Keep the status square. Its stock CLUT lacks opaque type
            # and intermediate coverage levels for the antialiased edges.
            icon = panel.crop((0, 0, spec["labels"][0][1], height))
            colors = {(r, g, b, (a + 1) // 2) for r, g, b, a in icon.getdata() if a}
            ramp = [(*spec["ink"][:3], a) for a in range(1, 129)]
            palette = bytes(4) + b"".join(map(bytes, sorted(colors) + ramp))
            if len(palette) > 1024:
                raise ValueError("Sire tree legend exceeds the PSP palette")
            palette = palette.ljust(1024, b"\0")
        for rect, sample in spec.get("clear", ()):
            panel.paste(panel.getpixel(sample), rect)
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
            if spec.get("horizontal_gradient"):
                background = panel.crop((left, top, left + w, top + 1))
            if spec.get("vertical"):
                background = background.crop((0, 0, 1, 1))
            label = background.resize((2 * w, 2 * h), Image.Resampling.NEAREST)
            if spec.get("vertical"):
                label = label.transpose(Image.Transpose.ROTATE_270)
            ink = spec.get("inks", {}).get(identifier, spec["ink"])
            roster_atlas_text(label, translations[identifier], font, tuple(ink),
                              left_aligned=spec.get("left_aligned", False),
                              stroke=spec.get("stroke", 0), outline=spec.get("outline", (8, 8, 8, 224)))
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
            # hd_draw binds the second piece with a minimum 128-byte stride.
            tail_stride = max(128, 1 << (2 * remainder - 1).bit_length())
            tail = indexed_image(canvas.crop((2 * first, 0, 2 * width, 2 * height)), palette,
                                 tail_stride, texture_height)
        yield (fingerprint(payload, page), y * 16 + 8, width, height, first, raster, tail,
               palette_bytes(palette), x * 16 + 8, stride.bit_length() - 1)


def versus_sprites(payload, member):
    layouts = read_json(ROOT / "work/ui/ftx/race-and-versus.json")
    text = read_json(ROOT / "work/translation/en/race-and-versus.en.json")
    if member == 433:
        # Keep the native 48 boxes and the title bar gradient.
        key = "versus-password.433-07.132.5"
        password = dict(member=433, page=7, rect=[0, 0, 384, 68],
                        ink=[255, 255, 242, 255], stroke=1, horizontal_gradient=True,
                        labels=[(key, 131, 4, 120, 16, 130, 21)])
        yield from repainted_panel_sprites(payload, member, [password], text)
    number = 5 if member == 433 else 0
    cells = layouts[f"{member}-{number:02}.png"]["labels"]
    # The game draws the 360px entry header as one piece. Keep PEAK
    # and the tinted background, replacing only the five text regions.
    labels = [[c["id"], c["x"], 1, c["width"], 22, c["sample_x"], 24]
              for c in cells if c["category"] == "versus-head"]
    panel = dict(member=member, page=number, rect=[0, 0, 360, 24],
                 ink=[36, 47, 6, 255], labels=labels, stroke=1, outline=(227, 232, 169, 255))
    yield from repainted_panel_sprites(payload, member, [panel], text)
    # Live draws use 95x20 cells even for short headings. Align labels
    # with the Series list, race, conditions and points columns below.
    page = texture_pages(payload)[number]
    palette = indexed_palette(payload, page)
    signature = fingerprint(payload, page)
    font = ImageFont.truetype(str(FONT_PATH), 4 * 24)
    for cell in cells:
        if cell["category"] != "versus-menu":
            continue
        x = (cell["x"] // 95) * 95
        y = cell["y"] - 1
        inset = {60: 5, 80: 3, 100: 15, 120: 18}.get(y, 0) if x == 190 else 0
        mask = Image.new("L", (190, 40))
        roster_atlas_text(mask, text[cell["id"]], font, 255, left_aligned=bool(inset), inset=inset)
        image = Image.new("RGBA", mask.size, (46, 60, 10, 0))
        image.putalpha(mask)
        yield (signature, y * 16 + 8, 95, 20, 95, indexed_image(image, palette, 256, 64),
               b"", palette_bytes(palette), x * 16 + 8, 8)


def meet_sprites(payload, member):
    pages = texture_pages(payload)
    grid = read_json(ROOT / "work/translation/en/meet-grid.en.json")
    green = (46, 57, 11)

    def tile(page, x, y, w, label, color=green, size=17, h=15):
        stride = 1 << (2 * w - 1).bit_length()
        raster = Image.new("L", (stride, 64))
        # The selection arrow covers the last twelve pixels of Class.
        mask = Image.new("L", (42 if page == 0 and x == 79 else 2 * w, 2 * h))
        font = ImageFont.truetype(str(FONT_PATH), 4 * size)
        roster_atlas_text(mask, label, font, 255, min_scale=.72)
        raster.paste(mask)
        ramp = b"".join(bytes((*color, alpha)) for alpha in range(256))
        return (fingerprint(payload, pages[page]), y * 16 + 8, w, h, w, raster.tobytes(),
                b"", ramp, x * 16 + 8, stride.bit_length() - 1)

    if member == 12:
        memo = read_json(ROOT / "work/translation/en/horse-management.en.json")
        yield tile(0, 0, 275, 50, memo["memo.assigned_stable"], size=17, h=18)
        return
    for x, w, key in ((54, 25, "age"), (79, 35, "class"), (114, 25, "region")):
        for i, label in enumerate(grid[key]):
            yield tile(0, x, 15 * i, w, label, size=15 if key == "region" else 16)
    # The surface, hundreds of metres and optional female-only marker
    # overlap on the stock sheet. Keep the ink within each centre span.
    for i, label in enumerate([*range(10, 29), *range(30, 35), 36, 40, *grid["surface"]]):
        color = (116, 25, 21) if i == 28 else (25, 23, 15)
        yield tile(0, i // 10 * 18, i % 10 * 15, 18, str(label), color)
    n = 0
    for month, weeks in zip(grid["months"], (4,4,5,4,5,4,4,5,4,5,4,4), strict=True):
        for week in range(1, weeks + 1):
            yield tile(1, n // 10 * 53, n % 10 * 15, 53, f"{month} W{week}")
            n += 1
    for i, label in enumerate(grid["heading"]):
        yield tile(1, 265, 45 + i * 15, 25 if i < 5 else 35, label, size=16)
    for i in range(2, 9):
        yield tile(0, 114, i * 15, 26, grid["region"][i], size=15)
    yield tile(0, 114, 0, 36, grid["region"][0], size=16)
    yield tile(1, 265, 105, 24, grid["heading"][4], size=16)
    yield tile(1, 265, 120, 36, grid["heading"][5], size=16)
    for i, label in enumerate(grid["tabs"]):
        yield tile(1, 291, 45 + i * 14, 30, label, size=15, h=14)
    fields = [(208, 106 + 15 * i, 35) for i in range(3)]
    fields += [(243,111,25), (268,111,25), (243,126,25), (243,141,25),
               (276,141,25), (251,96,46)]
    fields += [(301, 76 + 15 * i, 14) for i in range(5)]
    for (x, y, w), label in zip(fields, grid["card"], strict=True):
        yield tile(2, x, y, w, label, size=14 if w == 14 else 15)

    # Meeting names are separate sprites. The 12 month headings span
    # 13 meeting cells and the two sets of dividers do not line up.
    black = (28, 26, 20)
    for row, labels in enumerate(grid["meetRows"]):
        for col, label in enumerate(labels):
            if label:
                yield tile(2, 51 + 25 * col, 76 + row * 10, 25, label, black, 13, 10)
    for col, labels in enumerate(grid["splitRows"]):
        for row, label in enumerate(labels):
            yield tile(2, 320 + 27 * col, 76 + row * 10, 25, label, black, 12, 10)
    for i in range(13):
        yield tile(2, 176 + 25 * (i % 5), 76 + i // 5 * 10, 25, f"Int {i+1}", black, 13, 10)
    borders = (6, 34, 61, 95, 122, 156, 184, 211, 245, 272, 309, 336, 364)
    labels = [(month, left + 1, 5, right - left - 1, 10, 20, 13)
              for month, left, right in zip(grid["months"], borders[:-1], borders[1:], strict=True)]
    strip = dict(page=2, member=member, rect=[0, 0, 371, 76],
                 labels=labels, ink=[248, 250, 220, 255])
    yield from repainted_panel_sprites(payload, member, [strip], {m: m for m in grid["months"]})


def management_sprites(payload, member):
    catalog, key = ("horse-management", "012-00.png") if member == 12 else ("management-reports", "218-01.png")
    data = read_json(ROOT / f"work/ui/ftx/{catalog}.json")[key]
    english = read_json(ROOT / f"work/translation/en/{catalog}.en.json")
    areas = [(0, 218, 208), (234, 148, 41)] if member == 12 else [(0, 392, 228)]
    for y, width, height in areas:
        spec = dict(member=member, page=data["page"], rect=[0, y, width, height],
                    ink=[46, 57, 11, 255], left_aligned=True, labels=[])
        if member == 12 and not y:
            # Clear the complete printed strips, including the old shadow
            # between rows. The plate has a single ink-free background here.
            spec["clear"] = [((left, top, right, bottom), (60, 77))
                             for left, right in ((3, 44), (110, 151))
                             for top, bottom in ((4, 20), (25, 86), (92, 108), (113, 204))]
        for item in data["labels"]:
            if not y <= item["y"] < y + height:
                continue
            left, top, w, h = (item[k] for k in ("x", "y", "width", "height"))
            sample = left if member == 12 and not y else item["sample_x"]
            spec["labels"].append([item["id"], left, top - y, w, h, sample,
                                   15 if member == 12 else 17])
        yield from repainted_panel_sprites(payload, member, [spec], english)


def horse_detail_sprites(payload, member):
    green = (46, 60, 10, 255)
    if member == 277:
        layouts = [dict(member=277, page=0, rect=(0, 0, 334, 110), ink=(34, 29, 15, 255),
                        left_aligned=True, labels=[("cost", 148, 87, 128, 19, 285, 18)])]
        text = {"cost": "Cost"}
    elif member == 248:
        text = {"rapport": "Rapport", "title": "Wins by distance", "turf": "Turf", "dirt": "Dirt"}
        distances = ["≤1200m", "≤1600m", "≤2000m", "≤2400m", "2500m+"]
        text.update({d: d for d in distances})
        layouts = [
            dict(member=248, page=8, rect=(178, 100, 74, 22), ink=green, left_aligned=True,
                 clear=[((2, 2, 71, 20), (4, 4))], labels=[("rapport", 4, 2, 43, 18, 6, 16)]),
            dict(member=248, page=4, rect=(47, 60, 113, 100), ink=(35, 35, 24, 255),
                 left_aligned=True, clear=[((2, 25, 111, 98), (102, 26))],
                 labels=[("title", 2, 1, 108, 12, 102, 16), ("turf", 17, 13, 18, 12, 34, 15),
                         ("dirt", 47, 13, 48, 12, 94, 15)] +
                        [(d, 2, 26 + 14*i, 41, 14, 102, 16) for i, d in enumerate(distances)])]
    else:
        return
    yield from repainted_panel_sprites(payload, member, layouts, text)


def entry_advance_sprites(payload, member):
    """Native draw rectangles for the weekly entry grid and Auto Advance."""
    folder = ROOT / "work/translation/en"
    green = (46, 60, 10, 255)
    dark = (34, 29, 15, 255)
    panels = []

    def panel(page, rect, labels, ink=green, left=True, **kwargs):
        panels.append(dict(member=member, page=page, rect=rect, labels=labels,
                           ink=ink, left_aligned=left, **kwargs))

    def cells(items, size, origin=0):
        return [(i["id"], i["x"], i["y"] - origin, i["width"], i["height"],
                 i["sample_x"], size) for i in items]

    def mask(x, y, w, h, label, size, left=False):
        stride = 1 << (2 * w - 1).bit_length()
        raster = Image.new("L", (stride, 64))
        tile = Image.new("L", (2 * w, 2 * h))
        font = ImageFont.truetype(str(FONT_PATH), 4 * size)
        roster_atlas_text(tile, label, font, 255, min_scale=.72, left_aligned=left, inset=2)
        raster.paste(tile)
        ramp = b"".join(bytes((*dark[:3], a)) for a in range(256))
        return (signature, y * 16 + 8, w, h, w, raster.tobytes(), b"", ramp,
                x * 16 + 8, stride.bit_length() - 1)

    if member == 163:
        text = read_json(folder / "list-headers.en.json")
        layout = read_json(ROOT / "work/ui/ftx/list-headers.json")
        panel(1, (0, 0, 390, 235), cells(layout["163-01.png"]["labels"], 17))
    elif member == 564:
        text = read_json(folder / "entry-and-betting.en.json")
        for y in (0, 22, 44):
            panel(0, (0, y, 38, 22), [(f"status.564-00.3.{y+5}", 3, 5, 32, 13, 33, 17)],
                  dark, False)
    elif member == 3:
        signature = fingerprint(payload, texture_pages(payload)[0])
        text = {"weeks": "wk"}
        panel(0, (0, 0, 182, 108), [("weeks", 117, 54, 28, 27, 150, 25)], left=False)
        for i, digit in enumerate("1234567890"):
            yield mask(182 + 30 * (i % 4), 32 * (i // 4), 30, 32, digit, 46)
    elif member == 483:
        signature = fingerprint(payload, texture_pages(payload)[0])
        layout = read_json(ROOT / "work/ui/ftx/auto-advance.json")
        text = read_json(folder / "auto-advance.en.json")
        main = layout["483-00.png"]["labels"]
        rows = [i for i in main if i["x"] in (58, 107) and 43 <= i["y"] < 150]
        panel(0, (0, 0, 263, 224), cells(main[:5] + rows, 17),
              inks={i["id"]: dark for i in rows})
        for i, cell in enumerate(main[5:9]):
            yield mask(0, 224 + 18 * i, 72, 18, text[cell["id"]], 19)
        for i in range(7):
            date, event = rows[2*i:2*i+2]
            yield mask(263, 14 * i, 52, 14, text[date["id"]], 17, True)
            if i == 6:
                yield mask(263, 224, 30, 15, text[event["id"]], 17, True)
            else:
                yield mask(72, 224 + 15 * i, 190, 15, text[event["id"]], 17, True)
        popup = layout["483-01.png"]["labels"]
        panel(1, (0, 0, 320, 175), cells(popup[:1], 21) + cells(popup[1:4], 17))
        panel(1, (0, 175, 178, 107), cells(popup[4:5], 21, 175) + cells(popup[5:7], 17, 175))
        for cell in popup[7:]:
            # Continue uses every interior column. Clear its old ink from
            # the green button face before sampling the background stripe.
            clear = [((3, 7, 36, 15), (15, 6))] if cell["id"] == "auto.continue" else []
            panel(1, (cell["x"] - 3, cell["y"] - 3, 40, 20),
                  [(cell["id"], 3, 4, 33, 12, 35, 15)], dark, False, clear=clear)
    else:
        return
    yield from repainted_panel_sprites(payload, member, panels, text)


def settings_sprites(payload):
    # Captured native UVs. The header and stripe backgrounds are drawn
    # together, while buttons and toggle values are individually tinted.
    text = read_json(ROOT / "work/translation/en/settings.en.json")
    pages = texture_pages(payload)
    atlas = Image.open(BytesIO(indexed_png(payload, pages[0]))).convert("RGBA")
    palette = indexed_palette(payload, pages[0])
    light, dark = (252, 247, 224, 255), (45, 54, 14, 255)
    for y, height in ((0, 204), (204, 60)):
        panel = atlas.crop((0, y, 294, y + height))
        canvas = panel.resize((588, 2 * height), Image.Resampling.NEAREST)

        def strip(top, bottom, left, right, sample):
            bg = panel.crop((sample, top, sample + 1, bottom))
            area = 2 * (right - left), 2 * (bottom - top)
            canvas.paste(bg.resize(area, Image.Resampling.NEAREST), (left * 2, top * 2))

        def caption(key, left, top, width, color, center=False):
            box = (left, top, left + width, top + 24)
            tile = canvas.crop(box)
            roster_atlas_text(tile, text["settings." + key], font, color, left_aligned=not center)
            canvas.paste(tile, box)

        font = ImageFont.truetype(str(FONT_PATH), 18 * 4)
        if y == 0:
            strip(4, 18, 5, 278, 281)
            caption("watch", 10, 10, 184, light)
            for k, center in zip(("g1", "g23", "open", "class", "maiden", "debut"),
                                 (234, 292, 348, 404, 460, 516)):
                caption(k, center - 28, 10, 56, light, True)
            strip(108, 123, 6, 80, 120)
            strip(123, 199, 16, 101, 143)
            caption("display", 10, 218, 140, light)
            keys = ("monthly", "race_results", "racing_news", "tutorial", "horse_names", "message")
            positions = (123, 136, 148, 161, 173, 185)
        else:
            strip(4, 17, 6, 80, 120)
            strip(17, 60, 16, 101, 143)
            caption("sound", 10, 8, 140, light)
            keys = ("music", "sfx", "commentary")
            positions = (18, 30, 42)
        for key, top in zip(keys, positions, strict=True):
            caption(key, 32, 2 * top, 170, dark)
        first = indexed_image(canvas.crop((0, 0, 480, canvas.height)), palette, 512, 512 if not y else 128)
        tail = indexed_image(canvas.crop((480, 0, 588, canvas.height)), palette, 128, 512 if not y else 128)
        yield (fingerprint(payload, pages[0]), y * 16 + 8, 294, height, 240,
               first, tail, palette_bytes(palette), 8, 9)

    def label_sprite(page, x, y, w, h, cells, size=18):
        stride = 1 << (2 * w - 1).bit_length()
        coverage = Image.new("L", (stride, max(64, 1 << (2 * h - 1).bit_length())))
        font = ImageFont.truetype(str(FONT_PATH), 4 * size)
        for key, left, top, width, height in cells:
            tile = Image.new("L", (width, height))
            roster_atlas_text(tile, text["settings." + key], font, 255)
            coverage.paste(tile, (left, top))
        ramp = b"".join(bytes((*dark[:3], alpha)) for alpha in range(256))
        return (fingerprint(payload, pages[page]), y * 16 + 8, w, h, w, coverage.tobytes(),
                b"", ramp, x * 16 + 8, stride.bit_length() - 1)

    rows = (("race_horses", "runners"), ("jra", "owned"), (None, "club"),
            (None, "other"), ("nar", "owned"), ("overseas", "owned"))
    cells = [(key, col * 60, row * 25, 60 + col * 30, 24)
             for row, pair in enumerate(rows) for col, key in enumerate(pair) if key]
    cells.append(("post_parade", 0, 150, 150, 24))
    yield label_sprite(1, 0, 0, 75, 90, cells)
    for i, key in enumerate(("display", "sound", "screen", "done")):
        yield label_sprite(0, 0, 270 + i * 19, 71, 19, [(key, 0, 0, 142, 38)], 19)
    for y, left, right in ((270, "show", "hide"), (282, "kana", "latin"),
                           (296, "normal", "fast"), (308, "stereo", "mono")):
        for x, key in ((72, left), (119, right)):
            yield label_sprite(0, x, y, 45, 12, [(key, 0, 0, 90, 24)])
    yield label_sprite(0, 165, 270, 42, 12, [("wait", 0, 0, 84, 24)])
    for x, key in ((203, "large"), (217, "small")):
        yield label_sprite(0, x, 283, 12, 12, [(key, 0, 0, 24, 24)])


def equipment_sprites(payload, member):
    group, width, height, stops = {
        392: ("silks", 73, 17, (76, 130, 205, 270, 345)),
        606: ("tack", 94, 18, (54, 90, 190, 285, 360)),
    }[member]
    layout = read_json(ROOT / f"work/ui/ftx/{group}.json")
    cells = layout[f"{member}-00.png"]["labels"]
    text = read_json(ROOT / f"work/translation/en/{group}.en.json")
    # The four swatches are separate 15x18 sprites. Clip each caption
    # before the swatch even when the current pattern hides it.
    captions = [c for c in cells if c.get("category") == group + "-legend"]
    for c, stop in zip(captions, stops, strict=True):
        if c["x"] + c["text_width"] > stop - 1:
            raise ValueError(f"Equipment caption overlaps a swatch: {c['id']}")
    panels = [dict(member=member, page=0, rect=[0, 0, 380, 25], ink=[50, 48, 28, 255],
                   left_aligned=True,
                   labels=[[c["id"], c["x"], c["y"], c["text_width"], c["height"], c["sample_x"], 18]
                           for c in captions])]
    for cell in cells:
        if cell.get("category") == group + "-menu":
            panels.append(dict(member=member, page=0, rect=[cell["x"] - 2, cell["y"], width, height],
                               transparent=True, ink=cell["ink"], left_aligned=True,
                               labels=[[cell["id"], 2, 0, width - 5, height, 0, 19]]))
    if member == 606:
        for identifier, x, y, w, h in (("tack.no_tack", 94, 25, 26, 30),
                                        ("tack.no_trim", 224, 55, 15, 18)):
            panels.append(dict(member=member, page=0, rect=[x, y, w, h],
                               ink=[48, 44, 32, 255], vertical=False,
                               labels=[[identifier, 1, 1, w - 2, h - 2, 1, 16]]))
        for cell in layout["606-01.png"]["labels"]:
            if cell.get("category") == "tack-title":
                w, h = cell["width"], cell["height"]
                panels.append(dict(member=member, page=1, rect=[cell["x"], cell["y"], w, h],
                                   transparent=True, ink=cell["ink"], left_aligned=True,
                                   labels=[[cell["id"], 0, 0, w, h, 0, 21]]))
    yield from repainted_panel_sprites(payload, member, panels, text)


def newspaper_sprites(payload):
    labels = read_json(ROOT / "work/ui/ftx/report-cards.json")["201-01.png"]["labels"]
    text = read_json(ROOT / "work/translation/en/report-cards.en.json")
    masthead = dict(member=201, page=1, rect=[0, 0, 400, 56], ink=[16, 56, 87, 255],
                    stroke=1, outline=(235, 244, 246, 255),
                    labels=[[c["id"], c["x"], c["y"], c["width"], max(c["height"], 9),
                             c["sample_x"], 40 if c["category"] == "masthead" else 10] for c in labels])
    yield from repainted_panel_sprites(payload, 201, [masthead], text)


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
        margin = 0 if left else 8
        text = Image.new("L", (label.width - 2 * margin, label.height))
        roster_atlas_text(text, translations[identifier], font, 255)
        coverage.paste(text, (margin, 0))
        label.putalpha(coverage)
        canvas.paste(label, (2 * left, 0))
        yield (signature, y * 16 + 8, width, height, width,
               indexed_image(canvas, palette, stride, 64), b"", palette_bytes(palette), source_x * 16 + 8,
               stride.bit_length() - 1)


def placing_sprites(payload):
    """Retain the four finish markers and their native 15-pixel hit boxes."""
    page = texture_pages(payload)[0]
    signature = fingerprint(payload, page)
    palette = indexed_palette(payload, page)
    for style in range(4):
        for number in range(1, 19):
            x = (number - 1) % 9 * 15
            y = style * 30 + (number - 1) // 9 * 15
            marker = Image.new("RGBA", (120, 120))
            draw = ImageDraw.Draw(marker)
            if style < 2:
                shape = draw.ellipse if style == 0 else draw.rectangle
                shape((3, 3, 116, 116), fill=(236, 236, 236), outline=(28, 28, 28), width=6)
            # Centre each numeral by its ink bounds, including double digits.
            font = ImageFont.truetype(str(FONT_PATH), 4 * (19 if number >= 10 else 22))
            label = str(number)
            border = 4 if style >= 2 else 0
            l, t, r, b = draw.textbbox((0, 0), label, font=font)
            draw.text(((120-l-r)//2, (120-t-b)//2), label, font=font,
                      fill="black" if style < 2 else "white", stroke_width=border, stroke_fill="black")
            tile = marker.resize((30, 30), Image.Resampling.LANCZOS)
            yield (signature, 16*y + 8, 15, 15, 15, indexed_image(tile, palette, 32, 64),
                   b"", palette_bytes(palette), 16*x + 8, 5)
    # The final tile is the stopped-runner marker, outside the numbered rows.
    tile = Image.new("RGBA", (30, 30))
    ImageDraw.Draw(tile).rectangle((1, 1, 28, 28), fill="white", outline="black")
    roster_atlas_text(tile, "DNF", ImageFont.truetype(str(FONT_PATH), 56), "black")
    yield (signature, 120*16 + 8, 15, 15, 15, indexed_image(tile, palette, 32, 64),
           b"", palette_bytes(palette), 8, 5)


def roster_cells(name, spec, translations):
    # Results uses cropped versions of cells also drawn in full elsewhere.
    # Each crop needs its own centred raster, keyed by the actual draw width.
    for label in spec["labels"]:
        if name == "248-03.png" and label["id"].startswith("profile."):
            # These share a page with the paired 48x14 ability badges.
            # Their borders and text rectangles have different dimensions.
            continue
        x, y, width, height = (label[key] for key in ("x", "y", "width", "height"))
        text = translations[label["id"]]
        if name == "215-00.png" and (x, y) == (274, 200):
            # The mating list omits both outer pixels of Explosiveness.
            yield x + 1, y, width - 2, height, text
        if name == "215-01.png" and x == 86:
            # The usual draw includes a one-pixel left margin. My Racehorses
            # also draws Horse Bios at its exact 49-pixel width.
            yield x - 1, y, width + 1, height, text
            if y != 140:
                continue
        yield x, y, width, height, text
        if name == "248-01.png" and x == 288 and y in (0, 20, 40, 60, 80):
            yield x, y, 20, height, text
        if name == "248-02.png":
            crop = {(0, 0): 32, (0, 20): 37, (0, 60): 32, (0, 80): 32, (0, 100): 32,
                    (48, 0): 92, (48, 20): 84, (48, 120): 48, (48, 60): 24,
                    (48, 80): 24, (0, 140): 120}
            if (x, y) in ((71, 60), (71, 80)):
                yield 72, y, 24, height, text
            if (x, y) in crop:
                yield x, y, crop[x, y], height, text


def graph_sprites(signature, spec, translations):
    """Use the Graph draw rectangles, which include the native cell margins."""
    for label in spec["labels"]:
        key = label["id"]
        x, y = label["x"], label["y"]
        if key.startswith("profile.graph."):
            width, height, size = 35, 21, 18
            color = label["ink"][:3]
        elif key.startswith("atlas.248-02.") and label["height"] == 14 and x in (101, 124):
            width, height, size = (27 if y >= 124 else 26), 14, 15
            if y < 124:
                x = 96 if x == 101 else 122
            color = (55, 68, 18)
        else:
            continue
        raster = Image.new("L", (2 * width, 2 * height))
        font = ImageFont.truetype(str(FONT_PATH), 4 * size)
        roster_atlas_text(raster, translations[key], font, 255, min_scale=.75)
        if height == 21:
            ImageDraw.Draw(raster).line((5, 2 * height - 4, 2 * width - 6, 2 * height - 4), fill=210)
        stride = 1 << (raster.width - 1).bit_length()
        texture = Image.new("L", (stride, 64))
        texture.paste(raster)
        palette = bytes(channel for alpha in range(256) for channel in (*color, alpha))
        yield (signature, y * 16 + 8, width, height, width, texture.tobytes(),
               b"", palette, x * 16 + 8, stride.bit_length() - 1)


def editor_ability_sprites(payload):
    layout = read_json(ROOT / "work/ui/ftx/editor.json")
    labels = read_json(ROOT / "work/translation/en/editor.en.json")
    for page, height in ((8, 248), (9, 216)):
        # The first arrow begins at x=51. The last text column is
        # independent of the stamina bar and the dynamic distance range.
        cells = []
        for row in layout[f"305-{page:02}.png"]["labels"]:
            left = 255 if row["id"] == "editor.distance" else 7
            cells.append([row["id"], left, row["y"], 48 if left == 255 else 44,
                          14, 250, 15])
        panel = dict(member=305, page=page, rect=[0, 0, 392, height],
                     left_aligned=True, ink=[50, 63, 15, 255], labels=cells,
                     clean_columns=[(8, 97, 99), (255, 341, 250)])
        yield from repainted_panel_sprites(payload, 305, [panel], labels)

    # Member 305, page 7. IDs 41-70 are choices. The last style
    # uses the spare cell at the right of the stride row.
    signature = fingerprint(payload, texture_pages(payload)[7])
    options = read_json(ROOT / "work/translation/en/editor-abilities.en.json")
    palette = bytes(channel for alpha in range(256) for channel in (12, 14, 10, alpha))

    def tile(x, y, w, h, text, size):
        mask = Image.new("L", (2 * w, 2 * h))
        font = ImageFont.truetype(str(FONT_PATH), 4 * size)
        roster_atlas_text(mask, text, font, 255, min_scale=.72)
        stride = 1 << (mask.width - 1).bit_length()
        raster = Image.new("L", (stride, 64))
        raster.paste(mask)
        return (signature, y * 16 + 8, w, h, w, raster.tobytes(),
                b"", palette, x * 16 + 8, stride.bit_length() - 1)

    for y, (key, count) in enumerate((("maturity", 7), ("potential", 4), ("temper", 5),
                                       ("surface", 3), ("style", 8), ("stride", 3))):
        if len(options[key]) != count:
            raise ValueError(f"Incorrect editor option count for {key}")
        for x, text in enumerate(options[key]):
            u, v = (216, 80) if x == 7 else (36 * x, 16 * y)
            yield tile(u, v, 36, 16, text, 16 if len(text) < 6 else 14)
    for i, grade in enumerate("SABC"):
        yield tile(252, 12 * i, 16, 12, grade, 17)


def roster_sprites(payload, member, layouts, detail_cells):
    pages = texture_pages(payload)
    green = (55, 68, 18)
    alpha_palette = bytes(channel for alpha in range(256) for channel in (*green, alpha))
    for name, (spec, translations) in layouts.items():
        if spec["archive_member"] != member:
            continue
        page = pages[spec["page"]]
        signature = fingerprint(payload, page)
        is_badge = name == "248-03.png"
        if is_badge or name == "248-02.png":
            yield from graph_sprites(signature, spec, translations)
        if is_badge:
            stock = Image.open(BytesIO(indexed_png(payload, page))).convert("RGBA")
        font = ImageFont.truetype(str(FONT_PATH), 4 * (16 if is_badge else 15))
        for x, y, width, height, text in roster_cells(name, spec, translations):
            if not is_badge and height != 20:
                continue
            if name in ("305-04.png", "305-05.png"):
                # The editor crops its atlas to two fixed cell sizes.
                width = 52 if width >= 49 else 34
            if (member, spec["page"], x, y) in detail_cells:
                continue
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
                if name == "248-08.png" and x == 144 and width == 34:
                    draw_width = 39
                indexed = Image.new("L", (2 * draw_width, 2 * height))
                roster_atlas_text(indexed, text, font, 255, left_aligned=text in {"Name", "Affil."},
                                  min_scale=.66 if name == "215-01.png" and x == 0 else .85)
                palette = alpha_palette
            stride = 1 << (indexed.width - 1).bit_length()
            raster = Image.new("L", (stride, 64))
            raster.paste(indexed)
            yield (signature, y * 16 + 8, width, height, draw_width, raster.tobytes(),
                   b"", palette, x * 16 + 8, stride.bit_length() - 1)
            if is_badge:
                # The memo draws the same badge with a one-pixel gutter.
                yield (signature, y * 16 + 8, 49, 15, 48, raster.tobytes(),
                       b"", palette, x * 16 + 8, stride.bit_length() - 1)


def breeder_names(disc, index):
    """Farm IDs 30..253 use the 224 populated HU_DFM records in both scenarios."""
    english = read_json(ROOT / "work/translation/en/breeders.en.json")
    if set(english) != {str(i) for i in range(30, 254)}:
        raise ValueError("Incomplete breeder name table")
    copies = []
    for _, payload in extract(disc, [index[27], index[322]]):
        if sha256(payload).hexdigest() != "bc29bbf17a363085573356e7af8ee0cadf373b1875f6ae8add80b4739a0d8744":
            raise ValueError("Unexpected HU_DFM table")
        copies.append(payload)
    if len(copies) != 2 or copies[0] != copies[1]:
        raise ValueError("Breeder tables differ between scenarios")
    for i in range(224):
        record = copies[0][28 * i:28 * (i + 1)]
        # Both current suffix codes display as "Farm". Preserve the original
        # composite name for matching, including the lack of a space.
        if record[0] >> 5 not in (1, 2):
            raise ValueError(f"Unknown breeder suffix in record {i}")
        source = record[2:15].split(b"\0", 1)[0].decode("cp932") + "Farm"
        target = english[str(i + 30)]
        if not target.isascii() or not target.endswith(" Farm") or len(target) >= 32:
            raise ValueError(f"Invalid breeder name in record {i}")
        yield source, target


def stallion_name_records(disc, index):
    sources = read_json(ROOT / "work/glossary/stallion-display-source.json")
    translations = read_json(ROOT / "work/translation/en/stallion-names.en.json")
    if sources.keys() != translations.keys():
        raise ValueError("The English stallion name catalog and stock tables differ")
    records = []
    strings = []
    breeders = list(breeder_names(disc, index))
    sources["breeder_names"] = [source for source, _ in breeders]
    translations["breeder_names"] = [target for _, target in breeders]
    for group, size in (("farm_names", 25), ("sire_lines", 60), ("breeder_names", 224)):
        if len(sources[group]) != size or len(translations[group]) != size:
            raise ValueError(f"Incorrect stock stallion name count for {group}")
        records.extend([".balign 4", f".globl hd_{group}", f"hd_{group}:"])
        for i, (source, english) in enumerate(zip(sources[group], translations[group], strict=True)):
            symbol = f"{group}_{i}"
            records.append(f".word {symbol}_source, {symbol}_english")
            for tag, value in (("source", source.encode("cp932")), ("english", english.encode("ascii"))):
                strings.extend([f"{symbol}_{tag}:", ".byte " + ", ".join(map(str, value + b"\0"))])
    return records + strings


def trophy_titles():
    from console_font import ascii_advances

    titles = read_json(ROOT / "work/translation/en/trophies.en.json")
    if len(titles) != 22 + 59:
        raise ValueError("Expected an English title for every shelf slot")
    advances = ascii_advances()
    yield from [".balign 4", ".globl hd_trophies", "hd_trophies:"]
    for i, title in enumerate(titles):
        if not title or len(title) >= 64 or sum((advances[c] * 8 + 5) // 10 for c in title.encode("ascii")) > 122:
            raise ValueError(f"Invalid trophy title {title}")
        yield f".word trophy_{i}"
    for i, title in enumerate(titles):
        yield f"trophy_{i}: .asciz {json.dumps(title)}"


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

    legends = read_json(ROOT / "work/translation/en/legends.en.json")
    names.update(legends)
    translations = {**legends, **translations}
    # Both starting scenarios keep a separate 4,000-entry sire tree.
    tree = read_json(ROOT / "work/translation/en/sire-tree.en.json")
    expected = set()
    for _, payload in extract(disc, [index[100], index[285]]):
        if len(payload) != 4001 * 24:
            raise ValueError("Unexpected sire tree size")
        for offset in range(0, 4000 * 24, 24):
            packed = payload[offset:offset + 18].split(b"\0", 1)[0]
            name = "".join(charset[byte] for byte in packed)
            if not name.isascii():
                expected.add(name)
    if expected != tree.keys():
        raise ValueError("Sire tree catalog and scenario names differ")
    names.update(tree)
    translations.update(tree)
    # Payout and historical record tables store names rather than horse IDs.
    for source, english in read_json(ROOT / "work/translation/en/weekly-names.en.json").items():
        if translations.setdefault(source, english) != english:
            raise ValueError(f"Conflicting weekly name for {source}")
        names.add(source)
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


def result_captions():
    """Only the odd entries are used by the compact race name getter."""
    from console_font import ascii_advances
    folder = ROOT / "work/translation/en"
    names = read_json(folder / "race-names.en.json")
    forms = read_json(folder / "results-races.en.json")
    advances = ascii_advances()
    for key, source in names.items():
        if int(key) % 2 == 0:
            continue
        label = forms.get(source, source)
        if not label.isascii() or not label.isprintable() or not label.strip():
            raise ValueError(f"Invalid race caption {key}")
        for size, width in ((7, 93), (10, 150)):
            pixels = sum((advances[ord(c)] * size + 5) // 10 for c in label)
            if pixels > width:
                raise ValueError(f"Race caption {key} uses {pixels}/{width} pixels at width {size}")
    return "".join("{%s, %s},\n" % (json.dumps(k), json.dumps(v)) for k, v in forms.items())


def compile_ui(disc, start, compiler, standard_uv, atlas_data=None):
    index = entries(disc)
    layout = read_json(ROOT / "work/ui/ftx/new-game-profiles.json")
    translations = read_json(ROOT / "work/translation/en/new-game-profiles.en.json")
    plan("new-game-profiles", layout, translations, FONT_PATH)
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
    records_panels.append(jockey_race_board())
    records_translations.update(read_json(ROOT / "work/translation/en/race-summary.en.json"))
    racing_text = read_json(ROOT / "work/translation/en/racing-menus.en.json")
    versus_menu = dict(member=315, page=1, cell=[80, 20], rows=[f"versus.{i}" for i in range(16)])
    setup_menus = [dict(member=249, page=page, cell=[80, 20], font_size=20,
                        rows=[f"setup.{i}" for i in indices])
                   for page, indices in ((1, range(8)), (2, range(8, 14)))]
    riding_styles = read_json(ROOT / "work/ui/ftx/editor.json")["305-10.png"]
    # The game draws this entire panel in one sprite. Leave room for the
    # moving selector arrow, which starts at texel 53 on the selected row.
    style_panel = dict(member=305, page=10, rect=[0, 0, 200, 65], left_aligned=True,
                       ink=[55, 68, 18, 255],
                       labels=[[row["id"], row["x"], row["y"], row["text_width"],
                                row["height"], row["sample_x"], 16]
                               for row in riding_styles["labels"]])
    for i, caption in enumerate(BIO_GROUPS):
        key = f"bio_group_{i}"
        records_translations[key] = caption
        records_panels.append(dict(member=637, page=0, rect=[0, i * 14, 25, 14],
                                   ink=[57, 70, 30, 255], transparent=True,
                                   labels=[[key, 0, 0, 25, 14, 0, 17]]))
    course_records = read_json(ROOT / "work/translation/en/course-record-horses.en.json")
    horse_panels = read_json(ROOT / "work/ui/ftx/horse-card-panels.json")
    farm_panels = read_json(ROOT / "work/ui/ftx/farm-panels.json")
    farm_text = {key: value for group in ("farm-facilities", "management-reports", "pairing", "horse-management")
                 for key, value in read_json(ROOT / f"work/translation/en/{group}.en.json").items()}
    # Farm navigation uses fixed sprite cells. Redraw each entire cell so
    # the outline of a neighbouring caption cannot bleed into the selection.
    facilities = ("base", "pasture", "hill", "track", "youngstock", "stallion",
                  "rest", "tourism", "vet", "spa")
    for prefix, keys, columns, y, w, h, size, ink in (
        ("farm.short.", facilities, 4, 0, 76, 13, 20, [76, 74, 31, 255]),
        ("farm.", facilities, 2, 39, 123, 21, 26, [55, 68, 18, 255]),
        ("farm.", ("japan", "us", "europe", "club"), 4, 144, 32, 13, 19, [55, 68, 18, 255]),
    ):
        for i, key in enumerate(keys):
            farm_panels.append(dict(member=251, page=0, rect=[i % columns * w, y + i // columns * h, w, h],
                                    transparent=True, ink=ink, left_aligned=w > 32,
                                    labels=[[prefix + key, 0, 0, w, h, 0, size]]))
    roster_layouts = {}
    introductions = [
        dict(member=236, page=0, rect=[0, 0, 205, 80], left_aligned=True, ink=[55, 68, 18, 255],
             clear=[([8, 42, 112, 58], (118, 48))],
             labels=[["report.leading", 8, 24, 49, 17, 118, 20],
                     ["report.stable_runners", 8, 41, 49, 18, 118, 20]]),
        dict(member=313, page=0, rect=[0, 0, 205, 80], left_aligned=True, ink=[55, 68, 18, 255],
             labels=[["report.horses_bred", 8, 24, 78, 17, 118, 20]])]
    report_text = read_json(ROOT / "work/translation/en/report-cards.en.json")
    detail_cells = {tuple(region[:4]) for region in stallion_layout.values()}
    for catalog in ("editor", "report-cards"):
        atlas_layout = read_json(ROOT / f"work/ui/ftx/{catalog}.json")
        atlas_text = read_json(ROOT / f"work/translation/en/{catalog}.en.json")
        roster_layouts.update({name: (spec, atlas_text) for name, spec in atlas_layout.items()
                               if name in ROSTER_PAGES})
    roster_members = {spec["archive_member"] for spec, _ in roster_layouts.values()}
    sprites = []
    members = {MEMBER, 12, 201, 217, 218, 392, 433, 579, 594, 606, 630, versus_menu["member"], *PROFILE_HASHES, *CONFIRMATION_HASHES, *NAME_ENTRY_HASHES, *OWNER_FORM_HASHES,
               CALENDAR_MEMBER, 3, 163, 236, 249, 313, 339, 453, 463, 477, 483, 564, *stallion_members, *roster_members, *auction_members, office_layout["member"],
               407, 573, *(spec["member"] for spec in records_panels + farm_panels)}
    for entry, data in extract(disc, [index[i] for i in sorted(members)]):
        if atlas_data and entry.index in atlas_data:
            data = atlas_data[entry.index]
        sprites.extend(entry_advance_sprites(data, entry.index))
        if entry.index == 407:
            sprites.extend(tactics_header_sprites(data, compiler))
        if entry.index == 573:
            sprites.extend(farm_district_sprites(data, compiler))
        if entry.index in (463, 477):
            sprites.extend(betting_sprites(data, entry.index))
        if entry.index in (339, 453):
            sprites.extend(race_board_sprites(data, entry.index))
        sprites.extend(horse_detail_sprites(data, entry.index))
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
        if entry.index == versus_menu["member"]:
            sprites.extend(office_sprites(data, versus_menu, racing_text))
        if entry.index == 249:
            for menu in setup_menus:
                sprites.extend(office_sprites(data, menu, racing_text))
        if entry.index == 248:
            sprites.extend(placing_sprites(data))
        if entry.index in (236, 313):
            sprites.extend(repainted_panel_sprites(data, entry.index, introductions, report_text))
        if entry.index == style_panel["member"]:
            sprites.extend(editor_ability_sprites(data))
            sprites.extend(repainted_panel_sprites(data, entry.index, [style_panel],
                                                    read_json(ROOT / "work/translation/en/editor.en.json")))
        if entry.index in (433, 594):
            sprites.extend(versus_sprites(data, entry.index))
        if entry.index == 201:
            sprites.extend(newspaper_sprites(data))
        if entry.index == 579:
            sprites.extend(repainted_panel_sprites(
                data, entry.index, read_json(ROOT / "work/ui/ftx/paper-bets.json"),
                read_json(ROOT / "work/translation/en/paper-bets.en.json")))
        if entry.index == 217:
            sprites.extend(settings_sprites(data))
        if entry.index in (12, 218):
            sprites.extend(management_sprites(data, entry.index))
        if entry.index in (12, 630):
            sprites.extend(meet_sprites(data, entry.index))
        if entry.index in (392, 606):
            sprites.extend(equipment_sprites(data, entry.index))
        if entry.index == office_layout["member"]:
            sprites.extend(office_sprites(data, office_layout, office_translations))
            for menu in records_menu:
                if menu["member"] == entry.index:
                    sprites.extend(office_sprites(data, menu, records_translations))
        if entry.index in stallion_members:
            sprites.extend(repainted_panel_sprites(data, entry.index, horse_panels, stallion_translations))
        if entry.index in roster_members:
            sprites.extend(roster_sprites(data, entry.index, roster_layouts, detail_cells))
        sprites.extend(repainted_panel_sprites(data, entry.index, records_panels, records_translations))
        sprites.extend(repainted_panel_sprites(data, entry.index, farm_panels, farm_text))
    if len({(*item[:4], item[8] if len(item) > 8 else 8) for item in sprites}) != len(sprites):
        raise ValueError("Two HD sprites match the same stock draw")
    with tempfile.TemporaryDirectory(prefix="wp7-hd-ui-") as temp:
        folder = Path(temp)
        # Keep the fast rejection check in sync with every generated sprite.
        dimensions = {(sprite[2], sprite[3]) for sprite in sprites}
        lines = ["static int hd_sprite_size(u16 width, u16 height) {", "    switch (height) {"]
        for h in sorted({h for _, h in dimensions}):
            tests = [f"width == {w}" for w, height in sorted(dimensions) if height == h]
            lines.append(f"    case {h}: return " + " || ".join(tests) + ";")
        lines.extend(["    default: return 0;", "    }", "}"])
        (folder / "hd_sprite_sizes.h").write_text("\n".join(lines) + "\n", encoding="ascii")
        (folder / "hd_results_races.h").write_text(result_captions(), encoding="ascii")
        from meet_ui import preset_header
        (folder / "hd_rotation.h").write_text(preset_header(), encoding="ascii")
        from versus_ui import versus_header
        (folder / "hd_versus.h").write_text(versus_header(), encoding="ascii")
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
        paper_blob = folder / "paper.bin"
        paper_blob.write_bytes(b"".join(race_paper_icons()))
        asm.extend(person_records())
        asm.extend(trophy_titles())
        asm.extend(stallion_name_records(disc, index))
        asm.extend(course_record_names(disc, index, course_records))
        from reference_ui import dictionary_data
        asm.extend(dictionary_data(disc))
        asm.extend(biography_data(disc, index, disc.read(EBOOT)))
        advances, kerning = segoe_metrics()
        asm.extend([".balign 2", ".globl hd_dialogue_advances", "hd_dialogue_advances:",
                    ".short " + ", ".join(map(str, advances)),
                    ".globl hd_dialogue_kerning", "hd_dialogue_kerning:"])
        for offset in range(0, len(kerning), 95):
            asm.append(".byte " + ", ".join(map(str, kerning[offset:offset + 95])))
        asm.extend([".balign 64", ".globl hd_dialogue_tiles", "hd_dialogue_tiles:",
                    f'.incbin "{dialogue_blob.as_posix()}"',
                    ".globl hd_paper_icons", "hd_paper_icons:",
                    f'.incbin "{paper_blob.as_posix()}"',
                    ".globl hd_dialogue_tiles_end", "hd_dialogue_tiles_end:"])
        asm.extend([".balign 64", "hd_rasters:", f'.incbin "{blob.as_posix()}"'])
        data_source = folder / "sprites.s"
        data_source.write_text("\n".join(asm) + "\n", encoding="ascii")
        common = [str(compiler), "cc", "-I", str(folder), "-target", "mipsel-freestanding-none", "-march=mips2",
                  "-mno-abicalls", "-mno-check-zero-division", "-fno-pic", "-ffreestanding",
                  "-fno-builtin", "-fno-stack-protector", "-Os"]
        objects = []
        for i, source in enumerate((ROOT / "tools/hd_ui_draw.c", ROOT / "tools/hd_ui_bind.s", data_source)):
            obj = folder / f"part{i}.o"
            subprocess.run([*common, "-c", str(source), "-o", str(obj)], check=True)
            objects.append(str(obj))
        linker = folder / "hd.ld"
        # Only .hd is copied to the ISO. Keep writable name and article
        # buffers inside it before appending relocated UI strings.
        linker.write_text(f"ENTRY(hd_draw)\nhd_standard_uv = {standard_uv:#x};\nSECTIONS {{ .hd {start:#x} : "
                          "{ *(.text.entry) *(.text .text.*) *(.rodata .rodata.*) "
                          "*(.data .data.* .sdata .sdata.*) *(.bss .bss.* .sbss .sbss.* COMMON) } "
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
                if any(kind == 8 and flags & 2 and length
                       for _, kind, flags, _, _, length, *_ in sections):
                    raise ValueError("Unmapped HD buffer outside the copied section")
                return program[file_offset:file_offset + size], dict(linked_symbols(program, sections))
        raise ValueError(f"HD section address mismatch, entry {entry:#x}, expected {start:#x}")
