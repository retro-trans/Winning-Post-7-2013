"""Keep the disc and the encrypted install archive in sync."""

import hashlib
from pathlib import Path
import struct
import subprocess
import tempfile

from game_image import ARCHIVE_DATA


CACHE = "PSP_GAME/INSDIR/CACHE.DNS"
BLOCK = 1024
PGD_HEADER = 144
AUTHENTICATION_BYTES = 16
MARKER = 0x7E0
SEEK_INSTRUCTIONS = (0x429468, 0x429480)
RECORD = struct.Struct("<II")


def patch_validation(elf):
    """Point the two stock cache equality reads at the archive fingerprint."""
    result = bytearray(elf)
    for offset in SEEK_INSTRUCTIONS:
        if struct.unpack_from("<I", result, offset) != (0x02003025,):
            raise ValueError("Unexpected stock install-cache seek")
        struct.pack_into("<I", result, offset, 0x34060000 | MARKER)
    return bytes(result)


def build_patches(disc, archive_patches, helper, *, previous_marker=bytes(32)):
    archive = disc.files[ARCHIVE_DATA]
    cache = disc.files[CACHE]
    if archive.size != 444821504 or cache.size != 451771984 or disc.read(CACHE, 0, 4) != b"\0PGD":
        raise ValueError("Unexpected NPJH50747 install archive")
    if disc.read(ARCHIVE_DATA, MARKER, 32) != previous_marker:
        raise ValueError("Unexpected archive fingerprint in input image")
    digest = hashlib.sha256()
    if any(previous_marker):
        digest.update(previous_marker)
    for member, offset, data in archive_patches:
        digest.update(member.encode("ascii") + b"\0")
        digest.update(RECORD.pack(offset, len(data)))
        digest.update(data)
    marker_patch = (ARCHIVE_DATA, MARKER, digest.digest())
    blocks = {}
    for member, offset, data in (*archive_patches, marker_patch):
        if member != ARCHIVE_DATA:
            continue
        for number in range(offset // BLOCK, (offset + len(data) - 1) // BLOCK + 1):
            begin = number * BLOCK
            if number not in blocks:
                blocks[number] = bytearray(disc.read(ARCHIVE_DATA, begin, BLOCK))
            left = max(begin, offset)
            right = min(begin + BLOCK, offset + len(data))
            blocks[number][left - begin:right - begin] = data[left - offset:right - offset]

    with tempfile.TemporaryDirectory(prefix="wp7-cache-") as temp:
        input_path = Path(temp) / "blocks.bin"
        output_path = Path(temp) / "patches.bin"
        with input_path.open("wb") as stream:
            for number, data in sorted(blocks.items()):
                stream.write(struct.pack("<I", number))
                stream.write(data)
        subprocess.run([str(helper.resolve()), str(disc.path.resolve()), str(cache.offset),
                        str(input_path), str(output_path)], check=True)
        payload = output_path.read_bytes()

    result = [marker_patch]
    seen = set()
    cursor = 0
    table = PGD_HEADER + archive.size
    allowed = {0x60: 48}
    for number in blocks:
        allowed[PGD_HEADER + BLOCK * number] = BLOCK
        allowed[table + AUTHENTICATION_BYTES * number] = AUTHENTICATION_BYTES
    while cursor < len(payload):
        if cursor + RECORD.size > len(payload):
            raise ValueError("Truncated install-cache patch record")
        offset, size = RECORD.unpack_from(payload, cursor)
        cursor += RECORD.size
        if allowed.get(offset) != size or offset in seen or cursor + size > len(payload):
            raise ValueError("Invalid install-cache patch extent")
        result.append((CACHE, offset, payload[cursor:cursor + size]))
        seen.add(offset)
        cursor += size
    if 0x60 not in seen or any(
        (PGD_HEADER + BLOCK * number in seen) != (table + AUTHENTICATION_BYTES * number in seen)
        for number in blocks
    ) or PGD_HEADER + (MARKER // BLOCK) * BLOCK not in seen:
        raise ValueError("Missing install-cache authentication or data records")
    return tuple(result)
