"""Generate local film timelines from the decoded samples and caption evidence."""

from collections import defaultdict
from html import escape
import json
from pathlib import Path

from game_image import ROOT


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def evidence():
    drafts = {}
    for catalog in ("event-movies", "ending-movie", "opening-movie", "previews-movie"):
        drafts.update(read(ROOT / f"work/translation/en/{catalog}-draft.en.json"))
    result = defaultdict(lambda: defaultdict(list))
    installed = set()
    for movie, info in read(ROOT / "work/ui/movie-layout.json").items():
        frames = result[Path(movie).stem]
        for name, items in info.get("sampled_frame_labels", {}).items():
            for item in items:
                frames[item["id"]].append((int(Path(name).stem.split("-")[-1]), item, "sample"))
        for key, items in info.get("decoded_frame_evidence", {}).items():
            for item in items:
                frames[key].append((round(item["seconds"]) + 1, item, f'frame {item["frame"]}'))
        for interval in info.get("decoded_frame_intervals", []):
            for item in interval["labels"]:
                sample = int(Path(interval["reference_image"]).stem.split("-")[-1])
                frames[item["id"]].append((sample, item, f'from frame {interval["start_frame"]}'))
                installed.add(item["id"])
        installed.update(row["id"] for row in info.get("compiled_caption_intervals", []))
    if set(drafts) != {key for items in result.values() for key in items}:
        raise ValueError("Movie labels and drafts do not agree")
    return drafts, installed, result


def timelines(out):
    source = out.parent / "movie-hd-ocr.json"
    if not source.exists():
        return
    subjects = read(ROOT / "work/ui/movie-subjects.json")
    movies = defaultdict(list)
    for row in read(source):
        movies[row["page"].split("-")[0]].append(row)
    if set(movies) != set(subjects) or set(movies) != {Path(p).stem for p in read(out / "movies.json")}:
        raise ValueError("Incomplete movie sample set")
    drafts, installed, layout = evidence()
    dest = out / "films"
    dest.mkdir(exist_ok=True)
    for name, rows in sorted(movies.items()):
        subject = subjects[name]
        labels = layout[name]
        annotations = defaultdict(list)
        for key, refs in labels.items():
            for sample, rect, kind in refs:
                if not 1 <= sample <= len(rows):
                    raise ValueError(f"Missing movie sample for {key}")
                coords = "{x},{y} · {width}×{height}".format(**rect)
                status = "In build" if key in installed else "Draft"
                annotations[sample].append(
                    f'<li><b>{status}</b> {escape(drafts[key])}<small>{escape(key)} · {kind} · {coords}</small></li>')
        flags = sum(bool(r["candidates"]) for r in rows)
        summary = f'{len(rows)} samples · {flags} OCR flags · {len(labels)} caption IDs'
        page = [HEAD, f'<title>{name} · {escape(subject)}</title><main>',
                '<a href="../index.html">Text review</a>',
                f'<h1>{name} · {escape(subject)}</h1><p>{summary}</p>',
                '<p>One sample per second. Click an image to inspect it at full resolution. '
                'Times are approximate. Coordinates refer to the 480 × 272 source. Moving labels '
                'can fall between samples. OCR misses some captions and can misread English.</p>',
                '<section>']
        for i, row in enumerate(rows, 1):
            file = row["page"]
            if file != f"{name}-{i:05}.png" or not (out.parent / "movie-frames-1s" / file).is_file():
                raise ValueError(f"Missing or out of sequence movie sample {file}")
            link = "../../movie-frames-1s/" + file
            minute, second = divmod(i - 1, 60)
            page.append(f'<article id="s{i}"><small>{minute}:{second:02} · {file}</small>'
                        f'<a href="{link}"><img loading="lazy" src="{link}" alt="{file}"></a>')
            if annotations[i]:
                page.append("<ul>" + "".join(annotations[i]) + "</ul>")
            if row["candidates"]:
                hits = "<br>".join(escape(line["text"]) for line in row["candidates"])
                page.append(f'<details><summary>OCR candidates</summary><div lang="ja">{hits}</div></details>')
            page.append("</article>")
        page.append("</section></main></html>")
        (dest / f"{name}.html").write_text("\n".join(page), encoding="utf-8")
        yield [name + ".PMF", summary, subject, f"films/{name}.html"]


HEAD = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{margin:0;background:#faf9f3;color:#182c25;font:16px/1.5 Segoe UI,sans-serif}
main{max-width:1480px;margin:auto;padding:2em 3%}h1{font:700 32px Georgia}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(330px,100%),1fr));gap:1em}
article{border:1px solid #c7cabc;background:white;padding:12px;overflow-wrap:anywhere}
article:target{outline:3px solid #075445}img{aspect-ratio:480/272;width:100%;display:block;margin:.5em 0}
small{display:block;color:#556759}summary,a,b{color:#005f4a}summary{cursor:pointer}
ul{padding:0;list-style:none;margin:0}li{padding:.25em 0}
</style>"""
