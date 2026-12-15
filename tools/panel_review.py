"""Trace a sequence of menu tabs in muted project PPSSPP. Store evidence locally."""

import argparse
from collections import Counter
import json
import re
import time

from console_font import ascii_advances
from japanese_review import OUT
from weekly_review import JP, trace_draws


def review(rows):
    # Screens can redraw the old footer before changing tabs. Keep the raw
    # calls in order. Only compare cells that belong to a known row layout.
    widths = ascii_advances()
    workout = {243: [], 261: []}
    graph = any("d7f64" in stack for _, _, stack, _ in rows)
    # A profile heading can share the horse's name. Match the fixed list
    # column by caller, and compare only names that fit at the standard size.
    roster = any("ff820" in stack for _, _, stack, _ in rows)
    name_cells = []
    results = []
    for ordinal, (text, code, stack, coords) in enumerate(rows, 1):
        full, narrow, height = bytes.fromhex(code)
        flags = []
        if JP.search(text):
            flags.append("Japanese")
        if re.search("[Ａ-Ｚａ-ｚ０-９]", text):
            flags.append("Full-width")
        if text.strip() and narrow < 5:
            flags.append("Compressed")
        if roster:
            if "ff820" in stack and text.strip() and text.strip().isascii():
                label = text.strip()
                advance = sum((widths[ord(c)] * 8 + 5) // 10 for c in label)
                if advance + (12 if text.startswith("\u3000") else 0) <= 88:
                    name_cells.append(((full, narrow, height), flags))
            if re.fullmatch(r"(?:[23]yo|Two-Year-Old|Three-Year-Old) Maiden", text.strip()):
                if (full, narrow, height) != (12, 8, 16):
                    flags.append("Maiden font")
        if "2b4c08" in stack or "2b4d10" in stack:
            if (full, narrow, height) != (12, 7, 12):
                flags.append("Pattern font")
            if text.isascii() and sum((widths[ord(c)] * narrow + 5) // 10 for c in text) > 60:
                flags.append("Pattern width")
        if "29a6c4" in stack:
            if (full, narrow, height) != (16, 10, 16):
                flags.append("Tack font")
            lines = text.split("\n")
            if len(lines) > 3 or any(line.isascii() and sum(widths[ord(c)] for c in line) > 246
                                      for line in lines):
                flags.append("Tack overflow")
        x, y = coords[:2]
        if graph and y in workout and 64 <= x < 614 and text.strip():
            if (full, narrow, height) != (10, 6, 10):
                flags.append("Workout font")
            workout[y].append((x * 5 // 8, text, narrow, flags))
        results.append((ordinal, text, f"{full}/{narrow}/{height}", flags, stack, coords))
    if len({size for size, _ in name_cells}) > 1:
        for _, flags in name_cells:
            flags.append("Mixed horse name sizes")
    for cells in workout.values():
        cells.sort(key=lambda c: c[0])
        for idx, (x, text, narrow, flags) in enumerate(cells):
            if text.isascii() and text.isprintable():
                end = cells[idx + 1][0] if idx + 1 < len(cells) else 387
                advance = sum((widths[ord(c)] * narrow + 5) // 10 for c in text)
                if end - x - advance < 2:
                    flags.append("Workout spacing")
    return results


def search_rows(folder):
    for path in sorted(folder.glob("*.json")):
        rows = json.loads(path.read_text(encoding="utf8"))
        link = path.with_suffix(".png").relative_to(OUT).as_posix()
        if not path.with_suffix(".png").is_file():
            continue
        if not rows:
            yield [f"{folder.name} {path.stem}", "Frame only", "No text draw intercepted", link]
        for n, text, size, flags, stack, (x, y, *_) in review(rows):
            kind = " · ".join([*(flags or ["Draw"]), size])
            detail = f"{text}\nx {x} y {y} · stack hints {' '.join(stack)}"
            yield [f"{folder.name} {path.stem} #{n}", kind, detail, link]


def capture(folder, steps):
    from psp_debug import session
    folder.mkdir(parents=True, exist_ok=False)
    for name, button in steps:
        rows = trace_draws(button)
        path = folder / name
        path.with_suffix(".json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf8")
        time.sleep(.5)
        with session() as app:
            app.screenshot(path.with_suffix(".png"))
        flags = Counter(flag for _, _, _, found, _, _ in review(rows) for flag in found)
        print(name, len(rows), dict(flags), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder")
    parser.add_argument("steps", nargs="+", help="For example results=right alt=select")
    args = parser.parse_args()
    parts = [s.partition("=") for s in args.steps]
    if not all(re.fullmatch("[a-z0-9_-]+", n) for n in [args.folder, *(p[0] for p in parts)]):
        parser.error("Use simple lowercase names for folders and captures")
    if len(set(p[0] for p in parts)) != len(parts):
        parser.error("Each step needs a distinct name")
    if any(b not in ("left", "right", "up", "down", "select", "ltrigger", "rtrigger",
                     "square", "triangle", "cross", "circle") for _, _, b in parts):
        parser.error("Expected name=button")
    image = json.loads((OUT / "summary.json").read_text(encoding="utf8"))["image"]
    capture(OUT / "panels" / image / args.folder, [(n, b) for n, _, b in parts])


if __name__ == "__main__":
    main()
