"""Check the installed news and Versus text and the fixed-width selection panels."""

import argparse
import json
from pathlib import Path
import struct

from build_preview import PROGRAM, TEXT_FILE_START, string_references
from console_font import ascii_advances
from game_image import Disc, EBOOT, MESSAGE, ROOT, default_iso
from japanese_review import code_references
from message_banks import literal_spans, parse, replace_literals
from race_tracks import parse_names, source_data
from versus_ui import FORMATS, branch_loads


def check_purchase(disc, labels):
    folder = ROOT / "work/translation/en"
    prompts = json.loads((folder / "stock-purchase.en.json").read_text(encoding="utf8"))
    nouns = {"B08.422": ("46df2c", "46df34"), "B08.424": ("46de18", "46de20")}
    rows = {r.identifier: r.data for b in parse(disc.read(MESSAGE)) for r in b.rows
            if r.identifier in nouns}
    for key, (singular, plural) in nouns.items():
        phrases = [labels[singular], labels[plural]]
        noun = "stallion" if key == "B08.422" else "broodmare"
        if phrases != ["this " + noun, "these " + noun + "s"]:
            raise ValueError(f"Missing singular/plural phrase in {key}")
        casual, formal = prompts[key]
        for line in (casual, formal):
            if line.count("%s") != 1 or noun in line.split("%s")[0]:
                raise ValueError(f"Unexpected purchase placeholder in {key}")
            for phrase in phrases:
                expanded = line % phrase
                if not expanded.isascii() or not expanded.isprintable() or "  " in expanded:
                    raise ValueError(f"Invalid expansion in {key}")
        expected = b'\x05\x05\x04\x02\x19i\x01"' + casual.encode("ascii")
        expected += b'\x05\x05\x05\x01"' + formal.encode("ascii") + b'\x05\x05\x05'
        if rows[key] != expected:
            raise ValueError(f"Unexpected installed text or controls in {key}")
    print("Checked eight singular and plural purchase prompts.")


def check_tack(disc):
    # Regenerate these rows from the stock script to verify all controls and
    # line breaks independently of the English base used by the HD builder.
    labels = json.loads((ROOT / "work/translation/en/message.en.json").read_text(encoding="utf8"))
    keys = {f"B01.{i}" for i in range(104, 108)}
    stock = Disc(default_iso())
    expected = {r.identifier: replace_literals(r, labels[r.identifier])
                for b in parse(stock.read(MESSAGE)) for r in b.rows if r.identifier in keys}
    installed = {r.identifier: r.data for b in parse(disc.read(MESSAGE)) for r in b.rows
                 if r.identifier in keys}
    if installed != expected or installed.keys() != keys:
        raise ValueError("Missing or changed tack help text or controls")
    advances = ascii_advances()
    for key, data in installed.items():
        text = data.replace(b'\x01"', b"").replace(b"\x1bK", b"").replace(b"\x1bH", b"")
        lines = text.removesuffix(b"\x05\x05\x05").decode("ascii").split("\n")
        if not 1 <= len(lines) <= 3 or any(not s or not s.isprintable() or
                                           sum(advances[ord(c)] for c in s) > 246 for s in lines):
            raise ValueError(f"Check line wrapping in {key}")
    print("Checked four tack descriptions, including line counts and control sequences.")


