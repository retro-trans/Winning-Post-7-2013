"""Index WP7MSG.DAT and extract CP932 literals with bytecode anchors."""

import argparse
from collections import Counter
from dataclasses import dataclass
import json
from pathlib import Path
import re
import struct

from game_image import Disc, MESSAGE, ROOT, default_iso


ALIGNMENT = 64
BANK_BUFFER = 0x10000
EXPECTED_BANKS = 65
EXPECTED_ROWS = 17998
SCRIPT_DRAFTS = (
    "intro-reviewed-draft", "script-boundary-draft", "race-registration-reviewed-draft",
    "race-response-reviewed-draft", "racehorse-titles-draft", "race-preview-tips-draft",
    "shared-script-draft", "pre-race-commentary-draft", "duplicate-messages-draft",
    "post-parade-draft",
)
STOCK_BANK_ROWS = (
    118, 407, 363, 130, 195, 277, 395, 100, 448, 264,
    347, 475, 350, 257, 301, 598, 483, 523, 225, 204,
    273, 203, 329, 327, 147, 226, 182, 365, 384, 328,
    160, 396, 410, 416, 485, 442, 333, 230, 475, 536,
    278, 416, 211, 315, 335, 374, 100, 100, 100, 100,
    100, 100, 100, 100, 100, 100, 100, 100, 100, 408,
    310, 290, 282, 371, 1,
)
DICTIONARY_BANK = 11
DICTIONARY_ROWS = 475
DICTIONARY_SPLIT = 320
TRAILER = b"\x05\x05\x05"
CONTINUED_TRAILER = b"\x05\x05\x04"
B02_247_TRAILER = TRAILER + b"\x03\x2a"
JAPANESE = re.compile(r"[\u3041-\u30ff\u3400-\u9fff\uff66-\uff9f]")
LITERAL = b"\x01\x22"
RIVALRY_POSITION_OFFSETS = {
    "B45.177": (248, 260, 343, 355),
    "B45.178": (237, 249, 330, 342),
}
RIVALRY_POSITION_CONTEXTS = (
    b"\x02\x01\xc8\x02\x38\x64" + LITERAL,
    b"\x02\x02\xc8\x02\x39\x64" + LITERAL,
)
WIDTH_SWITCHES = (b"\x1bK", b"\x1bH")
# Keep the observed timed ellipsis intact. Other 1B 56 uses have ordinary
# text or a line break immediately after the two-byte control.
TEXT_CONTINUATIONS = (*WIDTH_SWITCHES, b"\x1bk", b"\n", b"\t", b"\x1bV\x81\x63", b"\x1bV")
PRINTF_ARGUMENT = re.compile(r"%[%0-9A-Za-z]+")


@dataclass(frozen=True)
class Row:
    bank: int
    index: int
    offset: int
    data: bytes

    @property
    def identifier(self):
        return f"B{self.bank:02}.{self.index:03}"


@dataclass(frozen=True)
class Bank:
    offset: int
    end: int
    rows: tuple


def logical_pages(counts):
    """Recover logical row ranges from stock heads and ordered overflow pages."""
    if len(counts) < EXPECTED_BANKS or sum(counts) != EXPECTED_ROWS:
        raise ValueError("Unexpected bank index for NPJH50747 v1.02")
    heads = counts[:EXPECTED_BANKS]
    if any(
        not 0 < head <= original for head, original in zip(heads, STOCK_BANK_ROWS)
    ):
        raise ValueError("Unexpected logical bank head size")
    yield from ((bank, 0) for bank in range(EXPECTED_BANKS))
    overflow = iter(counts[EXPECTED_BANKS:])
    for bank, (first, original) in enumerate(zip(heads, STOCK_BANK_ROWS)):
        while first < original:
            count = next(overflow, 0)
            if not 0 < count <= original - first:
                raise ValueError(f"Unexpected overflow page size for bank {bank}")
            yield bank, first
            first += count


