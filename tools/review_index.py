"""Make an offline, searchable review index from the local ISO scan and optional OCR."""

import json
import re
from collections import defaultdict

from japanese_review import OUT, ROOT
from movie_review import timelines


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def typography():
    from atlas_type import plan
    from console_font import FONT_PATH
    from texture_text import GROUPS
    for group in GROUPS:
        layout = load(ROOT / f"work/ui/ftx/{group}.json")
        labels = load(ROOT / f"work/translation/en/{group}.en.json")
        pages = {id(cell): name for name, spec in layout.items() for cell in spec["labels"]}
        for key, cells in plan(group, layout, labels, FONT_PATH).items():
            size, = {cell["font_size"] for cell in cells}
            role = " / ".join(map(str, key[1])) if isinstance(key[1], tuple) else str(key[1])
            for cell in cells:
                page = pages[id(cell)]
                rect = f"{cell['x']},{cell['y']} · {cell['width']}×{cell['height']}"
                baseline = cell["baseline"] / 4
                yield [cell["id"], f"{group} · {role} · {key[2]} · {size}px",
                       f"{labels[cell['id']]}\n{page} · {rect} · baseline {baseline:g}px",
                       "images/" + page]


def referenced_text(rows, names, ui):
    known = {r["jp"].replace(" ", "") for r in names}
    grouped = defaultdict(list)
    for row in rows:
        if row["code_pairs"] or row["data_pointers"]:
            grouped[row["jp"]].append(row)
    # Exact grouping keeps padding and substitution tokens intact.
    for text, items in grouped.items():
        tags = []
        if items[0].get("fullwidth_only"):
            tags.append("Full-width Latin or digits")
        if re.search(r"%[0-9]*[A-Za-z]", text):
            tags.append("Format string")
        if text.replace(" ", "") in known:
            tags.append("Name match")
        if len(text) == 1:
            tags.append("Single character")
        if not tags:
            tags.append("Review in game")
        code = sum(len(i["code_pairs"]) for i in items)
        pointers = sum(len(i["data_pointers"]) for i in items)
        tags.append(f"{code} code references · {pointers} data pointers")
        offsets = " ".join(i["id"] for i in items)
        english = sorted({ui[f'{i["offset"]:x}'] for i in items if f'{i["offset"]:x}' in ui})
        detail = text + ("   ·   " + " / ".join(english) if english else "")
        yield [items[0]["id"], " · ".join(tags), detail + "\n" + offsets, "executable.json"]