def check_farm_panels(disc, elf):
    def controls(data):
        for start, end, _ in reversed(list(literal_spans(data))):
            data = data[:start] + b"@" + data[end:]
        return data

    def word(site):
        return struct.unpack_from("<I", elf, site)[0]

    # Use both branches of the domestic/overseas capacity messages.
    # The 210-pixel construction card ends at x=427 with an 11-pixel margin.
    narrow = word(0x28A600) & 0xffff
    x = word(0x28A814) & 0xffff
    limit = 416 - (40 + x * 5 // 8)
    if narrow != 7 or x != 364 or word(0x28A814) != word(0x28A8F0):
        raise ValueError("Unexpected facility text origin or size")
    advances = ascii_advances()
    widths = []
    source = parse(Disc(default_iso()).read(MESSAGE))[1].rows
    installed = parse(disc.read(MESSAGE))[1].rows
    for i in range(142, 179):
        row = installed[i]
        if controls(source[i].data) != controls(row.data):
            raise ValueError(f"Changed facility control or line break in {row.identifier}")
        for _, _, line in literal_spans(row.data):
            if not line.isascii() or not line.isprintable():
                raise ValueError(f"Unexpected facility text in {row.identifier}")
            widths.append(sum((advances[ord(c)] * narrow + 5) // 10 for c in line))
    if max(widths) > limit:
        raise ValueError(f"Facility text uses {max(widths)}/{limit} pixels")
    for sites in ((0xEBBDC, 0xEBC0C, 0x28A7A4, 0x28A7D8, 0x28A8B4),
                  (0x285088, 0x285358, 0xDA60C), (0x2851F0, 0x28544C)):
        if len({word(s) for s in sites}) != 1 or word(sites[0]) >> 26 != 3:
            raise ValueError(f"Inconsistent farm display calls at {sites}")
    print(f"Checked 37 facility messages, club funds and both parents. Widest line {max(widths)}/{limit} pixels.")

    # The district card uses 11/7 text. Its 341px bands leave 330px
    # between the two insets. Preserve conditional text and farm lookups.
    source = parse(Disc(default_iso()).read(MESSAGE))[60].rows
    installed = parse(disc.read(MESSAGE))[60].rows
    widths = []
    for i in (48, 50, 51, 55, 57):
        row = installed[i]
        if controls(source[i].data) != controls(row.data):
            raise ValueError(f"Changed district controls in {row.identifier}")
        for start, _, line in literal_spans(row.data):
            if not line.isascii() or "Monbetsu" in line:
                raise ValueError(f"Unexpected map text in {row.identifier}")
            width = sum((advances[ord(c)] * 7 + 5) // 10 for c in line)
            if i == 57 and start > 100 and line in ("roodmare", "s."):
                widths[-1] += width
            elif i != 50:  # farm name is supplied at runtime
                widths.append(width)
    if len(widths) != 16 or max(widths) > 330:
        raise ValueError(f"Unexpected district variants or width {max(widths)}/330")
    print(f"Checked farm district descriptions. Widest variant {max(widths)}/330 pixels.")


def check_manager_contracts(elf, old):
    def word(at):
        return struct.unpack_from("<I", elf, at)[0]

    layout = json.loads((ROOT / "work/ui/ftx/farm-panels.json").read_text())
    panel, = [p for p in layout if p["member"] == 481]
    if panel["rect"] != [0, 0, 480, 256] or len(panel["labels"]) != 8:
        raise ValueError("Unexpected farm manager background")
    # The full-screen texture starts at -64. The foreground uses game
    # coordinates, with 8 layout units for every 5 native pixels.
    edges = [235, 315, 418, (word(0x149268) & 0xffff) * 5 / 8 + 40]
    edges.extend((word(at) & 0xffff) * 5/8 + 40 for at in
                 (0x1492E4, 0x149304, 0x149324, 0x14934C))
    for (key, x, _, width, *_), edge in zip(panel["labels"], edges, strict=True):
        if x + width + 2 > edge:
            raise ValueError(f"Farm manager label reaches the next cell: {key}")
    terms = json.loads((ROOT / "work/translation/en/press.en.json").read_text())
    status_width = (word(0x149468) - word(0x1493E0)) & 0xffff
    advances = ascii_advances()
    for field in ("468568", "468578", "468580"):
        if sum((advances[ord(c)] * 8 + 5) // 10 for c in terms[field]) > status_width * 5 // 8 - 3:
            raise ValueError(f"Manager status {terms[field]} reaches the name column")
    if ([word(at) & 0xffff for at in (0x1492D4, 0x1492D8, 0x1492E0)] != [14, 8, 14]
            or not elf.startswith(b"--\0", 0x468588)):
        raise ValueError("Farm contract font or labels changed")
    for site in (0x149470, 0x149528):
        if word(site) >> 26 != 3 or elf[site:site+4] == old[site:site+4]:
            raise ValueError(f"Missing manager name or fee formatter at {site:#x}")
    print("Checked eight farm contract labels, grade spacing, manager names and fees.")


def check_news_tabs(elf, old, pooled):
    def word(site):
        return struct.unpack_from("<I", elf, site)[0]

    advances = ascii_advances()
    press = json.loads((ROOT / "work/translation/en/press.en.json").read_text(encoding="utf8"))
    for tabs in ((0x58, 0x68, 0x74, 0x7C), (0x8C, 0x98, 0x9C, 0xA0, 0xB4, 0xB8, 0xBC, 0xC0)):
        total = 0
        for index in tabs:
            width = word(0x49B000 + index)
            site = 0x49B000 + index - 0x108
            pointer = struct.unpack_from("<I", old, site)[0] + 0xC0
            caption = pooled(elf, site)
            if caption != press[f"{pointer:x}"]:
                raise ValueError(f"Unknown newspaper tab {caption!r}")
            if sum((advances[ord(c)] * 6 + 5) // 10 for c in caption) + 3 > width * 5 // 8:
                raise ValueError(f"Newspaper tab {caption!r} needs a wider cell")
            total += width + 8 + (16 if index in (0x58, 0x68, 0x74, 0x7C, 0x8C, 0xA0) else 0)
        if total > 580:
            raise ValueError(f"Newspaper menu exceeds page width at {total}")
    for draw, size, origin, shift in ((0x376480, 0x376458, 0x376464, 0x26130006),
                                      (0x374610, 0x3745E8, 0x3745F4, 0x26150006)):
        if word(draw) != word(0xEBBDC) or word(origin) != shift or word(size) != 0x34060008:
            raise ValueError(f"Unexpected newspaper purse layout at {draw:#x}")
        for amount in ("0 yen", "990k yen", "778.44M yen", "888.88B yen"):
            if sum((advances[ord(c)] * 8 + 5) // 10 for c in amount) > 72:
                raise ValueError(f"Purse exceeds column width for {amount}")
    if any(word(s) != 0x34050001 for s in (0x39FC48, 0x39FFC0)):
        raise ValueError("Sire articles must request Latin names")
    grid = (0x39FE3C, 0x39FE40, 0x39FE48, 0x39FE50, 0x39FE58, 0x39FE60)
    if sum(word(s) & 0xffff for s in grid) != 558:
        raise ValueError("New Sires to Watch grid no longer fits the page")
    for reference, sites in (
        (0x374248, (0x37D698, 0x37D700, 0x37D888, 0x37D98C, 0x39FC70, 0x39FFE8, 0x3A012C)),
        (0x374A60, (0x3A0110,)), (0xEBBDC, (0x39FD84, 0x3A00A8)),
        (0x2851F0, (0xDCDA4,)), (0xEBC40, (0xE6EA0,)),
    ):
        if any(word(s) != word(reference) for s in sites):
            raise ValueError(f"Inconsistent text calls for {reference:#x}")
    print("Checked Horse and Leading tabs, sire articles, jockey title and broodmare card.")


def check_editor(disc, elf, old):
    from archive import entries, extract
    from hd_ui import editor_ability_sprites

    def word(at):
        return struct.unpack_from("<I", elf, at)[0]

    for sites in ((0x10CD58, 0x10CDA8), (0xEB228, 0xE8D28, 0xE8D5C, 0xE9FB0),
                  (0xEA154, 0xEA1F0, 0xEB470, 0xEB550, 0x109668, 0x109758, 0x109E3C)):
        if (word(sites[0]) >> 26 != 3 or len({word(s) for s in sites}) != 1 or
                any(elf[s:s+4] == old[s:s+4] for s in sites)):
            raise ValueError(f"Incorrect editor calls at {sites}")
    if any(word(at) != 0x34050400 for at in (0xEB3AC, 0xEB3D8, 0xE8DEC, 0xE8E1C, 0xEA0C4, 0xEA0F0)):
        raise ValueError("Unexpected reading on a people editor card")
    if word(0xEB414) != 0x3406005A or word(0xEB440) != 0x34090060:
        raise ValueError("Trainer trait rows and frame are misaligned")
    for at, text in ((0x4674AC, b"%d-"), (0x4674B4, b"%d-%d"), (0x467A04, b"%d-%dm")):
        if not elf.startswith(text + b"\0", at):
            raise ValueError(f"Incorrect editor range at {at:#x}")
    data = next(extract(disc, [entries(disc)[305]]))[1]
    sprites = list(editor_ability_sprites(data))
    if len(sprites) != 36:
        raise ValueError("Incomplete editor ability atlas")
    for signature, y, w, h, first, pixels, tail, palette, x, stride in sprites:
        if struct.pack("<I6H", signature, y, w, h, first, x, stride) not in elf or pixels not in elf:
            raise ValueError(f"Missing ability texture {signature:x} at {x//16},{y//16}")
    print("Checked the people editor, name prompts, both ability panels, 30 choices and four grades.")


def check_farm_endings(elf, old, pooled):
    for table in (0x48CB9C, 0x48CF98, 0x48FC70):
        if [pooled(elf, table + i) for i in (0, 4)] != ["Ranch", "Farm"]:
            raise ValueError(f"Wrong farm ending choices at {table:#x}")
    for site, label in ((0x467898, b"Ranch"), (0x4678A0, b"Farm"),
                        (0x4678AC, b"Stallion"), (0x4678B8, b"Stud"),
                        (0x46AB58, b"Ranch"), (0x46AB60, b"Farm")):
        if not elf.startswith(label + b"\0", site):
            raise ValueError(f"Unexpected farm ending at {site:#x}")
    for start, end in ((0x1EA57C, 0x1EA5BC), (0x212748, 0x212788),
                       (0x214878, 0x2148B8), (0x289E48, 0x289E88),
                       (0x4C388, 0x4C42C), (0x485D88, 0x485DC4)):
        if elf[start:end] != old[start:end]:
            raise ValueError(f"Changed shared suffix data or selection logic at {start:#x}")
    def word(site):
        return struct.unpack_from("<I", elf, site)[0]

    targets = set()
    for prompt, save in ((0x1EA624, 0x1EA690), (0x2127F4, 0x212888),
                         (0x214924, 0x2149B8), (0x289EF0, 0x289F5C)):
        for site, dest in ((prompt, prompt+0x24), (prompt+0x2C, save-4)):
            if word(site) >> 16 != 0x1000 or site + 4 + 4*(word(site) & 0xffff) != dest:
                raise ValueError(f"Farm reading prompt or keyboard reachable at {site:#x}")
        if (word(prompt+0x30) != (0x8FB10030 if prompt == 0x2127F4 else 0)
                or word(save-4) != 0x34040019 or word(save) >> 26 != 3
                or elf[save:save+4] == old[save:save+4]):
            raise ValueError(f"Unexpected automatic farm reading at {save:#x}")
        targets.add(word(save))
    if len(targets) != 1:
        raise ValueError("Inconsistent farm reading helpers")
    if elf[0x48AC6C:0x48ACF0] != old[0x48AC6C:0x48ACF0]:
        raise ValueError("The farm map marker or selection order changed")
    layout = json.loads((ROOT / "work/ui/ftx/farm-districts.json").read_text())
    for name, _, x, y, slot in layout["labels"]:
        left, top = struct.unpack_from("<II", elf, 0x48AC14+slot*8)
        if abs((left-35-11)*5/8+30-x) > 0.5 or abs((top-53)*5/8+11-y) > 0.5:
            raise ValueError(f"Misplaced district selection for {name}")
    print("Checked domestic farm endings, duplicate check, four reading skips and map positions.")


def check_finish(elf, pooled):
    from hd_dialogue import segoe_metrics
    if any(struct.unpack_from("<I", elf, site)[0] != 0x34050000 + x
           for site, x in ((0x3572FC, 108), (0x3576E4, 496))):
        raise ValueError("Unexpected Finish name or margin position")
    labels = [pooled(elf, 0x486064 + i * 4) for i in range(21)]
    if labels[3:5] != ["1/2 L", "3/4 L"] or labels[-2:] != ["Distanced", "Did Not Finish"]:
        raise ValueError(f"Unexpected Finish labels {labels}")
    advances, kern = segoe_metrics()
    for text in labels[:-2] + ["Dist.", "DNF"]:
        codes = [ord(c) - 32 for c in text]
        units = sum(advances[c] for c in codes)
        units += sum(4 * kern[c * 95 + n] for c, n in zip(codes, codes[1:]))
        if not text or units * 14 * 5 > 45 * 8192:
            raise ValueError(f"Finish margin needs compression at size 14: {text}")
    print("All 21 Finish margins and statuses fit at full width.")


def check_live_race(disc, elf, old):
    import race_commentary

    def word(at):
        return struct.unpack_from("<I", elf, at)[0]

    for at, value in ((0x46606C, b"%d"), (0x46686C, b"%d"), (0x478B24, b"%s%d"),
                    (0x472180, b"R%d"), (0x4721F8, b"Race"),
                    (0x472230, b"%s Cam"), (0x472248, b"Live"), (0x472250, b"%s Track"),
                      (0x472968, b"Favorite")):
        if not elf.startswith(value + b"\0", at):
            raise ValueError(f"Incorrect editor or race format at {at:#x}")
    for group in ((0x42469C, 0x426818, 0x311E8C, 0x379140), (0x2D8D0,), (0x1AE3C,),
                  (0x149C94, 0x14A14C, 0x287138, 0x2C828),
                  (0x4C1DC, 0x4C23C), (0x331788,), (0x331944,), (0x331F2C,), (0x3CCDE4,), (0x3643E0,),
                  (0x310F34, 0x3113CC), (0x33A208,),
                  (0x324EC0,), (0x309D3C,), (0x3568A4,), (0x357508, 0x357614, 0x3576CC),
                  (0x35733C, 0x3574A4, 0x3569D8, 0x356A70, 0x35772C),
                  (0x3573C4, 0x357408, 0x3568E8, 0x356940), (0x30A3AC, 0x30A55C),
                  (0x3CCEF4, 0x3CCF04, 0x357458, 0x3574B4, 0x3644E4, 0x3644F4),
                  (0xE19F0, 0xDAF38), (0xC8634, 0xC8720, 0xFC368, 0xFC458, 0xF9654, 0xF9714)):
        if len({word(at) for at in group}) != 1 or any(
                word(at) >> 26 != 3 or elf[at:at+4] == old[at:at+4] for at in group):
            raise ValueError(f"Unexpected live race or editor calls at {group}")
    if any(word(at) != 0x34050001 for at in (0xE1820, 0xFC248, 0x356988, 0x356A20)):
        raise ValueError("Missing Latin horse name selector")
    advances = ascii_advances()
    for text, origin, extent, following in (
        ("Turf 3200m", 0x3C01E4, None, 0x3C0278),
        ("Cloudy", 0x3C0278, 0x3C0284, 0x3C02DC),
    ):
        pixels = sum((advances[ord(ch)] * 8 + 5) // 10 for ch in text)
        gap = ((word(following) & 0xffff) - (word(origin) & 0xffff)) * 5 // 8 - pixels
        if gap < 4 or (extent and (word(extent) & 0xffff) * 5 // 8 < pixels):
            raise ValueError(f"Race header too narrow for {text}")
    rows = race_commentary.parse_rows(race_commentary.source_data(disc))
    # Each two-byte name reference can become 30 bytes plus color and reset.
    # The message begins at +0x3d2 and the next field starts at +0x500.
    longest = max(len(row) + 30 * row.count(b"\x02") for row in rows)
    if longest >= 0x500 - 0x3D2:
        raise ValueError(f"Live commentary could exceed its message buffer ({longest})")
    print(f"Checked editor, paddock, finish and {len(rows)} live commentary rows ({longest}/302 bytes).")


def check_paper_and_betting(elf, old):
    def word(at):
        return struct.unpack_from("<I", elf, at)[0]

    for at, number in ((0x466948, b"0"), (0x46694C, b"1")):
        if not elf.startswith(number + b"\0", at):
            raise ValueError(f"Non-Latin foal age at {at:#x}")
    # Every distance label must stop before the next field in the
    # 136-layout-unit column. Include the capital letter overhang.
    advances = ascii_advances()
    for name in ("Sprint", "Mile", "Middle", "Classic", "Long",
                 "Vers. (Short)", "Vers. (Mid)", "Vers. (Long)"):
        width = sum(advances[ord(c)] for c in name)
        if name.encode() + b"\0" not in elf or width + 4 > 136 * 5 // 8:
            raise ValueError(f"Invalid Distance Fit label {name!r} ({width}px)")
    for group in ((0x68BF8, 0xA17DC, 0x11A36C), (0x3D203C, 0x3D2070), (0x3D2090,),
                  (0x3CFCC8,), (0x3CFF18,), (0x3D26B0,),
                  (0x3D2714,), (0x3D3034, 0x3D305C), (0x3C94B0, 0x3C980C, 0x3D2700),
                  (0x3D2890, 0x3D2A70, 0x3D2AC4), (0x3D3A74, 0x3D3D7C),
                  (0x3D3A60, 0x3D3D68, 0x3D2FB4, 0x3D3020, 0x3D3048,
                   0x3D3484, 0x3D3574, 0x3D3700),
                  (0x3D2ADC,), (0x3D324C, 0x3D32A0), (0x3D34FC, 0x3D3688),
                  (0x34DC18,), (0x34DC2C, 0x34DC60), (0x34DC54,),
                  (0x34DC48, 0x356868), (0x34DCE0, 0xFFD50),
                  (0x357974, 0x357A54, 0x357BA8, 0x357C7C, 0x357D30,
                   0x357E1C, 0x357EB0, 0x357F48, 0x358054, 0x358100),
                  (0x357988, 0x357A68, 0x357BBC, 0x357C94, 0x357D44,
                   0x357E30, 0x357EC4, 0x357F5C, 0x35806C, 0x358114),
                  (0x3D34B0, 0x3D3528, 0x3D35A0, 0x3D36B4, 0x3D372C),
                  (0x3D34C4, 0x3D353C, 0x3D35B4, 0x3D36C8, 0x3D3740),
                  (0x3C94F8, 0x3C9854), (0x3EB4AC, 0x3EB4D4), (0x3DFD58,),
                  tuple(0x3EB524 + i*36 for i in range(8))):
        if len({word(at) for at in group}) != 1 or any(
                word(at) >> 26 != 3 or elf[at:at+4] == old[at:at+4] for at in group):
            raise ValueError(f"Unexpected draw calls at {group}")
    if any(word(site) != expected for site, expected in (
            (0x34DC28, 0x00408025), (0x34DC30, 0x00402025),
            (0x34DC44, 0x00409025), (0x34DC78, 0x00402025))):
        raise ValueError("Interview must append at the end of each field")
    if any(word(site) != 0x34050001 for site in (0x3D202C, 0x3D2060, 0x3D2080)):
        raise ValueError("Missing Latin parent name selector")
    if any(word(site) != 0x34040000 for site in (0x3D3460, 0x3D364C)):
        raise ValueError("Paper pedigree facts still select vertical writing")
    for site in (0x3D3494, 0x3D350C, 0x3D3584, 0x3D3698, 0x3D3710):
        if (word(site) != word(0x3D2870) or word(site + 8) != 0x00409825 or
                word(site + 0x34) != 0x02603825):
            raise ValueError(f"Paper pedigree label truncated at {site:#x}")
    for label in (b"Dam's Win", b"Sire's Top Foal", b"Sire's Win", b"Next horse    #"):
        if label + b"\0" not in elf:
            raise ValueError(f"Missing Paper label {label}")
    if len({word(at) for at in (0x3D203C, 0x3D2090, 0x3D2714, 0x3D3034)}) != 4:
        raise ValueError("Paper needs separate dam, sire, runner and key positions")
    if any(word(at) != 0x02802825 for at in (0x3D3028, 0x3D3054)):
        raise ValueError("Both Paper title lengths must use the key's left edge")
    if any(word(at) != 0x02402025 for at in (0x3CFCCC, 0x3CFF1C)):
        raise ValueError("Paper setup and input hooks need the active sheet in a0")
    if any(word(site) != 0x00403825 for site in (0x3D2894, 0x3D2A74, 0x3D2AC8)):
        raise ValueError("Paper surname draw calls must use the full lookup result")
    # The Paper uses six separate draws, including a second set for fields
    # with fewer than nine runners. Check the installed page and UV keys.
    for signature, width, height, cells in (
        (3979620231, 200, 15, [(0, y) for y in (0, 15, 30, 45)]),
        (35596493, 130, 60, [(0, 16), (130, 16)]),
    ):
        for x, y in cells:
            key = struct.pack("<I6H", signature, y * 16 + 8, width, height, width, x * 16 + 8, 9)
            if elf.count(key) != 1:
                raise ValueError(f"Missing or ambiguous Paper pick label at {x},{y}")
    grids = json.loads((ROOT / "work/ui/ftx/bet-marks.json").read_text(encoding="utf8"))
    for page, copies in zip("23456", (3, 2, 4, 1, 3)):
        numbers, stakes = [], 0
        for x, y, count, first in grids[page]:
            if first:
                numbers.extend(range(first, first + count))
            else:
                stakes += count
            if x < 9 or x + 20*(count-1) + 9 > 736 or not 11 <= y <= 237:
                raise ValueError(f"Mark outside betting slip {page}")
        if numbers != list(range(1, 19))*copies or stakes != 8:
            raise ValueError(f"Missing selections on betting slip {page}")
    print("Checked foal ages, distance labels, Paper, both odds columns and five betting slips.")


def check_silks(elf, segments, labels):
    """Check the two installed preview tables and the actual width instructions."""
    advances = ascii_advances()
    seen = set()
    for name, table, count, size_at in (
        ("body", 0x491700, 21, 0x2B4BD8),
        ("sleeve", 0x491754, 20, 0x2B4CE0),
    ):
        sizes = [struct.unpack_from("<H", elf, size_at + off)[0] for off in (-4, 0, 8)]
        limit = struct.unpack_from("<H", elf, size_at + 36)[0] * 5 // 8
        if sizes != [12, 7, 12] or limit != 62:
            raise ValueError(f"Unexpected {name} preview geometry")
        words = []
        for ptr in struct.unpack_from(f"<{count}I", elf, table):
            s = next(s for s in segments if s[0] == 1 and s[2] <= ptr < s[2] + s[4])
            pos = ptr - s[2] + s[1]
            text = elf[pos:elf.index(0, pos)].decode("ascii")
            words.append(text)
            seen.add(text)
        if len(set(words)) != count or words[0] != "Plain":
            raise ValueError(f"Missing or repeated {name} pattern")
        maximum = max(sum((advances[ord(c)] * sizes[1] + 5) // 10 for c in word) for word in words)
        if maximum > limit - 2:
            raise ValueError(f"Pattern too wide for {name} preview")
        print(f"Checked {count} {name} patterns. Maximum width {maximum}/{limit} pixels.")
    if seen != {v for k, v in labels.items() if 0x46D418 <= int(k, 16) <= 0x46D4D8}:
        raise ValueError("Incomplete pattern tables")


def check_horse_cards(disc, elf, old):
    from archive import entries, extract
    from race_names import INDEX, parse_race_names

    def word(at):
        return struct.unpack_from("<I", elf, at)[0]

    # Compare the actual short-name directory against available column space.
    # The stored full names should still be available to other screens.
    _, data = next(extract(disc, [entries(disc)[INDEX]]))
    rows = parse_race_names(data)
    folder = ROOT / "work/translation/en"
    originals = json.loads((folder / "race-names.en.json").read_text(encoding="utf8"))
    forms = json.loads((folder / "results-races.en.json").read_text(encoding="utf8"))
    if any(row["jp"] != originals[str(row["id"])] for row in rows):
        raise ValueError("Race directory changed outside display code")
    if any(label.encode("ascii") + b"\0" not in elf for label in forms.values()):
        raise ValueError("Missing compact race caption in executable")
    for group in ((0xD71A0, 0xD721C, 0xDF63C, 0xE06DC),
                  (0xD7460, 0xDF844, 0x298BC8, 0xD93BC, 0xE1110, 0x2BA344, 0x2BA3BC,
                   0x2A3D30, 0x2A5C38, 0x2A63D4, 0xDBD14, 0xDE7B0),
                  (0xD884C, 0xD9434, 0xE11A4, 0x2B10D4, 0x2BA414, 0x2BA48C, 0x2BFF4C,
                   0x2A5C8C, 0x2A6428)):
        if len({word(at) for at in group}) != 1 or word(group[0]) >> 26 != 3:
            raise ValueError(f"Different card lookups at {group}")
    advances = ascii_advances()
    for at in (0xD82B0, 0x31F80, 0x34528, 0xD721C, 0xDF63C, 0xE06DC):
        if word(at) >> 26 != 3 or elf[at:at + 4] == old[at:at + 4]:
            raise ValueError(f"Missing horse card or farm dialogue lookup at {at:#x}")
    if b"Not yet stabled\0" not in elf:
        raise ValueError("Missing English Results placeholder")
    if word(0x34528) != word(0xE1D50):
        raise ValueError("Farm introduction and foal card must use the same horse name")
    trainer = "Miho / Takayoshi Nidera"
    if sum((advances[ord(c)] * 9 + 5) // 10 for c in trainer) > (word(0xD7214) & 0xffff) - 3:
        raise ValueError("Stable row cannot fit the trainer at normal body spacing")
    for at, size in ((0xD7474, 10), (0xDF858, 10), (0xD93D0, 7), (0xE1124, 7),
                     # The rotation grid has 92 pixels after padding. Its
                     # dynamic fitter can step down from 7 to 6 at fixed height.
                     (0x2A3D44, 7), (0x2A5C4C, 6), (0x2A63E8, 6), (0xDBD28, 6)):
        available = (word(at) & 0xffff) - 3
        widest = max(sum((advances[ord(c)] * size + 5) // 10 for c in forms.get(s, s))
                     for s in (row["jp"] for row in rows[1::2]))
        if widest > available:
            raise ValueError(f"Race captions use {widest}/{available} pixels at {at:#x}")
    # The meeting popup reserves 20 pixels for the grade and fits the
    # title to 70 pixels. Check the narrowest acceptable horizontal step.
    for row in rows[1::2]:
        text = forms.get(row["jp"], row["jp"])
        if sum((advances[ord(c)] * 4 + 5) // 10 for c in text) > 70:
            raise ValueError(f"Meet card needs a shorter title for {text}")
    print(f"Checked {len(rows)//2} race captions on horse, rotation and meet cards.")


def check_tactics_header(disc, elf, segments):
    from archive import entries, extract
    from hd_ui import fingerprint, LOAD_BASE, texture_pages

    def installed(address, length):
        offset = address - LOAD_BASE
        for kind, start, base, _, size, *_ in segments:
            if kind == 1 and base <= offset <= base + size - length:
                pos = start + offset - base
                return elf[pos:pos+length]
        raise ValueError("Tactics texture outside the loaded segments")

    _, page = next(extract(disc, [entries(disc)[407]]))
    signature = fingerprint(page, texture_pages(page)[0])
    tiles = []
    for v, width in ((8, 226), (296, 132)):
        key = struct.pack("<I6H", signature, v, width, 18, width, 8, 9)
        if elf.count(key) != 1:
            raise ValueError(f"Missing or duplicate tactics header at V={v}")
        pixels, _, clut = struct.unpack_from("<3I", elf, elf.index(key)+16)
        tiles.append((installed(pixels, 512*64), installed(clut, 1024)))
    spec = json.loads((ROOT / "work/ui/ftx/tactics-header.json").read_text(encoding="utf8"))
    for name, (_, (x, y, w, h)) in spec["labels"].items():
        tile, palette = tiles[x >= 452]
        x %= 452
        indices = [tile[j*512+i] for j in range(y,y+h) for i in range(x,x+w)]
        values = [sum(palette[k*4:k*4+3]) for k in indices]
        if max(values) - min(values) < 360 or len(set(indices)) < 5:
            raise ValueError(f"Missing or low-contrast tactics label {name}")
    print("Checked both installed tactics sprites and label contrast.")


def check(disc, original):
    old, elf = original.read(EBOOT), disc.read(EBOOT)
    check_horse_cards(disc, elf, old)
    check_farm_panels(disc, elf)
    check_paper_and_betting(elf, old)
    check_live_race(disc, elf, old)
    check_editor(disc, elf, old)
    for at, expected in (
        (0x465D50, b"%d-%dm"), (0x465FA0, b"%d yo"), (0x466258, b"yo"),
        (0x46628C, b"%d"), (0x466294, b"%d"), (0x4662A4, b"(Rep. %s)"),
        (0x4662B4, b"%d"), (0x4662C4, b"%d"), (0x4662D4, b"%s / %s"),
        (0x46B218, b"Funds"), (0x46B224, b"%d"), (0x46D574, b"M%d W%d"),
        (0x46D598, b"%d %s"), (0x46C3D4, b"%d/%d"), (0x46C3DC, b"%d"),
        (0x46C3E8, b"%d-%dm"), (0x46CED8, b"%d wk"), (0x46CEE0, b"---"),
    ):
        if not elf.startswith(expected + b"\0", at):
            raise ValueError(f"Unexpected installed profile or schedule label at {at:#x}")
    for at in (0x17C70, 0x17C90):
        if struct.unpack_from("<I", elf, at)[0] != 0x34A50002:
            raise ValueError("Name editor has no Latin keyboard")
    if struct.unpack_from("<I", elf, 0x191D8)[0] != 0x34060001:
        raise ValueError("Voice candidates do not use the Latin name field")
    if struct.unpack_from("<I", elf, 0x191EC)[0] != 0x34080000:
        raise ValueError("Voice candidates still stretch short words")
    for at in (0x36478, 0x36494, 0x364B8, 0x364DC, 0x36500):
        call, = struct.unpack_from("<I", elf, at)
        if call >> 26 != 3 or elf[at:at+4] == old[at:at+4]:
            raise ValueError(f"Missing trainer dialogue lookup at {at:#x}")
    clubs = json.loads((ROOT / "work/translation/en/owner-clubs.en.json").read_text(encoding="utf8"))
    if len(clubs) != 7 or any(value.encode("ascii") + b"\0" not in elf for value in clubs.values()):
        raise ValueError("Missing corporate owner names")
    sites = (0xD7150, 0xDE378, 0xDF58C, 0xE0620, 0xFF2F4, 0x100A74, 0x108B0C)
    owners = {struct.unpack_from("<I", elf, site)[0] for site in sites}
    if len(owners) != 1 or next(iter(owners)) >> 26 != 3 or elf[0xD7150:0xD7154] == old[0xD7150:0xD7154]:
        raise ValueError("Horse cards and lists must share the English owner lookup")
    print("Checked seven company names and owner calls, five trainer lookups, four naming options and 18 display formats.")
    check_manager_contracts(elf, old)
    for start, end in ((0x474910, 0x4749E0), (0x4752D8, 0x475440), (0x4830F0, 0x483280)):
        if old[start:end] != elf[start:end]:
            raise ValueError(f"Changed dispatch or password data at {start:#x}")
    from versus_ui import versus_keys, versus_header
    keys = versus_keys()
    keyboard = set()
    for site in range(0x4830F0, 0x483280, 4):
        ptr = struct.unpack_from("<I", elf, site)[0] + TEXT_FILE_START
        if elf[ptr]:
            keyboard.add(elf[ptr:ptr+2].decode("cp932"))
    alphabet = elf[0x475388:0x47540C].decode("cp932")
    if set(keys) != keyboard or len(set(alphabet)) != 66 or set(alphabet) - keyboard:
        raise ValueError("Versus key map does not cover the original keys and output alphabet")
    table = bytes(map(int, versus_header().split(",")))
    if table not in elf:
        raise ValueError("Missing Versus display map")
    inverse = {value: key for key, value in keys.items()}
    for key in keyboard:
        lead, trail = key.encode("cp932")
        mapped = chr(table[trail - 0x40]) if lead == 0x83 else str(trail - 0x4F)
        if inverse.get(mapped) != key:
            raise ValueError("Versus key cannot be entered uniquely")
    for site in (0x17EA4, 0x19EF4, 0x3B4B7C, 0x425370):
        if elf[site:site+4] == old[site:site+4]:
            raise ValueError(f"Missing Versus display call at {site:#x}")
    print("Checked all 81 Versus keys and 66 output characters without changing stored codes.")
    data = string_references(old)
    code = code_references(old)
    alternatives = {lo: highs for lo, highs in branch_loads(old)}
    for lo, highs in alternatives.items():
        if (len({old[h:h+4] for h in highs}) == 1 and
                len({elf[h:h+4] for h in highs}) != 1):
            raise ValueError(f"Different upper addresses on alternate branches at {lo:#x}")
    header, = struct.unpack_from("<I", elf, 28)
    size, count = struct.unpack_from("<HH", elf, 42)
    segments = [PROGRAM.unpack_from(elf, header + n * size) for n in range(count)]
    check_tactics_header(disc, elf, segments)
    series = []
    for group in ("versus", "racing-news", "extended-ui", "press", "weekly", "race-day", "season"):
        path = ROOT / f"work/translation/en/{group}.en.json"
        catalog = json.loads(path.read_text(encoding="utf8"))
        references = relocated = 0
        for key, label in catalog.items():
            offset = int(key, 16)
            pointers = [struct.unpack_from("<I", elf, p)[0]
                        for p in data.get(offset - TEXT_FILE_START, ())]
            for hi, lo in code.get(offset, ()):
                upper, = struct.unpack_from("<H", elf, hi)
                lower, = struct.unpack_from("<h", elf, lo)
                address = (upper << 16) + lower
                # hd_console_font gives the profile its own expanded record
                # format. Check both branch paths before testing the short form.
                if (offset, hi, lo) == (0x465DE8, 0xD6A3C, 0xD6A58):
                    segment = next(s for s in segments if s[0] == 1 and s[2] <= address < s[2] + s[4])
                    pos = segment[1] + address - segment[2]
                    if (elf[0xD6A30:0xD6A34] != elf[hi:hi + 4] or
                            elf[pos:elf.index(0, pos)] != b"Starts %d Wins %d"):
                        raise ValueError("Wrong expanded profile record")
                    references += 1
                    continue
                pointers.append(address)
                references += len(alternatives.get(lo, [hi])) - 1
            if len(set(pointers)) != 1:
                raise ValueError(f"Missing or inconsistent references for {key}")
            references += len(pointers)
            address = pointers[0]
            segment = next(s for s in segments if s[0] == 1 and s[2] <= address < s[2] + s[4])
            pos = segment[1] + address - segment[2]
            relocated += pos != offset
            value = elf[pos:elf.index(0, pos)]
            previous = old[offset:old.index(0, offset)]
            if key == "475f8c":
                previous = previous.replace(b"%2d", b"%d")
            if key in ("465b48", "46c3c4", "46d660", "46d220", "46d268", "46d278", "46d280", "46d288",
                       "472f38", "478b44"):
                previous = previous.replace(b"%y", b"%d")
            if value != label.encode("ascii") or FORMATS.findall(value) != FORMATS.findall(previous):
                raise ValueError(f"Wrong installed text or format for {key}")
            if 0x475440 <= offset < 0x475644:
                series.append(label)
        print(f"{group} has {len(catalog)} labels, {references} references and {relocated} relocated strings.")
        if group == "season":
            check_purchase(disc, catalog)
            check_tack(disc)
            check_silks(elf, segments, catalog)

    from meet_ui import presets
    def pooled(data, site):
        address, = struct.unpack_from("<I", data, site)
        segment = next(s for s in segments if s[0] == 1 and s[2] <= address < s[2] + s[4])
        at = segment[1] + address - segment[2]
        return data[at:data.index(0, at)].decode("ascii")

    check_news_tabs(elf, old, pooled)
    check_farm_endings(elf, old, pooled)
    check_finish(elf, pooled)
    short = dict(presets())
    for table, count in ((0x4865D0, 9), (0x486608, 9), (0x486630, 7)):
        for site in range(table, table + count * 4, 4):
            expected = short[pooled(old, site)]
            if pooled(elf, site) != expected or len(expected) > 18:
                raise ValueError(f"Invalid rotation preset at {site:#x}")
    if [pooled(elf, site) for site in (0x485EF8, 0x485EFC)] != ["Turf", "D"]:
        raise ValueError("Changed shared surface names")
    if [pooled(elf, site) for site in (0x48E140, 0x48E144, 0x48E148)] != ["In", "Draw", "Out"]:
        raise ValueError("Unexpected weekly entry statuses")
    for site, reference in ((0x25162C, 0x2C1444), (0x251708, 0x2C161C),
                            (0x29E760, 0x2C161C), (0xDE088, 0x1007D4),
                            (0xDE378, 0x100A74), (0xDE178, 0x2C18E4),
                            (0xDE1B8, 0x2C18E4), (0xDE6D4, 0x25162C),
                            (0xDD578, 0x25162C), (0xDD168, 0x25162C), (0xDD7B4, 0xDE088),
                            (0x3DDD30, 0x25162C), (0x3DDFB8, 0x251708),
                            (0x3DDFC8, 0x251708), (0xDA754, 0xE1E70),
                            (0xDE860, 0x101C10), (0xDB744, 0x101C10),
                            (0xDA60C, 0x101C10), (0xDA634, 0x101C10)):
        call = elf[site:site+4]
        if call == old[site:site+4] or call != elf[reference:reference+4]:
            raise ValueError(f"Entry and detail lookups disagree at {site:#x}")
    # The PRX loader still relocates the old six-byte copy call. Ensure
    # the branch skips its delay slot and the pointer is passed in t1.
    if (struct.unpack_from("<3I", elf, 0x3DDFD4) != (0x02004825, 0x10000003, 0x00004025)
            or elf[0x3DDFE0:0x3DDFE8] != old[0x3DDFE0:0x3DDFE8]):
        raise ValueError("Invalid tactics surname handoff")
    for at, label in ((0x465B24, b"%d"), (0x465FA8, b"%d/%d"), (0x465FBC, b"Sire Rank"),
                      (0x465FD0, b"%d"), (0x465FD8, b"%d"), (0x465FE0, b"%d"),
                      (0x465FE8, b""), (0x466014, b"%d"), (0x46601C, b"%s%d"), (0x46602C, b"%d.%d"),
                      (0x46624C, b"%d"), (0x479690, b"%d"), (0x479698, b"%s%d")):
        if not elf.startswith(label + b"\0", at):
            raise ValueError(f"Unexpected horse card or tactics label at {at:#x}")
    if (struct.unpack_from("<I", elf, 0x27D9D0)[0] != 0x34050037 or
            pooled(elf, 0x48242C) != "Switch Selection" or pooled(elf, 0x48237C) != "Select Trait"):
        raise ValueError("Auto Advance and the jockey editor need separate prompts")
    lines = json.loads((ROOT / "work/translation/en/stallion-names.en.json").read_text(encoding="utf8"))
    if len(lines["sire_lines"]) != 60 or any(
            name.encode("ascii") + b"\0" not in elf for name in lines["sire_lines"]):
        raise ValueError("Missing English sire lines")
    print("Checked weekly entries, foal lookups, Auto Advance prompt and 60 sire lines.")
    for offset, tokens in ((0x46D714, [b"%02d", b"%d", b"%s"] + [b"%d"] * 4),
                           (0x46D738, [b"%s", b"%s", b"%d", b"%d"]),
                           (0x46D6E0, [b"%d", b"%d"]), (0x46D96C, [b"%s", b"%d"])):
        template = elf[offset:elf.index(0, offset)]
        if not template.isascii() or FORMATS.findall(template) != tokens:
            raise ValueError(f"Invalid race card format at {offset:#x}")
    print("Checked rotation preset lengths and race card arguments.")
    tracks = parse_names(source_data(disc)[1])
    advances = ascii_advances()
    for at, value in ((0x4732DC, b"Autumn Distance"), (0x473308, b"Autumn Sprints"),
                      (0x47332C, b"Autumn Dirt"), (0x4740B0, b"%s%d")):
        if elf[at:elf.index(0, at)] != value:
            raise ValueError(f"Unexpected weekly label at {at:#x}")
    widths = [struct.unpack_from("<H", elf, at)[0] for at in
              (0x38F810, 0x38F814, 0x38F81C, 0x38F824, 0x38F82C, 0x38F834)]
    if sum(widths) != 506:
        raise ValueError(f"Changed the total width of the probables table {widths}")
    for label, cell in zip(("Pick", "Horse", "S/A", "Wt", "Jockey", "Base Purse"), widths, strict=True):
        pixels = sum((advances[ord(c)] * 6 + 5) // 10 for c in label)
        if pixels > (cell - 16) * 5 // 8:
            raise ValueError(f"News heading {label} does not fit at 12/6/12")
    print("All six probables headings fit at 12/6/12.")
    for kind, words, expected, width_at, size_at in (
        ("tracks", tracks, 62, 0x3A71C8, 0x3A71A0),
        ("series", series, 32, 0x3B767C, 0x3B7638),
    ):
        width = struct.unpack_from("<H", elf, width_at)[0] - 3
        narrow, = struct.unpack_from("<H", elf, size_at)
        # Mirror vwf.install and the reserved margin in hd_fit_stallion_font.
        measured, name = max((sum((advances[ord(c)] * narrow + 5) // 10 for c in word), word)
                             for word in words)
        if len(words) != expected or narrow != 8 or measured > width:
            raise ValueError(f"Check {kind} size and count. {name} uses {measured}/{width} pixels.")
        print(f"All {len(words)} {kind} fit. Widest is {name} at {measured}/{width} pixels.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iso", type=Path)
    parser.add_argument("--base", type=Path, default=ROOT / "work/source/v0424-segoe-reviewed.iso")
    options = parser.parse_args()
    check(Disc(options.iso), Disc(options.base))
