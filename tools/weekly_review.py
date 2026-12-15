"""Trace one issue in muted project PPSSPP. Start on any Koei Sports page."""

import argparse
from collections import Counter, defaultdict
import json
import re
import struct
import time

from japanese_review import OUT


BASE = 0x08804000 - 0xC0
PAGE = re.compile(r"P\.\s*(\d+)\s*/\s*(\d+)")
JP = re.compile(r"[\u3041-\u309f\u30a1-\u30fa\u3400-\u9fff\uff66-\uff9f]")


def trace_draws(button, *, stop_at_footer=False, idle=0.65, limit=900):
    """Record the text redrawn by a button, stopping after an idle interval."""
    from psp_debug import session

    with session() as app:
        app.resume()
        time.sleep(.25)
        app.halt()
        app.add_breakpoint(BASE + 0x426668)
        rows = []
        for i in range(limit):
            # The CPU can reach another draw before sending the resume event.
            try:
                app.request("cpu.resume", wait_for_broadcast=True, timeout=.25)
            except TimeoutError:
                pass
            if not i:
                app.request("input.buttons.send", buttons={button: True})
                try:
                    time.sleep(.07)
                finally:
                    app.request("input.buttons.send", buttons={button: False})
            try:
                app.wait_for_break(idle)
            except TimeoutError:
                if not stop_at_footer:
                    return rows
                raise
            r = app.registers()
            raw = app.read(r["a1"], 1536)
            if b"\0" not in raw:
                raise ValueError("Text exceeds the trace limit")
            label = raw.split(b"\0", 1)[0].decode("cp932", "replace")
            stack = [hex(r["ra"] - BASE)]
            stack.extend(f"{v - BASE:x}" for v in struct.unpack("<60I", app.read(r["sp"], 240))
                         if BASE < v < BASE + 0x420000)
            coords = struct.unpack("<4h", app.read(r["a0"] + 20, 8))
            font = app.read(r["a0"] + 32, 3).hex()
            rows.append((label, font, stack[:6], coords))
            if stop_at_footer and PAGE.fullmatch(label):
                return rows
        raise ValueError(f"Trace still active after {limit} draws")


def next_page():
    rows = trace_draws("rtrigger", stop_at_footer=True, idle=2)
    match = PAGE.fullmatch(rows[-1][0])
    return int(match[1]), int(match[2]), rows


def capture(folder, screens=False):
    folder.mkdir(exist_ok=False)
    count = None
    seen = set()
    while count is None or len(seen) < count:
        page, total, rows = next_page()
        if not 1 <= page <= total <= 200 or count not in (None, total) or page in seen:
            raise ValueError(f"Unexpected page {page} of {total}")
        count = total
        seen.add(page)
        path = folder / f"{page:02}.json"
        path.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf8")
        if screens:
            from psp_debug import session
            time.sleep(.4)
            with session() as app:
                app.screenshot(path.with_suffix(".png"))
        print(page, len(rows), flush=True)
        time.sleep(.35)