def main():
    groups = defaultdict(list)
    draft = load(ROOT / "work/translation/en/post-parade-draft.en.json")
    bios = load(OUT / "biographies.json")
    horses = {r["id"]: r["name"] for r in bios}
    messages = load(OUT / "messages.json")
    for row in messages:
        label = row["id"]
        status = "English draft available" if label in draft else "Japanese in build"
        if label in horses:
            status += " · " + horses[label]
        text = "\n".join(f"+{s['start']}  {s['jp']}" for s in row["spans"])
        groups["Script rows"].append([label, status, text, "messages.json"])
    for row in bios:
        status = "Japanese in build" if row["japanese"] else "English in build"
        detail = f"{row['name']} · {row['jp']}\nSire {row['sire']} · Dam {row['dam']}"
        groups["Horse bios"].append([row["id"], f"{row['group']} · {status} · Horse #{row['horse']}",
                                     detail, "biographies.json"])
    ui = load(ROOT / "work/translation/en/ui.en.json")
    ui.update(load(ROOT / "work/translation/en/versus.en.json"))
    ui.update(load(ROOT / "work/translation/en/racing-news.en.json"))
    ui.update(load(ROOT / "work/translation/en/extended-ui.en.json"))
    ui.update(load(ROOT / "work/translation/en/press.en.json"))
    ui.update(load(ROOT / "work/translation/en/weekly.en.json"))
    ui.update(load(ROOT / "work/translation/en/race-day.en.json"))
    ui.update(load(ROOT / "work/translation/en/season.en.json"))
    executable = load(OUT / "executable.json")
    names = load(OUT / "names.json")
    groups["Referenced text"].extend(referenced_text(executable, names, ui))
    for row in executable:
        kinds = []
        if row.get("fullwidth_only"):
            kinds.append("Full-width Latin or digits")
        if "\u3000" in row["jp"]:
            kinds.append("Full-width space")
        if any(c in row["jp"] for c in "\ue04a\ue04b"):
            kinds.append("Trademark glyph")
        if row.get("code_pairs"):
            kinds.append("Code hint")
        if row.get("data_pointers"):
            kinds.append("Data pointer")
        if row.get("referenced_start"):
            kinds.append("Embedded start")
        translation = ui.get(f"{row['offset']:x}")
        if translation:
            kinds.append("Catalog entry")
        text = row["jp"] + ("   ·   " + translation if translation else "")
        groups["Executable"].append([row["id"], " · ".join(kinds) or "Unclassified", text, "executable.json"])
    archive = {row["member"]: row for row in load(OUT / "archive.json")}
    translations = ROOT / "work/translation/en"
    staff = load(translations / "staff-display.en.json")
    owners = load(translations / "owner-display.en.json")
    owner_pool = load(translations / "owner-pool.en.json")
    clubs = load(translations / "owner-clubs.en.json")
    secretaries = load(translations / "personnel-draft.en.json")
    display = {"Breeder": load(translations / "breeders.en.json"),
               "Jockey / trainer": load(translations / "jockey-display.en.json"),
               "Farm": dict(enumerate(load(translations / "stallion-names.en.json")["farm_names"]))}
    for row in names:
        name = archive[row["member"]]["path"].split("/")[-1]
        label = f"{name} #{row['id']}"
        role = row.get("role", "Horse")
        table = name.split(".")[0].removesuffix("2")
        catalog = staff.get(table, display.get(role, {}))
        latin = row.get("latin") or catalog.get(str(row["id"])) or catalog.get(row["id"])
        if table == "HU_DOW":
            latin = owner_pool[str(row["id"])]
        if role == "Club":
            latin = clubs[row["jp"]]
        if table == "HU_SC":
            person = secretaries.get(f"{archive[row['member']]['path']}#{row['id']}")
            if person:
                latin = f"{person['given_name']} {person['surname']}"
        pair = "   ·   ".join(item for item in (row["jp"], row.get("kana"), latin) if item)
        if table == "HU_ROW" and role == "Owner":
            latin = owners["HU_ROW"][row["id"]]
            if name.startswith("HU_ROW2"):
                latin = owners["HU_ROW2"].get(str(row["id"]), latin)
            pair += "   ·   " + latin
        groups["Names"].append([label, f"{role} · {row['offset']:#x}", pair, "names.json"])
    for row in archive.values():
        n = row["member"]
        if row.get("possible_fields"):
            groups["Data tables"].append([f"{n:03}", row["kind"], row["path"] +
                                          f"   ·   {row['possible_fields']:,} candidates", f"tables/{n:03}.json"])
    review = load(ROOT / "work/ui/v0439-text-review.json")
    notes = load(ROOT / "work/ui" / review["base_pages"])
    art = {(m, p): caption for m, pages, caption in review["art_notes"] for p in pages}
    for version in ("0441", "0442", "0443", "0455", "0456", "0457"):
        for m, pages, caption in load(ROOT / f"work/ui/v{version}-text-review.json")["art_notes"]:
            art.update({(m, page): caption for page in pages})
    if (OUT / "images").is_dir():
        groups["Native type"].extend(typography())
        for member, pages, label in notes["review_pages"]:
            for page in pages:
                name = f"{member:03}-{page:02}.png"
                if (OUT / "images" / name).exists():
                    groups["Art review"].append([name, archive[member]["path"],
                                                 art.get((member, page), label), "images/" + name])
    for timeline in timelines(OUT):
        groups["Movies"].append(timeline)
    for key, source, folder in (("Art OCR", OUT / "art-ocr.json", "images"),
                                ("Movie OCR", OUT.parent / "movie-hd-ocr.json", "../movie-frames-1s")):
        if not source.exists():
            continue
        for row in load(source):
            if row["candidates"]:
                text = "\n".join(h["text"] for h in row["candidates"])
                link = folder + "/" + row["page"]
                if key == "Movie OCR":
                    movie, sample = row["page"].split("-")
                    link = f"films/{movie}.html#s{int(sample[:-4])}"
                groups[key].append([row["page"], "Check visually", text, link])
    summary = load(OUT / "summary.json")
    from panel_review import search_rows
    for folder in sorted((OUT / "panels" / summary["image"]).glob("*")):
        if folder.is_dir():
            groups["In-game panels"].extend(search_rows(folder))
    if (OUT / "weekly.json").is_file():
        weekly = load(OUT / "weekly.json")
        if weekly["image"] == summary["image"]:
            groups["In-game news"].extend(weekly["groups"])
    data = json.dumps(dict(image=summary["image"], groups=groups), ensure_ascii=False)
    report = ""
    if "short_contexts" in summary:
        total = sum(summary["short_contexts"].values())
        other = summary["short_contexts"].get("unclassified", 0)
        report = (f'<p>{len(messages):,} rows contain {summary["japanese_spans"]:,} Japanese spans. '
                  f'<a href="short-runs.json">{total:,} short byte sequences</a> outside the text '
                  f'are listed separately. {other:,} lack a known command pattern.</p>')
    html = PAGE.replace("<!--SUMMARY-->", report).replace("/*DATA*/", data.replace("<", "\\u003c"))
    (OUT / "index.html").write_text(html, encoding="utf-8")
    print({name: len(rows) for name, rows in groups.items()})


