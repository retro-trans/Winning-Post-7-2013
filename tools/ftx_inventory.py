"""Index FTX texture pages and export linear 8-bit title textures as PNG."""

import argparse
from collections import Counter
import json
from pathlib import Path
import struct
import zlib

from archive import entries, extract
from archive_catalog import nested_payload, resolve_names
from game_image import Disc, ROOT, default_iso


def texture_pages(payload):
    count, = struct.unpack_from("<I", payload)
    if not 1 <= count <= (len(payload) - 4) // 16:
        raise ValueError("Invalid FTX page count")
    offsets = [value * 16 for value in struct.unpack_from(f"<{count}I", payload, 4)]
    ends = offsets[1:] + [len(payload)]
    if offsets[0] < 4 + count * 4 or any(start + 16 > end for start, end in zip(offsets, ends)):
        raise ValueError("Invalid FTX page directory")
    pages = []
    for index, (start, end) in enumerate(zip(offsets, ends)):
        format_id, width, height = struct.unpack_from("<IHH", payload, start + 4)
        pages.append({
            "page": index, "start": start, "end": end, "format": format_id,
            "width": width, "height": height,
            "indexed8": format_id == 0x13 and width > 0 and height > 0
            and end - start == width * height + 0x480
            and payload[end - 0x410:end - 0x40C] == b"\x40\x80\0\0",
        })
    return pages


def png_chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def indexed_palette(payload, page):
    if not page["indexed8"]:
        raise ValueError("Expected a linear 8-bit FTX page with the verified palette record")
    stored_palette = payload[page["end"] - 0x400:page["end"]]
    palette = bytearray()
    for index in range(256):
        stored_index = (index & ~0x18) | ((index & 8) << 1) | ((index & 16) >> 1)
        begin_color = stored_index * 4
        palette.extend(stored_palette[begin_color:begin_color + 4])
    return palette


def indexed_png(payload, page):
    palette = indexed_palette(payload, page)
    begin = page["start"] + 0x70
    width, height = page["width"], page["height"]
    rgb = b"".join(palette[index:index + 3] for index in range(0, len(palette), 4))
    transparency = bytes(min(alpha * 2, 255) for alpha in palette[3::4])
    scan = b"".join(b"\0" + payload[row:row + width] for row in range(begin, begin + width * height, width))
    header = struct.pack(">IIBBBBB", width, height, 8, 3, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", header) + png_chunk(b"PLTE", rgb)
        + png_chunk(b"tRNS", transparency) + png_chunk(b"IDAT", zlib.compress(scan))
        + png_chunk(b"IEND", b"")
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--iso", type=Path, default=default_iso())
    cli.add_argument("--elf", type=Path, default=ROOT / "work/source/EBOOT.ELF")
    cli.add_argument("--member", type=int, help="Restrict to a single archive member")
    cli.add_argument("--prefix", help="Restrict the inventory to an archive directory prefix")
    cli.add_argument("--export", type=Path, help="Export supported PNG pages from the chosen member")
    cli.add_argument("--write", action="store_true", help="Write the texture directory")
    args = cli.parse_args()
    if args.export and args.member is None and not args.prefix:
        cli.error("--export requires --member or --prefix")
    disc = Disc(args.iso)
    index = entries(disc)
    names = resolve_names(index, args.elf.read_bytes())
    selected = [entry for entry in index if names[entry.index].lower().removesuffix(".zlib").endswith(".ftx")
                and args.member in (None, entry.index)
                and (not args.prefix or names[entry.index].lower().startswith(args.prefix.lower()))]
    if not selected:
        cli.error("No matching FTX members")
    inventory = []
    counts = Counter()
    for entry, payload in extract(disc, selected):
        if names[entry.index].lower().endswith(".zlib"):
            payload = nested_payload(payload)
        result = {"member": entry.index, "path": names[entry.index]}
        try:
            pages = texture_pages(payload)
        except (ValueError, struct.error) as error:
            counts["unresolved files"] += 1
            result["issue"] = str(error)
        else:
            result["pages"] = pages
            counts["indexed files"] += 1
            counts["pages"] += len(pages)
            counts["8-bit linear pages"] += sum(page["indexed8"] for page in pages)
            if args.export:
                args.export.mkdir(parents=True, exist_ok=True)
                for page in pages:
                    if page["indexed8"]:
                        name = f"{entry.index:03d}-{page['page']:02d}.png"
                        (args.export / name).write_bytes(indexed_png(payload, page))
        inventory.append(result)
    print(json.dumps(counts, sort_keys=True))
    if args.write:
        output = ROOT / "work/source/ftx-inventory.json"
        output.write_text(json.dumps(inventory, indent=2) + "\n", encoding="utf-8")
        print(output)


if __name__ == "__main__":
    main()
