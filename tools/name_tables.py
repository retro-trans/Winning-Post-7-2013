"""Extract personnel names and the two stock spellings for each horse ID."""

import argparse
import json
from pathlib import Path
import string
import struct

from archive import entries, extract
from archive_catalog import resolve_names
from game_image import Disc, ROOT, default_iso


def horse_name_charset():
    # Inverse of the stock packer at 0x088c0a94, checked against the decoder at 0x088c0eb4.
    shift_jis = {
        **{code: 0x833F + code for code in range(0x01, 0x40)},
        **{code: 0x8340 + code for code in range(0x40, 0x57)},
        **{code: 0x81F8 + code for code in range(0x57, 0x61)},
        **{code: 0x86B2 + code for code in range(0xA2, 0xAC)},
        **{code: 0x8694 + code for code in range(0xAC, 0xB6)},
        **dict(enumerate((0x91E6, 0x88EA, 0x93F1, 0x8E4F, 0x8E6C, 0x8CDC, 0x985A, 0x8EB5,
                          0x94AA, 0x8BE3, 0x8F5C, 0x88EB, 0x93F3, 0x8E51, 0x8F45), 0xB6)),
        0xC5: 0x8199,
        0xFE: 0x815B,
    }
    return {
        **{code: value.to_bytes(2, "big").decode("cp932") for code, value in shift_jis.items()},
        **dict(enumerate(string.digits + string.ascii_uppercase + string.ascii_lowercase, 0x61)),
        0x9F: " ",
        0xA0: "'",
        0xA1: ".",
        0xFD: "-",
    }


def personnel(payload):
    if len(payload) % 32:
        raise ValueError("Personnel member does not contain whole 32-byte records")
    result = []
    for start in range(0, len(payload), 32):
        entry = payload[start:start + 32]
        if not any(entry):
            continue
        identifier, = struct.unpack_from("<H", entry)
        surname = entry[4:11].split(b"\0", 1)[0].decode("cp932")
        given_name = entry[11:18].split(b"\0", 1)[0].decode("cp932")
        if not surname or not given_name or not (surname + given_name).isprintable():
            raise ValueError(f"Invalid name at byte {start:#x}")
        result.append({"id": identifier, "offset": start, "surname": surname, "given_name": given_name})
    return result


def encoded_names(payload):
    if len(payload) < 2:
        raise ValueError("Missing horse-name record count")
    count, = struct.unpack_from("<H", payload)
    directory_size = 2 + 8 * count
    if count == 0 or directory_size >= len(payload):
        raise ValueError("Invalid horse-name record count")
    offsets = struct.unpack_from(f"<{2 * count}I", payload, 2)
    edges = offsets[1:] + (len(payload) - directory_size,)
    if offsets[0] != 0 or any(start >= end for start, end in zip(offsets, edges)):
        raise ValueError("Invalid horse-name directory")
    charset = horse_name_charset()
    inverse = {value: key for key, value in charset.items()}
    result = []
    for row in range(count):
        fields = []
        for index, key in enumerate(("japanese", "stock_latin"), row * 2):
            start = directory_size + offsets[index]
            end = directory_size + edges[index]
            value = payload[start:end]
            try:
                name = "".join(charset[code] for code in value)
            except KeyError as error:
                raise ValueError(f"Unsupported horse-name byte {error.args[0]:#04x} in row {row}") from error
            if bytes(inverse[character] for character in name) != value:
                raise ValueError(f"Horse-name round trip failed in row {row}")
            if key == "stock_latin" and not name.isascii():
                raise ValueError(f"Non-ASCII stock Latin name in row {row}")
            fields.append({"offset": start, "size": len(value), "field": key, "text": name})
        result.append({"id": row, "fields": fields})
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--iso", type=Path, default=default_iso())
    cli.add_argument("--elf", type=Path, default=ROOT / "work/source/EBOOT.ELF")
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    disc = Disc(args.iso)
    index = entries(disc)
    names = resolve_names(index, args.elf.read_bytes())
    selected = [entry for entry in index if names[entry.index].upper().rsplit("/", 1)[1] in
                {"HR_HN.WP7", "HU_SC.WP7", "HU_SC2.WP7", "HU_PE.WP7", "HU_PE2.WP7"}]
    result = []
    for entry, data in extract(disc, selected):
        name = names[entry.index]
        encoded = name.endswith("HR_HN.WP7")
        rows = encoded_names(data) if encoded else personnel(data)
        result.append({"member": entry.index, "path": name, "encoded": encoded, "rows": rows})
        print(f"{name}: {len(rows)} records" + (" with Japanese and stock Latin spellings" if encoded else ""))
    if args.write:
        out = ROOT / "work/source/name-tables.json"
        out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(out)


if __name__ == "__main__":
    main()
