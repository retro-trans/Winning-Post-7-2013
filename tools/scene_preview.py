"""Preview a text-only WP7MSG row through the New Game dialog in PPSSPP."""

import argparse
from datetime import datetime
import json
from pathlib import Path
import struct
import time

from game_image import Disc, MESSAGE, ROOT, default_iso
from message_banks import LITERAL, WIDTH_SWITCHES, parse, replace_literals
from psp_debug import Debugger, session


DIALOG_CONTEXT = 0x08D068C8
BEFORE_FORMAT = 0x0883411C
AFTER_FORMAT = 0x08834124
NEW_GAME_CALLER = 0x088374BC
FILE_BUFFER_POINTER = 0x08C8858C
MESSAGE_BUFFER_OFFSET = 0x6FCC0
CURSOR = 0xA0C
BANK_BUFFERS = 0xA34
BANK_TAGS = 0xA5C
BANK_READY = 0xA84
BANK_COUNT = 10
CACHE_CAPACITY = 0x10000
SCRATCH_SIZE = 0x800
RENDER_CAPACITY = 0x800
CARRIER_BANK = 60
CARRIER_ROW = 76
TERMINATOR = b"\x05\x05\x05"
READ_ONLY_CONTROLS = (LITERAL, *WIDTH_SWITCHES, b"\x02\x16\xca", b"\n")
MAX_LATIN_LINE = 34
MAX_LATIN_PAGE = 120
MAX_LINES = 4


def check_frame_budget(rendered):
    """Reject Latin-heavy output beyond the tested dialog dimensions."""
    lines = rendered.decode("cp932").split("\n")
    latin = [sum(char.isascii() for char in line) for line in lines]
    if sum(latin) <= 12:
        return
    if len(lines) > MAX_LINES or sum(latin) > MAX_LATIN_PAGE:
        raise ValueError("Preview exceeds the tested four-line Latin dialog budget")
    if any(length > MAX_LATIN_LINE and length * 2 >= len(line) for length, line in zip(latin, lines)):
        raise ValueError("Wrap Latin-heavy dialog lines to 34 characters before previewing")


def text_row(payload):
    """Reject commands whose effects have not been verified for a preview."""
    if not payload.endswith(TERMINATOR) or not payload.startswith(LITERAL):
        raise ValueError("Expected a single text-only row with the standard trailer")
    limit = len(payload) - len(TERMINATOR)
    if limit > 0x700:
        raise ValueError("Preview exceeds the tested formatter input limit")
    index = 0
    while index < limit:
        control = next((code for code in READ_ONLY_CONTROLS if payload.startswith(code, index)), None)
        if control:
            index += len(control)
            continue
        first = payload[index]
        if 0x20 <= first <= 0x7E or 0xA1 <= first <= 0xDF:
            index += 1
            continue
        if 0x81 <= first <= 0x9F or 0xE0 <= first <= 0xFC:
            if index + 1 < limit:
                try:
                    payload[index:index + 2].decode("cp932")
                except UnicodeDecodeError:
                    pass
                else:
                    index += 2
                    continue
        raise ValueError(f"Unverified script operation at row byte {index:#x} ({first:02x})")
    return payload


def read_u32(debugger, address):
    return struct.unpack("<I", debugger.read(address, 4))[0]


def write_u32(debugger, address, value):
    debugger.write(address, struct.pack("<I", value))


def locate_injection(debugger, registers, carrier, source):
    context = registers["s0"]
    caller = read_u32(debugger, registers["sp"] + 4)
    if (registers["pc"], context, caller) != (BEFORE_FORMAT, DIALOG_CONTEXT, NEW_GAME_CALLER):
        raise RuntimeError("The debugger stopped outside the verified New Game dialog call")
    if read_u32(debugger, context + BANK_READY) != 1:
        raise RuntimeError("The script cache is uninitialized")

    buffer_base = read_u32(debugger, FILE_BUFFER_POINTER) + MESSAGE_BUFFER_OFFSET
    cursor = read_u32(debugger, context + CURSOR)
    anchor = carrier.rows[CARRIER_ROW]
    if debugger.read(buffer_base + cursor, len(anchor.data)) != anchor.data:
        raise RuntimeError("The running New Game row does not match the supplied ISO")

    tags = struct.unpack(f"<{BANK_COUNT}H", debugger.read(context + BANK_TAGS, BANK_COUNT * 2))
    if tags.count(CARRIER_BANK) != 1:
        raise RuntimeError("Expected precisely one cache slot for the New Game bank")
    cache = read_u32(debugger, context + BANK_BUFFERS + tags.index(CARRIER_BANK) * 4)
    if not 0x08800000 <= cache <= 0x0A000000 - CACHE_CAPACITY:
        raise RuntimeError("The cache slot points outside PSP user RAM")
    if carrier.end - carrier.offset > CACHE_CAPACITY - SCRATCH_SIZE:
        raise RuntimeError("The New Game bank leaves insufficient space in its cache slot")
    if debugger.read(cache, 32) != source[carrier.offset:carrier.offset + 32]:
        raise RuntimeError("Cache slot does not hold the expected New Game bank")
    if debugger.read(cache + anchor.offset - carrier.offset, len(anchor.data)) != anchor.data:
        raise RuntimeError("Cache slot does not hold the expected New Game row")
    scratch = cache + CACHE_CAPACITY - SCRATCH_SIZE
    if any(debugger.read(scratch, SCRATCH_SIZE)):
        raise RuntimeError("Expected an unused cache tail")
    return scratch, buffer_base, cursor, len(anchor.data)


