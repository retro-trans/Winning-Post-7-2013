"""Localize selected PSMF captions while retaining stock audio packs."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import struct
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

from game_image import Disc, ROOT, default_iso
from movie_frames import psmf_structure, time_index


PACK = 2048
START = b"\x00\x00\x01"
NAL = re.compile(rb"\x00\x00(?:\x00)?\x01(.)", re.S)
PTS_STEP = 3003
STOCK_HASH = "3d751960559e952f71ac426a302d69089e8675d8c6ca0b0d7cff5c9dccd1cda8"
OPENING_HASH = "8eb98c0c119f8f655768a41580b743920196fc96ebd47c2f25b8687109732a4b"
RUDOLF_HASH = "bfabb5d2891465494d3ac89ff5b99bb069d87cc691fd9df1d56cefe55d79ce41"
STOCK_MOVIE_HASHES = {
    "PREVIEWS.PMF": STOCK_HASH,
    "WP7OP.PMF": OPENING_HASH,
    "EV01.PMF": RUDOLF_HASH,
}


def preview_path(disc, name="PREVIEWS.PMF"):
    paths = [path for path in disc.files if path.endswith("/" + name)]
    if len(paths) != 1:
        raise ValueError(f"Expected exactly one stock {name} member")
    return paths[0]


def draw_text(canvas, catalog, key, rect, *, ink, background, font, maximum, center=False):
    x, y, width, height = rect
    label = catalog[key]
    draw = ImageDraw.Draw(canvas)
    for size in range(maximum, 5, -1):
        face = ImageFont.truetype(str(font), size)
        if draw.textlength(label, font=face) <= width - 4:
            break
    else:
        raise ValueError(f"{key} does not fit the preview caption slot")
    draw.rectangle((x, y, x + width - 1, y + height - 1), fill=background)
    left, top, right, bottom = face.getbbox(label)
    inset = (width - (right - left)) // 2 if center else 2
    draw.text((x + inset - left, y + (height - (bottom - top)) // 2 - top), label, font=face, fill=ink)


def render_art(folder, regular, bold):
    catalog_path = ROOT / "work/translation/en/previews-movie-draft.en.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    card = Image.new("RGBA", (480, 272))
    specs = (
        ("cancel", (131, 73, 219, 15), "white", (35, 67, 153), bold, 13, True),
        ("budget_line", (42, 97, 140, 17), "#18222e", (167, 203, 234), bold, 13, False),
        ("rating", (371, 154, 36, 10), "black", "white", bold, 8, True),
        ("availability", (165, 177, 276, 21), "#101821", (167, 203, 234), regular, 11, False),
        ("web_label", (43, 208, 132, 19), "#071723", (63, 151, 204), bold, 13, False),
        ("as_of", (41, 227, 217, 16), "#071723", (53, 143, 198), regular, 11, False),
        ("trademark", (20, 246, 445, 15), "#071723", (47, 136, 191), regular, 10, False),
    )
    for key, rect, ink, background, font, maximum, center in specs:
        draw_text(card, catalog, f"previews.{key}", rect, ink=ink, background=background,
                  font=font, maximum=maximum, center=center)
    card.save(folder / "card.png")
    notice = Image.new("RGBA", card.size)
    draw_text(notice, catalog, "previews.footage_region", (20, 244, 184, 20), ink="#17191a",
              background=(234, 228, 224, 255), font=regular, maximum=10)
    notice.save(folder / "notice.png")


def render_opening(folder, bold):
    catalog_path = ROOT / "work/translation/en/opening-movie-draft.en.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    title = Image.new("RGBA", (480, 272))
    draw_text(title, catalog, "opening.genre", (91, 115, 298, 34), ink="white",
              background="black", font=bold, maximum=23, center=True)
    title.save(folder / "genre.png")


def render_rudolf(folder, stock_movie, bold, start, stop):
    catalog_path = ROOT / "work/translation/en/event-movies-draft.en.json"
    labels = json.loads(catalog_path.read_text(encoding="utf-8"))
    # The final still is already visible at frame 451, before the old
    # lettering fades in. The label-free crop supplies the backing pixels.
    result = subprocess.run([
        "ffmpeg", "-v", "error", "-i", str(stock_movie), "-vf", r"select=eq(n\,451)",
        "-frames:v", "1", "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ], capture_output=True, check=True)
    base = Image.frombytes("RGB", (480, 272), result.stdout).crop((225, 22, 446, 132))
    lettered = base.copy()
    face = ImageFont.truetype(str(bold), 29)
    text = labels["ev01.triple_crown"].replace(" Triple Crown", "\nTriple Crown")
    ImageDraw.Draw(lettered).multiline_text((13, 13), text, font=face, fill="#d8a052",
                                           stroke_fill="#382817", stroke_width=1, spacing=4)
    brightness = subprocess.run([
        "ffmpeg", "-v", "error", "-i", str(stock_movie), "-an",
        "-vf", "format=gray,crop=2:2:448:24", "-threads", "1", "-f", "rawvideo", "-",
    ], capture_output=True, check=True).stdout
    assert len(brightness) == stop * 4
    clear = Image.new("RGBA", (480, 272))
    for frame in range(stop):
        overlay = clear.copy()
        if frame >= start:
            opacity = min(1, (frame - start + 1) / 13) ** 2
            brightness_scale = min(1, sum(brightness[frame * 4:frame * 4 + 4]) / 1016)
            art = ImageEnhance.Brightness(Image.blend(base, lettered, opacity)).enhance(brightness_scale)
            overlay.paste(art.convert("RGBA"), (225, 22))
        overlay.save(folder / f"triple-{frame:03}.png")


def video_packets(movie):
    for number in range(1, len(movie) // PACK):
        pack = movie[number * PACK:(number + 1) * PACK]
        start = 14 + (pack[13] & 7)
        while start + 6 <= PACK:
            stream = pack[start + 3]
            end = start + 6 + int.from_bytes(pack[start + 4:start + 6], "big")
            if stream == 0xE0:
                offset = start + 9 + pack[start + 8]
                assert end == PACK or pack[end:end + 4] == START + b"\xbe"
                yield number, pack[:start], pack[start + 6:offset], pack[offset:end]
            start = end


def access_units(annex_b):
    units = []
    keys = []
    cuts = [m.start() for m in NAL.finditer(annex_b) if m[1][0] & 31 == 9]
    assert cuts and cuts[0] == 0
    for frame, (start, end) in enumerate(zip(cuts, cuts[1:] + [len(annex_b)])):
        unit = annex_b[start:end]
        if any(m[1][0] & 31 == 7 for m in NAL.finditer(unit)):
            keys.append(frame)
        units.append(unit)
    return units, keys


def packet_frame(header, origin):
    digits = header[3:8]
    value = ((digits[0] & 14) << 29) | (digits[1] << 22) | ((digits[2] & 254) << 14)
    value |= (digits[3] << 7) | (digits[4] >> 1)
    frame, remainder = divmod(value - origin, PTS_STEP)
    assert remainder == 0, (frame, remainder)
    return frame


def fill_pack(prefix, header, payload):
    if header[1] & 0xc0 == 0xc0:
        # The replacement encoder has no presentation delay. Preserve PTS
        # and express the matching decode time with the existing field.
        header = header[:8] + bytes(((header[3] & 0x0f) | 0x10,)) + header[4:8] + header[13:]
    space = PACK - len(prefix) - len(header) - 6 - len(payload)
    if 0 < space < 6:
        header = header[:2] + bytes((header[2] + space,)) + header[3:] + b"\xff" * space
        space = 0
    packet = prefix + START + b"\xe0" + struct.pack(">H", len(header) + len(payload)) + header + payload
    if space:
        packet += START + b"\xbe" + struct.pack(">H", space - 6) + b"\xff" * (space - 6)
    assert len(packet) == PACK
    return packet


def rewrite_groups(target, slots, encoded, first, last):
    affected = [(frame, group) for frame, group in slots if first <= frame < last]
    for i, (frame, group) in enumerate(affected):
        next_frame = affected[i + 1][0] if i + 1 < len(affected) else last
        payload = b"".join(encoded[frame - first:next_frame - first])
        capacity = sum(PACK - len(prefix) - len(header) - 6 for _, prefix, header, _ in group)
        if len(payload) > capacity:
            return frame, len(payload), capacity
        cursor = 0
        for number, prefix, header, _ in group:
            count = PACK - len(prefix) - len(header) - 6
            chunk = payload[cursor:cursor + count]
            replacement = fill_pack(prefix, header, chunk)
            target[number * PACK:(number + 1) * PACK] = replacement
            cursor += len(chunk)
        assert cursor == len(payload)
    return None


def encode(stock_movie, first, last, keys, event, quality, output):
    start, stop, layer, fades = event
    # n is the local output frame index after trimming.
    enabled = f"gte(n,{max(start, first)-first})*lt(n,{stop-first})"
    # Match the title's fade by darkening the opaque lettering patches.
    # Alpha fades would reveal the original Japanese underneath.
    if fades:
        filters = ",".join(
            f"fade=t={direction}:start_frame={frame-first}:nb_frames={frames}"
            for direction, frame, frames in fades
        )
        overlay = ("[1:v]format=rgba,split[color][mask];"
                   "[mask]alphaextract[alpha];"
                   f"[color]format=rgb24,{filters}[faded];"
                   "[faded][alpha]alphamerge[layer]")
    else:
        overlay = "[1:v]format=rgba[layer]"
    filters = (
        f"[0:v]trim=start_frame={first}:end_frame={last},setpts=PTS-STARTPTS[v];"
        f"{overlay};[v][layer]overlay=enable='{enabled}'"
    )
    # overlay's timeline n starts at zero. Match stock SPS/IDR boundaries.
    force = "expr:" + "+".join(f"eq(n,{frame-first})" for frame in keys if first <= frame < last)
    overlay_input = ["-loop", "1", "-i", str(output.parent / f"{layer}.png")]
    if "%" in layer:
        overlay_input = ["-start_number", str(first), "-i", str(output.parent / f"{layer}.png")]
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", str(stock_movie),
        "-framerate", "30000/1001", *overlay_input,
        "-filter_complex", filters, "-an", "-frames:v", str(last-first), "-pix_fmt", "yuv420p",
        "-c:v", "libx264", "-profile:v", "main", "-level:v", "2.1", "-preset", "slow",
        "-refs", "1", "-bf", "0", "-threads", "2", "-g", "300", "-sc_threshold", "0", "-crf", str(quality),
        "-force_key_frames", force, "-x264-params",
        "aud=1:repeat-headers=1:vbv-maxrate=2500:vbv-bufsize=1500:nal-hrd=vbr:pic-struct=1",
        "-f", "h264", str(output),
    ], check=True)


def check_movie(baseline, output, stock_hash=STOCK_HASH):
    if sha256(baseline).hexdigest() != stock_hash:
        raise ValueError("The input movie does not match the stock clip")
    if output == baseline or len(output) != len(baseline) or output[:PACK] != baseline[:PACK]:
        raise ValueError("The translated preview must keep the original sector count and PSMF header")
    stock = psmf_structure(baseline)
    patched = psmf_structure(output)
    if stock["private_stream_1_packet_sha256"] != patched["private_stream_1_packet_sha256"]:
        raise ValueError("The translated preview changes the original audio packets")


def localize(stock_movie, in_progress, stock_hash, events):
    baseline = stock_movie.read_bytes()
    if sha256(baseline).hexdigest() != stock_hash:
        raise ValueError("The input movie does not match the stock clip")
    structure = psmf_structure(baseline)
    # This first clip has no entry-point table, and a fixed sector budget.
    assert structure["stream_offset"] == PACK and baseline[0x86:0x8e] == bytes(8)
    stock_slots = list(video_packets(baseline))
    units, keys = access_units(b"".join(packet[3] for packet in stock_slots))
    timing = time_index(stock_movie, 1)
    assert len(units) == timing["source_frames"]
    origin = timing["frames"][0]["pts"]
    assert all(frame["pts"] == origin + i * PTS_STEP for i, frame in enumerate(timing["frames"]))
    timestamps = [i for i, slot in enumerate(stock_slots) if slot[2][1] & 128]
    slots = [
        (packet_frame(stock_slots[i][2], origin), stock_slots[i:j])
        for i, j in zip(timestamps, timestamps[1:] + [len(stock_slots)])
    ]
    output = bytearray(baseline)
    h264 = in_progress.parent / "segment.h264"
    for event in events:
        first = max(key for key in keys if key <= event[0])
        last = min((key for key in keys if key >= event[1]), default=len(units))
        for quality in (20, 24, 28, 32, 36):
            encode(stock_movie, first, last, keys, event, quality, h264)
            data, local_keys = access_units(h264.read_bytes())
            assert len(data) == last-first
            assert [first + key for key in local_keys] == [key for key in keys if first <= key < last]
            overflow = rewrite_groups(output, slots, data, first, last)
            if overflow is None:
                print(f"{event[2]} frames {first}–{last-1}: encoded at CRF {quality}", flush=True)
                break
            print(f"{event[2]} CRF {quality}: frame group overflow {overflow}", flush=True)
        else:
            raise ValueError(f"Could not fit the original stock packet groups for {event[2]}")
    check_movie(baseline, output, stock_hash)
    in_progress.write_bytes(output)
    found = time_index(in_progress, 1)
    assert [entry["pts"] for entry in found["frames"]] == [entry["pts"] for entry in timing["frames"]]
    print(f"{found['source_frames']} frames with identical PTS and unchanged audio")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--iso", type=Path, default=default_iso())
    cli.add_argument("--movie", choices=STOCK_MOVIE_HASHES, default="PREVIEWS.PMF")
    cli.add_argument("--output", type=Path, required=True)
    cli.add_argument("--font", type=Path, default=Path("C:/Windows/Fonts/arial.ttf"))
    cli.add_argument("--bold-font", type=Path, default=Path("C:/Windows/Fonts/arialbd.ttf"))
    args = cli.parse_args()
    disc = Disc(args.iso)
    if args.output.exists():
        raise FileExistsError(args.output)
    with tempfile.TemporaryDirectory(prefix="wp7-preview-") as folder:
        work = Path(folder)
        stock_movie = work / "source.pmf"
        in_progress = work / "translated.pmf"
        stock_movie.write_bytes(disc.read(preview_path(disc, args.movie)))
        layout = json.loads((ROOT / "work/ui/movie-layout.json").read_text(encoding="utf-8"))
        if args.movie == "PREVIEWS.PMF":
            render_art(work, args.font, args.bold_font)
            intervals = layout[args.movie]["decoded_frame_intervals"]
            events = [(item["start_frame"], item["end_frame_exclusive"], layer, fades)
                      for item, (layer, fades) in zip(intervals, (("card", (("out", 191, 19),)), ("notice", ())),
                                                       strict=True)]
        elif args.movie == "WP7OP.PMF":
            render_opening(work, args.bold_font)
            interval, = layout[args.movie]["compiled_caption_intervals"]
            events = [(interval["start_frame"], interval["end_frame_exclusive"],
                       "genre", (("in", 1, 30), ("out", 90, 21)))]
        else:
            interval, = layout[args.movie]["compiled_caption_intervals"]
            start, stop = interval["start_frame"], interval["end_frame_exclusive"]
            render_rudolf(work, stock_movie, args.bold_font, start, stop)
            events = [(start, stop, "triple-%03d", ())]
        localize(stock_movie, in_progress, STOCK_MOVIE_HASHES[args.movie], events)
        with args.output.open("xb") as stream:
            stream.write(in_progress.read_bytes())


if __name__ == "__main__":
    main()
