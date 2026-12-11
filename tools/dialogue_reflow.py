"""Wrap verified plain dialogue without moving or deleting bytecode controls."""
import re

from scene_preview import MAX_LATIN_LINE, MAX_LINES
from dialogue_layout import rendered_positions

BREAK_AFTER = re.compile(r"[.!?:][\"')]*$")
REVIEWED_SETUP_ROWS = frozenset({
    "B60.077", "B60.078", "B60.080", "B60.083", "B60.086", "B60.091", "B60.111", "B60.113",
    "B60.133", "B60.134", "B60.137", "B60.138", "B60.204",
})


def reflow(payload):
    # A printf argument and an unrecognized command can expand unpredictably.
    if b"%" in payload:
        return None
    try:
        positions = rendered_positions(payload)
    except ValueError:
        return None

    # Reserve room for either full English guide name in the dynamic field.
    display = "".join(char if offset is not None else "XX" for char, offset in positions)
    offsets = [offset for _, offset in positions for _ in range(1 if offset is not None else 2)]
    result = bytearray(payload)
    chars = list(display)
    for index, char in enumerate(chars):
        if (char != "\n" or not index or index + 1 == len(chars)
                or chars[index - 1] in "\n " or chars[index + 1] in "\n "):
            continue
        preceding = display[:index].rsplit("\n", 1)[-1]
        if not BREAK_AFTER.search(preceding) and (len(preceding) >= 24 or chars[index + 1].islower()):
            chars[index] = " "
            result[offsets[index]] = 0x20

    wrapped = "".join(chars)
    start = 0
    line_count = 0
    for line in wrapped.split("\n"):
        end = start + len(line)
        line_count += 1
        while end - start > MAX_LATIN_LINE:
            split = wrapped.rfind(" ", start + 1, start + MAX_LATIN_LINE + 1)
            if split < 0:
                return None
            result[offsets[split]] = 0x0A
            start = split + 1
            line_count += 1
        start = end + 1
    return bytes(result) if line_count <= MAX_LINES else None


def wrap_rows(rows):
    """Return changed, verified, and deferred dialogue row counts."""
    changed = verified = deferred = 0
    for key, payload in rows.items():
        # These prompts have hand-placed breaks, including around inserted names.
        candidate = payload if key in REVIEWED_SETUP_ROWS else reflow(payload)
        if candidate is None:
            deferred += 1
        elif candidate != payload:
            rows[key] = candidate
            changed += 1
        else:
            verified += 1
    return changed, verified, deferred