def check_spacing(rows, advances):
    # The chart, header and article layers can have independent origins.
    # Compare adjacent cells on one table baseline only. Ignore the
    # full-width symbols whose ink is smaller than their reserved box.
    lines = defaultdict(list)
    for ordinal, (text, code, stack, coords) in enumerate(rows, 1):
        if not text.strip() or stack[0] == "0x425718":
            continue
        x, y = coords[:2]
        lines[y].append((x * 5 // 8, ordinal, text.rstrip(), bytes.fromhex(code)[1]))
    for line in lines.values():
        line.sort()
        for (x, ordinal, text, narrow), right in zip(line, line[1:]):
            if text.isascii() and text.isprintable():
                width = sum((advances[ord(c)] * narrow + 5) // 10 for c in text)
                yield ordinal, right[0] - x - width


def check_style(rows):
    # Identify roles from their drawing paths. The chart has a shorter row
    # pitch than the regular tables. A race card draws title, grade, date.
    chart = any(label == "Sire Line" and stack[:2] == ["0x1d1a0", "36e360"]
                for label, _, stack, _ in rows)
    title = None
    for ordinal, (label, code, stack, coords) in enumerate(rows, 1):
        if not re.search(r"[A-Za-z0-9Ａ-Ｚａ-ｚ０-９]", label):
            continue
        if ordinal == len(rows):
            role, expected = "Page number", "0c070c"
        elif ordinal == len(rows) - 1:
            role, expected = "Navigation", "0a060a"
        elif stack[0] == "0x425718":
            role, expected = "Article", "0a060a"
        elif chart and stack[1:2] != ["3788d4"]:
            role, expected = "Share chart", "0a060a"
        else:
            role, expected = "Standard", "0c060c"
        issues = []
        if code != expected:
            issues.append("Font mismatch")
        if re.search("[Ａ-Ｚａ-ｚ０-９]", label):
            issues.append("Full-width type")
        if stack[1:2] in (["37512c"], ["37517c"]):
            title = coords[0]
        if stack[1:2] in (["3752d4"], ["3752f0"]):
            role = "Card date"
            if title != coords[0]:
                issues.append("Card margin")
            title = None
        yield ordinal, (role, issues)


def navigation_gap(path):
    """Right gap in a 2x Koei Sports frame, measured from the dark ink."""
    from PIL import Image

    with Image.open(path) as shot:
        if shot.size != (960, 544):
            raise ValueError(f"Expected a 2x screenshot at {path}")
        rgb = shot.convert("RGB")
    pixels = rgb.load()

    def blue(x, y):
        r, _, b = pixels[x, y]
        return b - r

    # Find the top edge first so that letters outside the frame cannot be
    # mistaken for the rounded end cap. Its inner edge is two pixels inward.
    try:
        end = max(x for x in range(130, 827) if blue(x, 69) > 40)
        cap = max(x for x in range(end, end + 14) if blue(x, 83) > 30 and pixels[x, 83][0] >= 78)
        ink = max(x for x in range(130, 824) if min(pixels[x, y][0] for y in range(74, 94)) < 78)
    except ValueError as exc:
        raise ValueError(f"No navigation frame detected in {path}") from exc
    return cap - ink - 2


def review(folder, frames=False):
    from console_font import ascii_advances

    advances = ascii_advances()
    files = sorted(folder.glob("[0-9]*.json"))
    if not files:
        raise ValueError("No page traces")
    counts = Counter(japanese=0, narrow=0, crowded=0, pairs=0, styled=0,
                     style_issues=0, cards=0, margin_issues=0)
    candidates = set()
    groups = []
    insets = []
    for page, path in enumerate(sorted(files, key=lambda p: int(p.stem)), 1):
        rows = json.loads(path.read_text(encoding="utf8"))
        footer = PAGE.fullmatch(rows[-1][0])
        if not footer or (int(footer[1]), int(footer[2])) != (page, len(files)):
            raise ValueError(f"Incomplete issue at {path}")
        title = rows[-2][0]
        if frames:
            insets.append(navigation_gap(path.with_suffix(".png")))
        gaps = dict(check_spacing(rows, advances))
        counts["pairs"] += len(gaps)
        styles = dict(check_style(rows))
        counts["styled"] += len(styles)
        for ordinal, (text, code, stack, coords) in enumerate(rows, 1):
            full, narrow, height = bytes.fromhex(code)
            counts["draws"] += 1
            flags = []
            if frames and ordinal == len(rows) - 1 and insets[-1] < 1:
                flags.append(f"Navigation overflow ({insets[-1]} px)")
            if ordinal in styles:
                role, issues = styles[ordinal]
                flags.extend([role, *issues])
                counts["cards"] += role == "Card date"
                counts["margin_issues"] += "Card margin" in issues
                counts["style_issues"] += any(i != "Card margin" for i in issues)
            if JP.search(text):
                candidates.add(text)
                counts["japanese"] += 1
                flags.append("Japanese")
            if narrow < 5 and text.strip():
                counts["narrow"] += 1
                flags.append("Compressed")
            if ordinal in gaps and gaps[ordinal] < 1:
                flags.append(f"Check spacing ({gaps[ordinal]} px)")
                counts["crowded"] += 1
            if not flags:
                flags.append("Draw")
            detail = f"{text}\n{title} · x {coords[0]} y {coords[1]} · stack hints {' '.join(stack)}"
            groups.append([f"P.{page:02} #{ordinal}", f"{' · '.join(flags)} · {full}/{narrow}/{height}",
                           detail, path.relative_to(OUT).as_posix()])
    if frames:
        counts.update(nav_min=min(insets), nav_max=max(insets), nav_overflow=sum(g < 1 for g in insets))
    return dict(pages=len(files), distinct=len(candidates), **counts), groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", help="New issue directory under work/source/japanese-review")
    parser.add_argument("--import-existing", action="store_true")
    parser.add_argument("--screens", action="store_true", help="Save the first viewport of each page")
    parser.add_argument("--frames", action="store_true", help="Check navigation margins on 2x captures")
    args = parser.parse_args()
    folder = (OUT / args.folder).resolve()
    if folder.parent != OUT.resolve():
        parser.error("Specify a direct subdirectory of the local review folder")
    if not args.import_existing:
        capture(folder, args.screens or args.frames)
    counts, groups = review(folder, args.frames)
    image = json.loads((OUT / "summary.json").read_text(encoding="utf8"))["image"]
    result = dict(image=image, counts=counts, groups=groups)
    (OUT / "weekly.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf8")
    print(counts)


if __name__ == "__main__":
    main()
