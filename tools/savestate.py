"""Extract RAM and VRAM from modern PPSSPP .ppst files."""

import argparse
from dataclasses import dataclass
from pathlib import Path
import struct

import zstandard


HEADER = struct.Struct("<4I32s")
MEMORY = b"Memory".ljust(16, b"\0")
MARKER = struct.pack("<I", 0x42)
VRAM_SIZE = 2 * 1024 * 1024
MINIMUM_RAM = 32 * 1024 * 1024
MAXIMUM_RAM = 128 * 1024 * 1024
SP_SIZE = 16 * 1024


@dataclass(frozen=True)
class State:
    emulator: str
    title: str
    ram: memoryview
    vram: memoryview


def load(path):
    data = path.read_bytes()
    revision, compression, expected, unpacked, version = HEADER.unpack_from(data)
    if revision not in (4, 5):
        raise ValueError(f"Unsupported PPSSPP container revision {revision}")
    header_size = HEADER.size + (128 if revision == 5 else 0)
    if len(data) - header_size != expected or unpacked > 256 * 1024 * 1024:
        raise ValueError("Invalid PPSSPP payload size")
    title = data[HEADER.size:header_size].split(b"\0", 1)[0].decode("utf-8", errors="replace")
    payload = data[header_size:]
    if compression == 2:
        payload = zstandard.ZstdDecompressor().decompress(payload, max_output_size=unpacked)
    elif compression != 0:
        raise ValueError(f"Unsupported PPSSPP payload compression {compression}")
    if len(payload) != unpacked:
        raise ValueError("Invalid decompressed payload size")
    mem = payload.find(MEMORY)
    if mem < 0:
        raise ValueError("Missing PPSSPP Memory section")
    section, model, marker, ram_size = struct.unpack_from("<4I", payload, mem + len(MEMORY))
    if section != 3 or model > 15 or marker != 0x42 or not MINIMUM_RAM <= ram_size <= MAXIMUM_RAM:
        raise ValueError("Unsupported PPSSPP Memory section")
    start = mem + len(MEMORY) + 16
    ram_end = start + ram_size
    vram_start = ram_end + len(MARKER)
    vram_end = vram_start + VRAM_SIZE
    sp_end = vram_end + len(MARKER) + SP_SIZE
    if any(payload[index:index + len(MARKER)] != MARKER for index in (ram_end, vram_end, sp_end)):
        raise ValueError("RAM, VRAM or scratchpad marker is missing")
    view = memoryview(payload)
    return State(version.split(b"\0", 1)[0].decode("ascii"), title, view[start:ram_end],
                 view[vram_start:vram_end])


def changed_words(first, second, address, count):
    if len(first) != len(second):
        raise ValueError("Snapshots have different memory sizes")
    start = address - 0x08000000
    if start < 0 or count < 0 or start + count > len(first) or start % 4 or count % 4:
        raise ValueError("Diff range must be an aligned range inside PSP RAM")
    for index, (before, after) in enumerate(zip(
        struct.iter_unpack("<I", first[start:start + count]),
        struct.iter_unpack("<I", second[start:start + count]),
    )):
        if before != after:
            yield address + index * 4, before[0], after[0]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("state", type=Path)
    cli.add_argument("--dump", type=Path, help="Create RAM and VRAM dumps in a new directory")
    cli.add_argument("--compare", type=Path, help="Compare against a second save state")
    cli.add_argument("--address", type=lambda value: int(value, 0), default=0x08800000)
    cli.add_argument("--size", type=lambda value: int(value, 0), default=0x1000)
    args = cli.parse_args()
    state = load(args.state)
    print(f"PPSSPP {state.emulator}. RAM: {len(state.ram):#x}. VRAM: {len(state.vram):#x}.")
    if args.dump:
        args.dump.mkdir(parents=True)
        (args.dump / "ram.bin").write_bytes(state.ram)
        (args.dump / "vram.bin").write_bytes(state.vram)
    if args.compare:
        other = load(args.compare)
        for address, before, after in changed_words(state.ram, other.ram, args.address, args.size):
            print(f"{address:08x} {before:08x} -> {after:08x}")


if __name__ == "__main__":
    main()
