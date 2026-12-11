"""Check draft rows against the New Game dialog or their original text slots."""

import argparse
import json
from pathlib import Path

from game_image import Disc, MESSAGE, default_iso
from message_banks import LITERAL, WIDTH_SWITCHES, literal_spans, parse, replace_literals
from scene_preview import MAX_LATIN_LINE, TERMINATOR, check_frame_budget, text_row
from vwf import FIRST_ASCII, REFERENCE_ADVANCE, advance_table


ASCII_WIDTHS = advance_table()


def width_at(text, half_width):
    # Non-ASCII source glyphs use at least one half-width advance in the
    # dialogue renderer, including the two-byte glyphs on the full-width path.
    return sum(
        (ASCII_WIDTHS[ord(char) - FIRST_ASCII] * half_width + REFERENCE_ADVANCE // 2) // REFERENCE_ADVANCE
        if FIRST_ASCII <= ord(char) < FIRST_ASCII + len(ASCII_WIDTHS) else half_width
        for char in text
    )


def fit_original_width(row, edits):
    """Keep the draft within every original literal's bytes and glyph advance."""
    replace_literals(row, edits)
    source = {str(start): text for start, _, text in literal_spans(row.data)}
    for offset, target in edits.items():
        original = source[offset]
        if "\n" in target or len(target) > len(original.encode("cp932")):
            raise ValueError(f"Literal at {offset} increases the source layout or byte count")
        # The integer scaling increments by the same unscaled advance for
        # each additional ten pixels. Checking a full cycle covers rounding.
        if any(width_at(target, size) > width_at(original, size) for size in range(1, REFERENCE_ADVANCE + 1)):
            raise ValueError(f"Literal at {offset} exceeds its original advance")
    return edits


def rendered_positions(payload):
    """Project a pure text row onto display glyphs, retaining editable positions."""
    text_row(payload)
    index = 0
    output = []
    while index < len(payload) - len(TERMINATOR):
        if payload.startswith((LITERAL, *WIDTH_SWITCHES), index):
            index += 2
        elif payload.startswith(b"\x02\x16\xca", index):
            output.extend((char, None) for char in "XXXXXXXX")
            index += 3
        elif payload[index] <= 0x7E:
            output.append((chr(payload[index]), index))
            index += 1
        else:
            raise ValueError("Contains unresolved non-ASCII display text")
    return output


def fit_row(row, edits):
    payload = replace_literals(row, edits)
    if b"%" in payload:
        raise ValueError("Contains a format argument that needs a live test")
    offsets = {}
    shift = 0
    for start, end, _ in literal_spans(row.data):
        key = str(start)
        if key in edits:
            target = edits[key]
            for index in range(len(target)):
                offsets[start + shift + index] = (key, index)
            shift += len(target) - (end - start)
    output = rendered_positions(payload)
    result = {key: list(value) for key, value in edits.items()}
    line_start = 0
    space = None
    for index, (char, position) in enumerate(output):
        if char == "\n":
            line_start = index + 1
            space = None
            continue
        if char == " " and position in offsets:
            space = index
        if index - line_start < MAX_LATIN_LINE:
            continue
        if space is None or space <= line_start:
            raise ValueError("No editable space at the required line break")
        key, at = offsets[output[space][1]]
        result[key][at] = "\n"
        output[space] = ("\n", output[space][1])
        line_start = space + 1
        space = None
    check_frame_budget("".join(char for char, _ in output).encode("ascii"))
    fitted = {key: "".join(value) for key, value in result.items()}
    text_row(replace_literals(row, fitted))
    return fitted


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("draft", type=Path)
    cli.add_argument("--iso", type=Path, default=default_iso())
    cli.add_argument("--output", type=Path, help="Write accepted rows as a working catalog")
    cli.add_argument("--report", type=Path, help="Write IDs and reasons for deferred rows")
    cli.add_argument("--fit-original-width", action="store_true",
                     help="Keep original layout and check each literal's length and glyph advance")
    args = cli.parse_args()
    draft = json.loads(args.draft.read_text(encoding="utf-8"))
    rows = {row.identifier: row for bank in parse(Disc(args.iso).read(MESSAGE)) for row in bank.rows}
    accepted = {}
    deferred = {}
    fitter = fit_original_width if args.fit_original_width else fit_row
    for identifier, edits in draft.items():
        row = rows.get(identifier)
        if row is None:
            cli.error(f"Unknown row {identifier}")
        try:
            accepted[identifier] = fitter(row, edits)
        except (ValueError, UnicodeError) as error:
            deferred[identifier] = str(error)
    print(f"{len(accepted)} rows pass the static fit checks. {len(deferred)} need review.")
    if args.output:
        args.output.write_text(json.dumps(accepted, indent=2) + "\n", encoding="utf-8")
    if args.report:
        args.report.write_text(json.dumps(deferred, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