def preview(debugger: Debugger, carrier, source, payload, output, settle):
    debugger.halt()
    for address in (BEFORE_FORMAT, AFTER_FORMAT):
        debugger.add_breakpoint(address)
    try:
        debugger.request("input.buttons.send", buttons={"circle": True})
        debugger.resume()
        debugger.wait_for_break(12)
    finally:
        debugger.request("input.buttons.send", buttons={"circle": False})

    registers = debugger.registers()
    scratch, buffer_base, cursor, carrier_size = locate_injection(debugger, registers, carrier, source)
    cursor_field = DIALOG_CONTEXT + CURSOR
    rejected = False
    try:
        debugger.write(scratch, payload)
        write_u32(debugger, cursor_field, scratch - buffer_base)
        debugger.resume()
        debugger.wait_for_break(6)
        if debugger.registers()["pc"] != AFTER_FORMAT:
            raise RuntimeError("The formatter did not return to its expected caller")
        expected = scratch - buffer_base + len(payload)
        if read_u32(debugger, cursor_field) != expected:
            raise RuntimeError("The formatter did not consume the preview row in full")
        rendered = debugger.read(DIALOG_CONTEXT + 0x200, RENDER_CAPACITY).split(b"\0", 1)[0]
        if not rendered:
            raise RuntimeError("The formatter emitted an empty dialog")
        try:
            check_frame_budget(rendered)
        except (ValueError, UnicodeError):
            rejected = True
            raise
    finally:
        # Clear bytes only after the formatter is no longer reading the cache tail.
        if debugger.request("cpu.status")["stepping"]:
            pc = debugger.registers()["pc"]
            if pc in (BEFORE_FORMAT, AFTER_FORMAT):
                end = cursor + carrier_size if pc == AFTER_FORMAT and not rejected else cursor
                write_u32(debugger, cursor_field, end)
                debugger.write(scratch, bytes(len(payload)))
                if rejected:
                    debugger.set_register("pc", BEFORE_FORMAT)
    debugger.resume()
    time.sleep(settle)
    width, height = debugger.screenshot(output)
    return len(rendered), width, height


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--iso", type=Path, required=True, help="Same ISO used for the running checkpoint")
    candidate = cli.add_mutually_exclusive_group(required=True)
    candidate.add_argument("--row", help="Text-only row ID, for example B60.077")
    candidate.add_argument("--text", help="Literal ASCII draft, including real newline characters")
    cli.add_argument("--draft", type=Path, help="Apply the selected row from an English catalog to the stock script")
    cli.add_argument("--output", type=Path)
    cli.add_argument("--write", action="store_true", help="Run the preview in the isolated emulator")
    cli.add_argument("--settle", type=float, default=9, help="Seconds allowed for text reveal")
    args = cli.parse_args()
    if not 0 <= args.settle <= 30:
        cli.error("--settle must be between 0 and 30 seconds")
    if args.draft and args.row is None:
        cli.error("--draft requires --row")

    source = Disc(args.iso).read(MESSAGE)
    banks = parse(source)
    if args.text is not None:
        try:
            literal = args.text.encode("ascii")
        except UnicodeEncodeError:
            cli.error("--text accepts only ASCII")
        if any(not (32 <= char <= 126 or char == 10) for char in literal):
            cli.error("--text accepts printable ASCII and newline characters")
        raw = LITERAL + literal + TERMINATOR
    else:
        row_banks = parse(Disc(default_iso()).read(MESSAGE)) if args.draft else banks
        row = next((row for bank in row_banks for row in bank.rows if row.identifier == args.row), None)
        if row is None:
            cli.error(f"Unknown row {args.row}")
        raw = row.data
        if args.draft:
            from dialogue_layout import fit_row

            try:
                catalog = json.loads(args.draft.read_text(encoding="utf-8"))
                if not isinstance(catalog, dict) or not isinstance(catalog.get(args.row), dict):
                    raise ValueError("Draft does not contain an object for this row")
                edits = fit_row(row, catalog[args.row])
                raw = replace_literals(row, edits)
            except (OSError, ValueError) as error:
                cli.error(f"{args.row}: {error}")
    try:
        if args.text is not None:
            check_frame_budget(literal)
        payload = text_row(raw)
    except ValueError as error:
        cli.error(str(error))
    print(f"Validated {len(payload)} script bytes for the New Game dialog.")
    if not args.write:
        return

    output = args.output or (
        ROOT / "work/ui/runs" / f"scene-{args.row or 'draft'}-{datetime.now():%Y%m%d-%H%M%S-%f}.png"
    )
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with session() as debugger:
        size, width, height = preview(debugger, banks[CARRIER_BANK], source, payload, output, args.settle)
    print(f"{size} rendered bytes. Framebuffer: {output} ({width}x{height}).")


if __name__ == "__main__":
    main()