def parse(blob):
    candidates = []
    for start in range(0, len(blob) - 3, ALIGNMENT):
        count, first = struct.unpack_from("<HH", blob, start)
        if not 0 < count <= (0xFFFF // 2 - 1) or first != (count + 1) * 2:
            continue
        if start + first > len(blob):
            continue
        offsets = struct.unpack_from(f"<{count}H", blob, start + 2)
        if offsets[-1] < len(blob) - start and all(a < b for a, b in zip(offsets, offsets[1:])):
            candidates.append((start, offsets))
    if not candidates or candidates[0][0] != 0:
        raise ValueError("Message archive has no first bank at offset zero")
    pages = list(logical_pages([len(offsets) for _, offsets in candidates]))
    banks = []
    for bank_number, ((start, offsets), (logical_bank, first_row)) in enumerate(zip(candidates, pages)):
        end = candidates[bank_number + 1][0] if bank_number + 1 < len(candidates) else len(blob)
        edges = [start + offset for offset in offsets] + [end]
        if edges[-2] >= end:
            raise ValueError(f"Bank {bank_number} overlaps the start of its successor")
        rows = []
        for index, (left, right) in enumerate(zip(edges, edges[1:])):
            data = blob[left:right]
            if index + 1 == len(offsets):
                data = data.rstrip(b"\0")
            rows.append(Row(logical_bank, first_row + index, left, data))
        banks.append(Bank(start, end, tuple(rows)))
    return banks


def literal_spans(data):
    """Yield text between 01 22 and the next bytecode command.

    This is a candidate extractor. The full instruction grammar, including guards
    and legacy formatting modes, needs independent validation before reinsertion.
    """
    cursor = 0
    while (marker := data.find(LITERAL, cursor)) != -1:
        cursor = marker + len(LITERAL)
        while True:
            start = cursor
            while cursor < len(data):
                value = data[cursor]
                if 0x20 <= value <= 0x7E or 0xA1 <= value <= 0xDF:
                    cursor += 1
                    continue
                if 0x81 <= value <= 0x9F or 0xE0 <= value <= 0xFC:
                    if cursor + 1 < len(data):
                        try:
                            data[cursor:cursor + 2].decode("cp932")
                        except UnicodeDecodeError:
                            break
                        cursor += 2
                        continue
                break
            if cursor > start:
                yield start, cursor, data[start:cursor].decode("cp932")
            continuation = next((code for code in TEXT_CONTINUATIONS if data.startswith(code, cursor)), None)
            if continuation is None:
                break
            cursor += len(continuation)


def rows_for_export(banks):
    for bank in banks:
        for row in bank.rows:
            spans = [
                {"start": left, "end": right, "jp": source}
                for left, right, source in literal_spans(row.data)
            ]
            yield {
                "id": row.identifier,
                "offset": row.offset,
                "byte_length": len(row.data),
                "literal_candidates": spans,
            }


def page_size(rows):
    return 2 + sum(len(row) + 2 for row in rows)


def split_pages(rows, bank, *, first_capacity=BANK_BUFFER):
    """Keep each complete row on one cache page and split after stock trailers."""
    start = 0
    while start < len(rows):
        capacity = first_capacity if start == 0 else BANK_BUFFER
        size = 2
        boundary = start
        for index in range(start, len(rows)):
            row = rows[index]
            size += len(row) + 2
            if size > capacity:
                break
            if row.endswith(TRAILER):
                boundary = index + 1
        else:
            yield rows[start:]
            return
        if bank == DICTIONARY_BANK and start == 0 and DICTIONARY_SPLIT <= boundary:
            # Retain the existing dictionary page boundary when possible.
            if rows[DICTIONARY_SPLIT - 1].endswith(TRAILER):
                boundary = DICTIONARY_SPLIT
        if boundary == start:
            raise ValueError(f"Bank {bank} has no complete row boundary before its {capacity}-byte limit")
        yield rows[start:boundary]
        start = boundary


def pack_page(rows, capacity=0):
    offset = 2 * (len(rows) + 1)
    offsets = []
    for row in rows:
        offsets.append(offset)
        offset += len(row)
    if offset > BANK_BUFFER or offsets[-1] > 0xFFFF:
        raise ValueError("Message page exceeds its 64 KiB cache slot")
    payload = struct.pack(f"<{len(rows) + 1}H", len(rows), *offsets) + b"".join(rows)
    return payload.ljust(max(capacity, (offset + ALIGNMENT - 1) & -ALIGNMENT), b"\0")


def preserves_trailer(original, replacement, following):
    if original.data.endswith(TRAILER):
        return replacement.endswith(TRAILER)
    if original.identifier == "B02.247" and original.data.endswith(B02_247_TRAILER):
        # Keep the two bytes following the normal trailer exactly as recorded.
        # split_pages also keeps them on the same page as the following row.
        return replacement.endswith(B02_247_TRAILER)
    # A few stock entries end immediately before the next entry's two
    # terminator bytes. split_pages keeps this pair on the same cache page.
    return following is not None and following.data.startswith(CONTINUED_TRAILER) and all(
        any(end == len(payload) for _, end, _ in literal_spans(payload)) for payload in (original.data, replacement)
    )


def rebuild(blob, replacements, *, relocate_banks=False, overflow_pages=False):
    """Repack eligible rows, optionally appending stock-sized cache pages."""
    banks = parse(blob)
    if overflow_pages and not relocate_banks:
        raise ValueError("Overflow pages require relocation")
    output = bytearray()
    overflow = []
    pending = dict(replacements)
    for physical, bank in enumerate(banks):
        number = bank.rows[0].bank
        rows = []
        changed = False
        for row, following in zip(bank.rows, bank.rows[1:] + (None,)):
            data = pending.pop(row.identifier, row.data)
            if data != row.data:
                changed = True
                if not preserves_trailer(row, data, following):
                    raise ValueError(f"{row.identifier} needs a verified trailer before editing")
            rows.append(data)
        capacity = bank.end - bank.offset
        if not changed:
            packed = blob[bank.offset:bank.end]
        else:
            size = page_size(rows)
            first_limit = BANK_BUFFER if physical else capacity
            if size > first_limit and overflow_pages:
                primary, *tail = split_pages(rows, number, first_capacity=first_limit)
                packed = pack_page(primary, capacity if not physical else 0)
                start = bank.rows[0].index + len(primary)
                for page in tail:
                    overflow.append((number, start, pack_page(page)))
                    start += len(page)
            else:
                if size > capacity and not (relocate_banks and physical):
                    raise ValueError(f"Bank at {bank.offset:#x} needs {size - capacity} more bytes")
                packed = pack_page(rows, capacity)
        if physical >= EXPECTED_BANKS:
            overflow.append((number, bank.rows[0].index, packed))
        else:
            output.extend(packed)
    if pending:
        raise ValueError(f"Unknown row IDs: {', '.join(sorted(pending))}")
    # Keep the overflow list in logical order when a translated base
    # already contains spill pages from later banks.
    output.extend(b"".join(payload for _, _, payload in sorted(overflow)))
    return bytes(output)


def replace_literals(row, edits):
    if not isinstance(edits, dict) or not edits:
        raise ValueError(f"Invalid script catalog row {row.identifier}")
    spans = {start: (end, source) for start, end, source in literal_spans(row.data)}
    if row.identifier == "B17.157" and row.data == bytes.fromhex("050504023a64043d25320122050505023acb050505"):
        # This stock branch omits the number two before a Japanese streak suffix.
        # English can supply it using the existing empty literal marker.
        spans[12] = (12, "")
    if row.identifier == "B17.456" and row.data == bytes.fromhex("050504023468043d33067c023468047d350234c80505050122050505"):
        # The race-name lookup has an empty fallback. Its English callers
        # can use a generic race name when the guarded lookup is unavailable.
        spans[25] = (25, "")
    output = bytearray(row.data)
    for key in sorted(edits, key=int, reverse=True):
        start = int(key)
        if str(start) != key:
            raise ValueError(f"Invalid literal offset {key} in {row.identifier}")
        marker = b""
        if start in spans:
            end, source = spans[start]
        elif (start in RIVALRY_POSITION_OFFSETS.get(row.identifier, ())
              and row.data[start - 3:start + 5] in RIVALRY_POSITION_CONTEXTS):
            # The original horse name and rank commands are adjacent. Add a
            # text fragment between them without changing either command.
            end, source = start, ""
            marker = LITERAL
        else:
            raise ValueError(f"Invalid literal offset {key} in {row.identifier}")
        translation = edits[key].encode("ascii")
        # English can omit a Japanese honorific or sentence-ending particle.
        # Keep its literal marker and all surrounding controls in place.
        if (source.isascii() and source) or (not source and not translation) or any(
            not 0x20 <= byte <= 0x7E and byte != 0x0A for byte in translation
        ) or PRINTF_ARGUMENT.findall(source) != PRINTF_ARGUMENT.findall(edits[key]):
            raise ValueError(f"Invalid text or changed placeholder in {row.identifier} at {start}")
        output[start:end] = marker + translation
    return bytes(output)


def compile_catalog(blob, catalog):
    rows = {row.identifier: row for bank in parse(blob) for row in bank.rows}
    replacements = {}
    for identifier, edits in catalog.items():
        if identifier not in rows:
            raise ValueError(f"Unknown script catalog row {identifier}")
        replacements[identifier] = replace_literals(rows[identifier], edits)
    return replacements


def apply_catalog(blob, catalog, *, relocate_banks=False):
    return rebuild(blob, compile_catalog(blob, catalog), relocate_banks=relocate_banks)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--iso", type=Path, default=default_iso())
    cli.add_argument("--write", action="store_true", help="Write the Japanese source export locally")
    args = cli.parse_args()
    banks = parse(Disc(args.iso).read(MESSAGE))
    rows = list(rows_for_export(banks))
    counts = Counter(
        bool(JAPANESE.search(span["jp"]))
        for row in rows for span in row["literal_candidates"]
    )
    print(f"{len(banks)} banks, {len(rows)} indexed rows, {counts[True]} Japanese literal candidates")
    if args.write:
        target = ROOT / "work/source/message_rows.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(target)


if __name__ == "__main__":
    main()