PAGE = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>WP7 · Japanese review</title>
<style>
body{margin:auto;max-width:1060px;padding:2em 4%;background:#faf9f3;color:#182c25;font:16px/1.5 Segoe UI,sans-serif}
h1{margin:.2em 0;font:700 32px Georgia}small,aside{color:#576760}a{color:#005f4a}
nav{display:flex;flex-wrap:wrap;gap:.5em;margin:1em 0}button,input{font:inherit;padding:.5em .8em;
background:white;color:inherit;border:1px solid #a2b8b0;border-radius:5px}button{cursor:pointer}
button[aria-pressed=true]{background:#075445;color:white}input{width:100%;box-sizing:border-box}
article{display:grid;grid-template-columns:minmax(155px,24%) 1fr;gap:10px;padding:1em 0;border-top:1px solid #bccac3}
article span{white-space:pre-wrap;overflow-wrap:anywhere}aside{font-size:.88rem}#total{padding:.7em 0}
</style><small id="build"></small><h1>Japanese text review</h1>
<!--SUMMARY-->
<p>Script rows contain Japanese in the installed message bank. Other tabs list candidates.
Check them in game before translating. They can include internal names, binary data, OCR errors
and images replaced by English overlays. Names include kana sort keys and available catalog spellings.
Search the executable for “Code hint” or “Data pointer” to prioritize strings with references.
Referenced text groups exact matches and lists every referenced offset. Search for “Format string”,
“Name match” or “Full-width Latin” to narrow the results.
References alone do not prove a string appears on screen. Movies shows every one-second sample.
Movie OCR opens the flagged frame within its timeline.
Native type shows the current layout plan before HD overlays. Baselines use the cell's drawing coordinates.
In-game panels lists calls made during a tab change, including older labels redrawn during transitions.
Open a row to see the resulting screen.</p>
<nav id="tabs"></nav><input type="search" id="query" aria-label="Filter results" placeholder="Search this tab by ID, text, path or draft status">
<div id="total" aria-live="polite"></div><section id="results"></section><button id="more">Show 50 more</button>
<script>
const data=/*DATA*/, el=id=>document.getElementById(id);
el('build').textContent=data.image;
let current=Object.keys(data.groups)[0], matches=[], count=0;
function show(){
 for(const [id,kind,text,url] of matches.slice(count,count+50)){
  const row=document.createElement('article'), label=document.createElement('div'),
  link=document.createElement('a'), sub=document.createElement('aside'), body=document.createElement('span');
  link.textContent=id;link.href=url;link.target='_blank';sub.textContent=kind;body.textContent=text;
  label.append(link,sub);row.append(label,body);el('results').append(row);count++;
 }
 el('total').textContent='Showing '+count+' of '+matches.length.toLocaleString()+' matches';
 el('more').hidden=count>=matches.length;
}
function filter(){
 for(const tab of el('tabs').children)tab.setAttribute('aria-pressed',tab.dataset.name===current);
 const q=el('query').value.trim().normalize('NFKC').toLowerCase();
 matches=data.groups[current].filter(r=>r.slice(0,3).join(' ').normalize('NFKC').toLowerCase().includes(q));
 count=0;el('results').replaceChildren();show();
}
for(const [name,rows] of Object.entries(data.groups)){
 const tab=document.createElement('button');tab.dataset.name=name;tab.textContent=name+'  '+rows.length.toLocaleString();
 tab.onclick=()=>{current=name;el('query').value='';filter()};el('tabs').append(tab);
}
el('query').oninput=filter;el('more').onclick=show;filter();
</script></html>"""


if __name__ == "__main__":
    main()
