"""Group native atlas captions by role before rasterizing any individual label."""

from collections import defaultdict
from functools import lru_cache

from PIL import ImageFont


@lru_cache(maxsize=64)
def face(path, size):
    return ImageFont.truetype(str(path), size * 4)


def category(group, spec, label):
    key = label["id"]
    role = label.get("category", label.get("font_size", 17))
    if group == "owner-registration":
        role = ("heading" if key.endswith("title") else "date" if key in ("owner.month", "owner.day")
                else "affixes" if key.startswith("owner.affix") else "field")
    elif group == "new-game-profiles":
        role = ("secretary" if ".secretary." in key else "farm", key.split(".")[-1])
    elif group == "opening-captions":
        role = key.split(".")[1]
    elif group == "report-cards" and key.startswith("atlas."):
        role = ("badge" if spec["page"] == 3 else "short" if label["height"] <= 14
                else "table" if label["height"] == 20 else "compact")
    elif group == "auto-advance" and key.startswith(("auto.week.", "auto.event.")):
        role = key.split(".")[1]
    elif group == "awards" and ".plaque." in key:
        role = "plaque"
    return group, role, label.get("align", "center" if "ink" in label else "left"), label.get("vertical", False)


def wrap(text, font, width):
    lines = []
    for paragraph in text.splitlines():
        line = ""
        for word in paragraph.split():
            extended = f"{line} {word}" if line else word
            if line and font.getlength(extended) > width:
                lines.append(line)
                line = word
            else:
                line = extended
        lines.append(line)
    return lines


def measure(group, label, text, font, size):
    w, h = label["width"], label["height"]
    if label.get("vertical"):
        w, h = h, w
    line = group == "opening-captions" or "ink" in label
    stroke = (2 if group == "opening-captions" else label.get("stroke", 1)) if line else 0
    available = w - 2 if line else label.get("text_width", w) - 2 * label.get("padding", 2)
    multiline = not line and label.get("max_lines") != 1
    lines = wrap(text, font, available * 4) if multiline else [text]
    if len(lines) > label.get("max_lines", h):
        return
    boxes = [font.getbbox(s, anchor="ls", stroke_width=4 * stroke) for s in lines]
    ratio = .58 if label["id"] == "atlas.215-01.0.120" else .66
    if not boxes or any(b[2] - b[0] > 4 * available / (1 if multiline else ratio) for b in boxes):
        return
    # Find the interval of legal baseline offsets from each cell's centre.
    # Paragraphs are top aligned, with one common line advance.
    origin = 0 if multiline and len(lines) > 1 else 2 * h
    minimum = max(-box[1] - i * 4 * (size + 1) for i, box in enumerate(boxes)) - origin
    maximum = min(4 * h - box[3] - i * 4 * (size + 1) for i, box in enumerate(boxes)) - origin
    return minimum, maximum, origin


def plan(group, layout, translations, path):
    groups = defaultdict(list)
    for spec in layout.values():
        for label in spec["labels"]:
            text = translations[label["id"]]
            if not text or not text.isascii() or any(not s.isprintable() for s in text.splitlines()):
                raise ValueError(f"Invalid English caption {label['id']}")
            width = label.get("text_width", label["width"])
            if not 2 * label.get("padding", 1) < width <= label["width"]:
                raise ValueError(f"Invalid text width for {label['id']}")
            groups[category(group, spec, label)].append(label)
    for key, labels in groups.items():
        ceiling = min(l.get("font_size", 17) for l in labels)
        floor = max(l.get("minimum_size", 9) for l in labels)
        for size in range(ceiling, floor - 1, -1):
            font = face(path, size)
            metrics = [measure(group, l, translations[l["id"]], font, size) for l in labels]
            if None in metrics:
                continue
            lo = max(m[0] for m in metrics)
            hi = min(m[1] for m in metrics)
            if lo <= hi:
                ascent, descent = font.getmetrics()
                target = 4 * size if metrics[0][2] == 0 else (ascent - descent) // 2
                baseline = min(hi, max(lo, target))
                for label, (_, _, origin) in zip(labels, metrics, strict=True):
                    label.update(font_size=size, minimum_size=size, baseline=baseline + origin)
                break
        else:
            raise ValueError(f"No shared size for {key} ({floor}..{ceiling})")
    return groups
