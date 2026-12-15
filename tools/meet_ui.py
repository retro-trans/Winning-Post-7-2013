"""Race calendar, race card and rotation fixes for the reviewed PSP executable."""

import json
import struct

from game_image import ROOT


def presets():
    folder = ROOT / "work/translation/en"
    original = json.loads((folder / "ui.en.json").read_text(encoding="utf8"))
    short = json.loads((folder / "meet-grid.en.json").read_text(encoding="utf8"))["presets"]
    for key, label in short.items():
        if not label.isascii() or not 0 < len(label) < 19:
            raise ValueError(f"Invalid rotation preset {key}")
        yield original[key], label


def preset_header():
    # IDs are in Japan, US and Europe order. Several names have identical
    # first 19 bytes, so only use a slot-specific match for those entries.
    pairs = list(presets())
    mapping = {**dict(enumerate(range(9))), **dict(enumerate(range(9, 18), 20)),
               **dict(enumerate((1, 2, 3, 5, 6, 7, 18), 40))}
    return "\n".join(f'[{i}] = {{"{pairs[k][0][:19]}", "{pairs[k][1]}"}},'
                     for i, k in mapping.items())


def patch_meet_ui(elf, symbols, load_base, segment):
    # The base translation pools suffixes, including "Turf" inside an
    # older mares preset. Only redirect the three stock preset tables.
    short = dict(presets())
    addresses = {}
    for table, count in ((0x4865D0, 9), (0x486608, 9), (0x486630, 7)):
        for site in range(table, table + count * 4, 4):
            address, = struct.unpack_from("<I", elf, site)
            at = address - segment[2] + segment[1]
            label = short[elf[at:elf.index(0, at)].decode("ascii")]
            if label not in addresses:
                addresses[label] = len(elf) - segment[1] + segment[2]
                elf.extend(label.encode("ascii") + b"\0")
            struct.pack_into("<I", elf, site, addresses[label])
    if set(addresses) != set(short.values()):
        raise ValueError("Unexpected rotation preset tables")
    elf.extend(bytes(-len(elf) % 4))

    def replace(site, old, new):
        if struct.unpack_from("<I", elf, site)[0] != old:
            raise ValueError(f"Unexpected meet instruction at {site:#x}")
        struct.pack_into("<I", elf, site, new)

    def hook(stock, symbol, *sites):
        for site in sites:
            replace(site, 0x0C000000 | ((stock - 0xC0) >> 2),
                    0x0C000000 | ((symbols[symbol] - load_base) >> 2))

    def ori(site, reg, old, new):
        instruction = 0x34000000 | reg << 16
        replace(site, instruction | old, instruction | new)

    # Normalize Latin keyboard cells at display time, including older saves.
    # Both native text loops skip bytes according to the original string.
    hook(0x4244A4, "hd_display_glyph", 0x42469C, 0x426818, 0x311E8C, 0x379140)
    hook(0x424538, "hd_caption_advance", 0x149C94, 0x14A14C, 0x287138, 0x2C828)
    hook(0x3F98C8, "hd_dialogue_format", 0x2D8D0)
    hook(0x17AB4, "hd_name_cursor", 0x1AE3C)

    # Jockey G1 wins. Reserve the right end of the bar for age and sex.
    hook(0x1D030, "hd_stallion_text", 0xE6EA0)
    ori(0xE6E74, 5, 20, 16)
    ori(0xE6E80, 7, 20, 16)
    ori(0xE6E90, 5, 292, 266)
    ori(0xE6E94, 6, 16, 21)
    ori(0xE6E98, 7, 105, 124)
    for site in (0xE6F0C, 0xE6F38):
        ori(site, 6, 10, 7)

    # Koei Sports, Leading Owners and Breeders. Both totals are in 10,000
    # yen. Start the formatted value six units inside the purse column.
    hook(0x1D7E0, "hd_panel_money", 0x376480, 0x374610)
    for site in (0x376458, 0x3745E8):
        ori(site, 6, 6, 8)
    replace(0x376464, 0x26130010, 0x26130006)
    replace(0x3745F4, 0x26150010, 0x26150006)

    # Preserve the two different endings in the domestic farm confirmation
    # and later name displays. The saved suffix ID stays unchanged.
    hook(0x5C56C, "hd_farm_display_name", 0x4C1DC, 0x4C23C)

    # After accepting the domestic farm name, close the conversation normally
    # and skip the second keyboard. Keep both relocated calls in place.
    for prompt, save in ((0x1EA624, 0x1EA690), (0x2127F4, 0x212888),
                         (0x214924, 0x2149B8), (0x289EF0, 0x289F5C)):
        replace(prompt, 0x3405A4DC, 0x10000008)  # B42.204 -> dialogue close
        setup = prompt + 0x2C
        startup = prompt in (0x2127F4, 0x214924)
        replace(setup, 0x02002025 if startup else 0x27B10010,
                0x10000000 | ((save - 4 - setup - 4) // 4))
        # One introduction restores the next portrait ID inside the skipped block.
        replace(setup + 4, 0x3405000A if startup else 0x02202025,
                0x8FB10030 if prompt == 0x2127F4 else 0)
        hook(0x4C328, "hd_auto_farm_reading", save)

    # Active map captions use 60 native pixels. hd_draw grows each 38px
    # cell to the left by 35 layout units. Keep the marker table untouched.
    layout = json.loads((ROOT / "work/ui/ftx/farm-districts.json").read_text())
    old_xy = [(104,250), (203,214), (276,188), (302,216), (333,241), (371,265),
              (393,284), (459,321), (420,305), (506,338), (467,265)]
    for _, _, x, y, slot in layout["labels"]:
        site = 0x48AC14 + slot * 8
        replace(site, old_xy[slot][0], 11 + round((x - 30) * 1.6) + 35)
        replace(site + 4, old_xy[slot][1], 53 + round((y - 11) * 1.6))

    # Farm construction and fully upgraded facilities share the upkeep
    # column. The description has three rows and a separate, wider column.
    hook(0x1D7E0, "hd_panel_money", 0x28A7A4, 0x28A7D8, 0x28A8B4, 0xEBBDC, 0xEBC0C)
    ori(0x28A600, 6, 10, 7)
    for site in (0x28A814, 0x28A8F0):
        ori(site, 5, 401, 364)

    # Club report. Keep the credit and debit paths at the same origin.
    for site in (0xEBB64, 0xEBB80, 0xEBBD4, 0xEBC00, 0xEBC30,
                 0xEBC68, 0xEBC90, 0xEBCB8, 0xEBCE0):
        ori(site, 5, 406, 428)
    hook(0x1CF5C, "hd_club_name", 0xEBB6C, 0xEBB88)
    hook(0x1D030, "hd_stallion_text", 0xEBC40)
    ori(0xEBC38, 7, 128, 112)

    # Breeding comparison. The original 1E230 call scales layout units
    # by 5/8. The fitted draw takes the width directly in screen pixels.
    hook(0x3F98F0, "hd_format_stud_fee", 0x285088, 0x285358)
    hook(0xA238C, "hd_pairing_growth", 0xDCDA4, 0x2851F0, 0x28544C)
    for title, stats in ((0x284FBC, 0x2851AC), (0x2852BC, 0x285408)):
        hook(0x1E230, "hd_stallion_text", title)
        ori(title - 8, 7, 180, 89)
        ori(title + 0x3C, 5, 514, 476)
        ori(title + 0x68, 5, 560, 534)
        ori(stats + 0x20, 5, 251, 257)
        ori(stats + 0x80, 5, 521, 527)
        for i, (old, width) in enumerate(((90, 60), (60, 43), (40, 44), (40, 64))):
            site = stats + 0x30 * i
            hook(0x1E230, "hd_stallion_text", site)
            ori(site - 8, 7, old, width)
    ori(0x285094, 5, 196, 166)
    ori(0x28509C, 7, 80, 110)
    for site in (0x2845B0, 0x2845D0):
        ori(site, 7, 318, 315)

    # Active siblings and the two broodmare offspring lists normally
    # request kana even when a Latin spelling exists on the same record.
    hook(0x56308, "hd_farm_runner", 0xDE6D4, 0xDD578, 0xDD168)
    hook(0x1D030, "hd_stallion_text", 0xDE6F0, 0xDD594, 0xDD678,
         0xDD184, 0xDD72C, 0xDD7D0, 0xDD8B4, 0xBEF34)
    ori(0xDD724, 7, 30, 41)  # Class has room for "Debut" at the row size.
    hook(0x75914, "hd_results_race", 0xDBD14)
    hook(0x3F98F0, "hd_format_stud_fee", 0xDE860, 0xDB744, 0xDA60C, 0xDA634)
    for site in (0xDE6A0, 0xDBC18):
        ori(site, 5, 10, 16)
        ori(site + 4, 6, 7, 10)

    # Stallion and broodmare titles share the shoulder-button gutter.
    for title, age, coat in ((0xDA49C, 0xDA4D8, 0xDA50C), (0xDAD70, 0xDADAC, 0xDADE0)):
        ori(title, 7, 132, 116)
        ori(age, 5, 508, 484)
        ori(coat, 5, 560, 534)
    hook(0x4C1B0, "hd_auction_farm", 0xDA754)
    hook(0x1D030, "hd_stallion_text", 0xDA4A4, 0xDA714, 0xDA770, 0xDA7E8, 0xDA828, 0xDA868)
    hook(0x1D1D4, "hd_stallion_text", 0xDA594, 0xDA650, 0xDA7BC)
    for site in (0xDA3D0, 0xDA3F8, 0xDA420, 0xDA448):
        ori(site, 7, 492, 472)
    for site in (0xDA7AC, 0xDA7D8, 0xDA818, 0xDA858):
        ori(site, 5, 576, 556)
        ori(site + 8, 7, 30, 56)
    ori(0xDA680, 5, 10, 14)
    ori(0xDA684, 6, 6, 8)
    ori(0xDA68C, 7, 16, 14)
    ori(0xDA9B8, 5, 10, 14)
    ori(0xDA9BC, 6, 10, 8)
    ori(0xDA9C4, 7, 12, 14)
    ori(0xD4BCC, 5, 10, 14)
    ori(0xD4BD4, 6, 10, 8)
    ori(0xD4BDC, 7, 12, 14)
    ori(0xD4C24, 7, 165, 137)
    hook(0xA28FC, "hd_farm_grade", 0x44674, 0x44A24, 0x44BFC, 0x4484C)

    # Overseas Cards. Keep the year between status and the charm icon.
    ori(0xBEEF4, 6, 10, 12)
    ori(0xBE1EC, 5, 318, 303)
    ori(0xBE21C, 5, 432, 442)
    ori(0xBFCD0, 5, 434, 452)
    hook(0x426668, "hd_card_status", 0xBFCC4)

    # Tactics has a separate 92-byte entry cache. Use the live horse ID
    # already in s1 (also used for the ownership, sex and age checks).
    hook(0x35A860, "hd_farm_runner", 0x3DDD30)
    replace(0x3DDD34, 0x02A02825, 0x02202025)  # a0 = s1
    for i, old in enumerate((0x00022140, 0x00823023, 0x8FA50028, 0x00063080,
                             0x00C42023, 0x00854821, 0x25290004)):
        replace(0x3DDD38 + 4 * i, old, 0x00404825 if i == 0 else 0)  # t1 = v0
    ori(0x3DDD60, 7, 156, 100)
    hook(0x1E230, "hd_stallion_text", 0x3DDD64)
    # Draw the surname directly instead of copying three double-byte
    # characters. Keep both shoulder prompts clear of the surname.
    hook(0x5D0B4, "hd_weekly_jockey", 0x3DDFB8)
    hook(0x5CEB4, "hd_weekly_jockey", 0x3DDFC8)
    # The loader relocates the JAL at 3DDFE0. Branch over it so the
    # relocation still lands on the original instruction.
    replace(0x3DDFD4, 0x8FB10034, 0x02004825)  # t1 = s0
    replace(0x3DDFD8, 0x02002825, 0x10000003)  # b 3DDFE8
    replace(0x3DDFDC, 0x02202025, 0x00004025)  # t0 = 0
    ori(0x3DDFEC, 5, 507, 496)
    hook(0x1CF5C, "hd_stallion_text", 0x3DDFF4)
    replace(0x3DDFF8, 0x02203825, 0x34070026)  # 38 native pixels
    for left, right in ((0x3DD200, 0x3DD224), (0x3DE220, 0x3DE244),
                        (0x3DE6C4, 0x3DE6D4), (0x3DEB38, 0x3DEB48)):
        ori(left, 5, 339, 321)
        ori(right, 5, 493, 346)

    # The ten entry slots use different getters from the detail popups.
    hook(0x56308, "hd_farm_runner", 0x25162C)
    hook(0x5CEB4, "hd_weekly_jockey", 0x251708, 0x29E760)
    hook(0x1D030, "hd_stallion_text", 0x2A061C)
    hook(0x75914, "hd_results_race", 0x251608)
    for site, units, pixels in ((0x2515D4, 60, 39), (0x251600, 60, 39),
                                (0x251624, 140, 89), (0x251648, 180, 112),
                                (0x251724, 60, 40)):
        hook(0x1E230, "hd_stallion_text", site)
        replace(site - 8, 0x34070000 | units, 0x34070000 | pixels)
    replace(0x25154C, 0x34060006, 0x34060007)
    replace(0x251984, 0x3406000A, 0x34060007)
    # Use the general selection footer here. Entry 33 belongs to traits.
    replace(0x27D9D0, 0x34050021, 0x34050037)

    # Foal details and scrollable roster. The list already formats prices
    # with the common currency handler, so only convert the two panel values.
    hook(0x7365C, "hd_foal_name", 0xDE088, 0x1007D4, 0xDD7B4)
    # The active, retired and foal cards and their list views all receive
    # the same owner ID. Leave the separate player-name path alone.
    hook(0x6BE68, "hd_horse_owner", 0xD7150, 0xDE378, 0xDF58C, 0xE0620,
         0xFF2F4, 0x100A74, 0x108B0C)
    hook(0x1D030, "hd_stallion_text", 0xD716C, 0xDF5A8, 0xE063C)
    # Fit the whole "base / trainer" string before the stock renderer
    # can halve the advances. Keep the original right column clear.
    hook(0x1D030, "hd_stallion_text", 0xD721C, 0xDF63C, 0xE06DC)
    hook(0x1CF5C, "hd_before_stable", 0xD82B0)

    # Farm manager contracts. Match the row font to the 28-unit pitch,
    # and give the four grades their own aligned column within each cell.
    ori(0x1492D4, 5, 12, 14)
    ori(0x1492D8, 6, 9, 8)
    ori(0x1492E0, 7, 12, 14)
    ori(0x1493A0, 21, 127, 125)
    for i, site in enumerate((0x1492E4, 0x149304, 0x149324, 0x14934C)):
        ori(site, 17 if i < 3 else 16, 134 + 148*i, 156 + 148*i)
    for site in (0x1492F8, 0x149318, 0x149338, 0x149358):
        ori(site, 6, 340, 338)
    hook(0x1CF5C, "hd_manager_name", 0x149470)
    # B22.054 uses the family name twice, then the foal's display name.
    hook(0x43B40, "hd_manager_family", 0x31F80)
    hook(0x56610, "hd_foal_title", 0x34528)
    hook(0x3F98F0, "hd_format_stud_fee", 0x149528)
    hook(0x4C1B0, "hd_auction_farm", 0xDE3B0, 0xDE3F0)
    hook(0x4C1F4, "hd_stallion_farm", 0x100AC8, 0x100AF4)
    hook(0x3F98F0, "hd_format_stud_fee", 0xDE178, 0xDE1B8)
    hook(0x1D030, "hd_stallion_text", 0xDE0A4, 0xDE394, 0xDE3CC, 0xDE40C)
    hook(0x1D1D4, "hd_stallion_text", 0xDE194, 0xDE1D4)
    for site in (0xDE18C, 0xDE1CC):
        replace(site, 0x3407003E, 0x34070042)
    replace(0x488A08, 184, 144)  # Foal value
    replace(0x488A78, 224, 152)  # Sire
    replace(0x488C08, 224, 176)  # Stallion line
    replace(0x488C18, 192, 152)  # Annual earnings

    # Broodmare and stallion lists share the same distance column.
    hook(0xA2570, "hd_list_distance", 0x68BF8, 0xA17DC, 0x11A36C)
    hook(0xA238C, "hd_pairing_growth", 0x102098, 0x1020B0, 0x103240)

    # Real horse editor. Keep the original ID and sort key, but use
    # the Latin name field for both the header and the list.
    for site in (0xE1820, 0xFC248):
        replace(site, 0x0002282B, 0x34050001)
    for site in (0xE1810, 0xDAD58):
        ori(site, 7, 20, 16)
    hook(0x1D030, "hd_stallion_text", 0xE1840, 0xE1964, 0xE1990, 0xE19E0, 0xE1A30)
    for site in (0xE178C, 0xE17B4, 0xE17D4):
        ori(site, 7 if site == 0xE17B4 else 5, 492, 472)
    for site in (0xE1980, 0xE19D0, 0xE1A20):
        ori(site, 5, 576, 556)
        ori(site + 8, 7, 30, 56)
    hook(0xA2F30, "hd_editor_style", 0xE19F0, 0xDAF38)
    hook(0xA2410, "hd_editor_grade",
         0xC8634, 0xC865C, 0xC8684, 0xC86A8, 0xC86D4, 0xC86FC, 0xC8720,
         *range(0xF9654, 0xF9715, 32), *range(0xFC368, 0xFC459, 40),
         *[at + delta for at in range(0xF8E54, 0xF9035, 80) for delta in (0, 24)])
    ori(0xC85D8, 6, 6, 8)

    # People editor. Keep the original nodes for the game's refresh and
    # teardown code. Hide both parts of each reading like the jockey card.
    for label, reading in ((0xEB3AC, 0xEB3D8), (0xE8DEC, 0xE8E1C), (0xEA0C4, 0xEA0F0)):
        ori(label, 5, 272, 1024)
        ori(reading, 5, 356, 1024)
    hook(0x1D030, "hd_profile_text", 0xE8D28, 0xE8D5C, 0xE8ED0, 0xE9FB0, 0xEB228)
    ori(0xE8D20, 7, 97, 175)
    ori(0xEB220, 7, 105, 119)
    ori(0xEB238, 5, 12, 13)
    ori(0xEB244, 7, 12, 13)
    ori(0xEB23C, 6, 10, 8)
    ori(0xEB25C, 5, 524, 488)
    ori(0xEB260, 6, 28, 21)
    ori(0xEB294, 6, 28, 21)

    # Each label and value has a separately rounded row ordinate.
    # Use the previous row for both, including the owner and farm cards.
    def raise_row(site, reg, offset):
        load = 0x8FA00000 | reg << 16
        replace(site, load | offset, load | (offset - 4))

    for at in (0xEB2C8, 0xEB2EC, 0xEB314, 0xEB33C, 0xEB364):
        raise_row(at, 8, 4)
    for at in (0xEB464, 0xEB49C, 0xEB4D4, 0xEB50C, 0xEB544):
        raise_row(at, 17, 12)
    ori(0xEB414, 6, 118, 90)
    ori(0xEB440, 9, 124, 96)
    ori(0xEB45C, 7, 16, 12)
    ori(0xEB454, 6, 7, 8)
    # Keep the Roman grades on the label baseline with a gutter on both sides.
    for i, x in enumerate((322, 388, 460, 530, 600)):
        label, grade = 0xEB2D8 + i * 40, 0xEB47C + i * 56
        ori(label, 7, 272 + 70 * i, 270 + 70 * i)
        ori(grade, 5, x, (324, 394, 466, 535, 605)[i])
        replace(grade + 4, 0x02203025, 0x26260004)
    raise_row(0xE8E88, 6, 4)
    raise_row(0xE8EB0, 19, 28)
    raise_row(0xE8EE8, 6, 8)
    ori(0xE8F30, 10, 124, 95)
    for at, offset in zip((0xE9FE0, 0xEA004, 0xEA02C, 0xEA054, 0xEA07C), (4, 8, 12, 8, 12)):
        raise_row(at, 8, offset)
    for at, offset in zip((0xEA12C, 0xEA150, 0xEA17C, 0xEA1B0, 0xEA1E4), (28, 32, 36, 32, 36)):
        raise_row(at, 17, offset)
    hook(0xA28FC, "hd_farm_grade", 0xEA154, 0xEA188, 0xEA1BC, 0xEA1F0,
         0xEB470, 0xEB4A8, 0xEB4E0, 0xEB518, 0xEB550, 0x109668, 0x1096B8,
         0x109708, 0x109758, 0x109E3C, 0x109E58)

    # Use the game's translated prompt with a longer English field name.
    hook(0x3F98F0, "hd_jockey_prompt", 0x10CD58, 0x10CDA8)
    ori(0x1138C8, 6, 6, 8)
    # Increase contrast for unselected choices. Selected opacity stays at 128.
    for site in (0x113CAC, 0x113D34, 0x113D9C, 0x113E08, 0x113E74, 0x113EE0, 0x113F4C):
        ori(site, 6, 57, 75)

    # Paddock. s3 holds the runner ID before the age lookup.
    for site in (0x3C00B4, 0x3C01D4):
        ori(site, 11, 6, 8)
    ori(0x3C01E4, 5, 440, 410)  # Leave a gap before the weather.
    ori(0x3C020C, 6, 6, 8)
    # Shared paddock/results strip. Keep long venues clear of the race
    # number and reserve a complete word each for weather and going.
    ori(0x3BFFC8, 7, 48, 68)
    ori(0x3BFFEC, 6, 140, 68)
    ori(0x3C000C, 5, 72, 98)
    ori(0x3C0278, 5, 528, 514)
    ori(0x3C0284, 7, 24, 56)
    ori(0x3C02DC, 5, 576, 574)
    ori(0x3C02E8, 7, 24, 52)
    hook(0x1CF5C, "hd_paddock_name", 0x3CCDE4)
    replace(0x3CCDD8, 0x24E70004, 0x02603825)
    hook(0x5D0B4, "hd_weekly_jockey", 0x3CCEF4)
    hook(0x5CEB4, "hd_weekly_jockey", 0x3CCF04)
    hook(0x1D030, "hd_stallion_text", 0x3CCF24)
    ori(0x3CCE18, 6, 6, 8)
    ori(0x3CCEA4, 6, 6, 8)
    ori(0x3CCF1C, 7, 48, 50)

    # Parade inset before the start. Forward the original horse ID and
    # consume the rider surname directly instead of copying six bytes.
    hook(0x1D030, "hd_parade_runner", 0x3643E0)
    replace(0x3643DC, 0x34070064, 0x02603825)
    hook(0x5CEB4, "hd_weekly_jockey", 0x3644E4)
    hook(0x5CD60, "hd_weekly_jockey", 0x3644F4)
    hook(0x5D0B4, "hd_weekly_jockey", 0x364568, 0x331DFC)
    hook(0x3FA184, "hd_paper_name", 0x364508, 0x364578, 0x3574C8)
    hook(0x1CF5C, "hd_paper_cell", 0x36451C, 0x36458C)
    for site in (0x364520, 0x364590):
        replace(site, 0x03A03825, 0x00403825)
    ori(0x364414, 6, 6, 7)

    # Race introduction and two-column starting field.
    hook(0x426668, "hd_starting_field", 0x324EC0)
    hook(0x3F98F0, "hd_race_meeting", 0x309D3C)
    ori(0x309D50, 5, 48, 26)
    ori(0x309D54, 7, 64, 120)
    ori(0x309D7C, 6, 10, 8)
    ori(0x309DF0, 7, 32, 44)
    ori(0x309EF4, 5, 376, 342)
    ori(0x30B198, 6, 6, 8)
    hook(0x2C98, "hd_finish_label", 0x30A3AC, 0x30A55C)

    # Live commentary retains three rotating rows of 48 letter objects.
    # The lead-byte routine returns the wrap decision in v1. Advance
    # the pen in the draw helper and disable the stock 19.2-unit step.
    hook(0x3FA278, "hd_comment_wrap", 0x331788)
    replace(0x33178C, 0x02402025, 0x02002025)
    replace(0x33182C, 0x0093202A, 0x00602025)
    hook(0x425624, "hd_comment_letter", 0x331944)
    replace(0x331940, 0x00002825, 0x02002825)
    replace(0x331984, 0x3C044199, 0)
    replace(0x331988, 0x3484999A, 0x00002025)
    ori(0x331404, 6, 12, 8)
    ori(0x33140C, 7, 12, 13)
    hook(0x3FA238, "hd_comment_name", 0x331F2C)
    hook(0x310734, "hd_race_camera", 0x33A208)
    hook(0x310904, "hd_camera_caption", 0x310F34, 0x3113CC)
    for site in (0x310A08, 0x3114B0):
        ori(site, 6, 6, 8)

    # Finish table, winner panel and parents. Widths are native pixels.
    hook(0x56308, "hd_farm_runner", 0x356868, 0x3572BC)
    hook(0x425624, "hd_finish_winner", 0x3568A4)
    ori(0x3572FC, 5, 104, 108)  # clear the origin mark
    ori(0x3576E4, 5, 502, 496)  # align margins with the winning time
    hook(0x2C98, "hd_finish_row", 0x35733C, 0x3574A4, 0x3569D8, 0x356A70, 0x35772C)
    hook(0x1D7E0, "hd_finish_info", 0x3573C4, 0x357408, 0x3568E8, 0x356940)
    hook(0x5D0B4, "hd_weekly_jockey", 0x357458)
    hook(0x5CEB4, "hd_weekly_jockey", 0x3574B4)
    hook(0x425624, "hd_finish_rider", 0x357508, 0x357614, 0x3576CC)

    # Each payout is in tens of yen. Place loops over the paid runners,
    # while Wide uses three separate calls.
    for fmt, draw in ((0x357974, 0x357988), (0x357A54, 0x357A68),
                      (0x357BA8, 0x357BBC), (0x357C7C, 0x357C94),
                      (0x357D30, 0x357D44), (0x357E1C, 0x357E30),
                      (0x357EB0, 0x357EC4), (0x357F48, 0x357F5C),
                      (0x358054, 0x35806C), (0x358100, 0x358114)):
        hook(0x3F98F0, "hd_format_payout", fmt)
        hook(0x1CF5C, "hd_draw_payout", draw)

    # The rider interview menu used byte offsets 14 and 34 into a padded
    # Shift-JIS row. Use the end of each English field instead.
    hook(0x3FA158, "hd_post_rider", 0x34DC18)
    replace(0x34DC28, 0x02002025, 0x00408025)  # s0 = new row
    replace(0x34DC30, 0x02802825, 0x00402025)  # a0 = new row
    hook(0x3FA238, "hd_post_separator", 0x34DC2C, 0x34DC60)
    replace(0x34DC44, 0x00B09021, 0x00409025)  # s2 = end of rider
    hook(0x56308, "hd_farm_runner", 0x34DC48)
    hook(0x3FA158, "hd_post_horse", 0x34DC54)
    replace(0x34DC78, 0x00F02021, 0x00402025)  # a0 = end of horse
    hook(0x3F98F0, "hd_roster_finish", 0x34DCE0)
    for site in (0x356988, 0x356A20):
        replace(site, 0x00002825, 0x34050001)
    for site in (0x356998, 0x356A34):
        ori(site, 5, 384, 408)

    # Paper creates the columns from the highest number down to no. 1.
    # The parent calls have different origins in the original vertical layout.
    hook(0x3CE1F8, "hd_paper_setup", 0x3CFCC8)
    hook(0x3CECBC, "hd_paper_frame", 0x3CFF18)
    for site in (0x3D202C, 0x3D2060, 0x3D2080):
        replace(site, 0x00002825, 0x34050001)
    hook(0x56180, "hd_farm_runner", 0x3D2700, 0x3C94B0, 0x3C980C)
    hook(0x1CF5C, "hd_paper_dam", 0x3D203C, 0x3D2070)
    hook(0x1CF5C, "hd_paper_sire", 0x3D2090)
    hook(0x1CF5C, "hd_paper_origin", 0x3D26B0)
    hook(0x1CF5C, "hd_paper_runner", 0x3D2714)
    hook(0x1CF5C, "hd_paper_race", 0x3D3034, 0x3D305C)
    # Pass the left edge of the heading for both title lengths.
    replace(0x3D3028, 0x8FA50008, 0x02802825)
    replace(0x3D3054, 0x02402825, 0x02802825)
    hook(0x75914, "hd_results_race", 0x3D2FB4, 0x3D3020, 0x3D3048)
    hook(0x1D030, "hd_stallion_text", 0x3C94F8, 0x3C9854)
    for site in (0x49D2C4, 0x49D2C8, 0x49D2D0, 0x49D2D4):
        replace(site, 10, 0)  # Align the reporter names with Odds.
    ori(0x3C0510, 5, 158, 148)  # Race-day venue
    ori(0x3C0518, 7, 24, 36)
    ori(0x3C0534, 6, 8, 6)

    # Below the runner names, fit the surnames in the same columns.
    hook(0x5CEB4, "hd_weekly_jockey", 0x3D2860)
    hook(0x3FA184, "hd_paper_name", 0x3D2870)
    hook(0x3C2210, "hd_news_trainer", 0x3D2A50)
    hook(0x3C2310, "hd_owner_family", 0x3D2AA8)
    hook(0x1D7E0, "hd_paper_cell", 0x3D2890, 0x3D2A70, 0x3D2AC4)
    for site in (0x3D2894, 0x3D2A74, 0x3D2AC8):
        replace(site, 0x02204825 if site == 0x3D2894 else 0x00404825, 0x00403825)
    hook(0x3C3B0C, "hd_results_race", 0x3D3A60, 0x3D3D68)
    hook(0x1CF5C, "hd_paper_form", 0x3D3A74, 0x3D3D7C)

    # The alternative to two past starts is one pedigree fact in a 60x192
    # cell. Both record types use the stock vertical writing flag.
    hook(0x3D3380, "hd_paper_history", 0x3D2ADC)
    hook(0x1CF5C, "hd_paper_history_key", 0x3D324C, 0x3D32A0)
    for site in (0x3D3460, 0x3D364C):
        ori(site, 4, 1, 0)
    hook(0x3CF0B0, "hd_results_race", 0x3D3484, 0x3D3574, 0x3D3700)
    hook(0xA05A8, "hd_paper_offspring", 0x3D34FC, 0x3D3688)
    # Keep the full name in the now unused s3 across the heading draw.
    # The original temporary was limited to 22 bytes of vertical text.
    for site in (0x3D3494, 0x3D350C, 0x3D3584, 0x3D3698, 0x3D3710):
        hook(0x3FA184, "hd_paper_name", site)
        replace(site + 8, 0x26520008, 0x00409825)  # move s3, v0
        hook(0x1CF5C, "hd_paper_fact_heading", site + 0x1C)
        hook(0x1CF5C, "hd_paper_fact_value", site + 0x30)
        replace(site + 0x34, 0x03A03825, 0x02603825)  # move a3, s3

    for site in (0x3D322C, 0x3D3280):
        ori(site, 5, 12, 0)
    for site in (0x3D3248, 0x3D329C):
        replace(site, 0x02402825, 0x02202825)  # Match Owner label inset.

    # The bet summary has four 72px cells per row. Put the counts
    # after the longest labels and show the unit once in the header.
    for i, site in enumerate((0x3EB518, 0x3EB53C, 0x3EB560, 0x3EB584,
                              0x3EB5A8, 0x3EB5CC, 0x3EB5F0, 0x3EB614)):
        ori(site, 5, 208 + 114 * (i % 4), 228 + 115 * (i % 4))
        hook(0x1D7E0, "hd_bet_count", site + 12)
    hook(0x1D7E0, "hd_panel_money", 0x3EB4AC, 0x3EB4D4)
    hook(0x1D7E0, "hd_ticket_count", 0x3DFD58)
    ori(0x3DFD18, 6, 11, 7)

    # Compact stakes list and selected race tooltip share one drawing path.
    hook(0x75914, "hd_results_race", 0x2BA344, 0x2BA3BC, 0x2A3D30, 0x2A5C38, 0x2A63D4)
    hook(0x76BAC, "hd_stakes_grade", 0x2BA414, 0x2BA48C, 0x2BFF4C, 0x2A5C8C, 0x2A6428)
    hook(0x426668, "hd_meet_caption", 0x2BA3CC)
    hook(0x3F98F0, "hd_format_stakes_distance", 0x2BA50C)
    hook(0x76E14, "hd_meet_weights", 0x2BA564)
    hook(0x1CF5C, "hd_meet_date", 0x2C0144, 0x2C01C0)
    replace(0x2C0030, 0x34060005, 0x34060006)
    hook(0x3F98F0, "hd_format_stud_fee", 0x2C18E4, 0x2C1904)
    # Leave the original name and grade measurement JALs in place for
    # relocation. Use proportional fitting at draw time instead of byte count.
    replace(0x2BA388, 0x34040046, 0x3404FFFF)
    for site in (0x2BA430, 0x2BA444):
        replace(site, 0x3406000A, 0x34060006)
    for site in (0x2BA4D8, 0x2BA558, 0x2BA5C8):
        replace(site, 0x34060007, 0x34060006)

    # The original 1E230 path measures in layout units. Our proportional
    # panel helper expects native pixels (5/8 of the layout width).
    hook(0x56180, "hd_farm_runner", 0x2C1418, 0x2C1B40)
    hook(0x56308, "hd_farm_runner", 0x2C1444, 0x2C1B6C)
    hook(0x5D0B4, "hd_weekly_jockey", 0x2C161C, 0x2C1C68, 0x2A5D4C)
    hook(0x5CEB4, "hd_weekly_jockey", 0x2A5D5C)
    hook(0xA4008, "hd_news_trainer", 0x2C179C, 0x2C17E8, 0x2C1DC8, 0x2C1E14)
    for width, sites in ((144, (0x2C1434, 0x2C1460, 0x2C1B5C, 0x2C1B88)),
                         (96, (0x2C1638, 0x2C1C84)), (88, (0x2C1830, 0x2C1E5C))):
        hook(0x1E230, "hd_stallion_text", *sites)
        for site in sites:
            replace(site - 8, 0x34070000 + width, 0x34070000 + width * 5 // 8)
    for site in (0x2C01E4, 0x2C0570, 0x2C13DC, 0x2C1B04):
        replace(site - 4, 0x34060007, 0x34060006)
    replace(0x2C1E8C, 0x3406000A, 0x34060005)

    # Rotation: only redirect readers, never the editor's write pointers.
    hook(0xB4090, "hd_rotation_name", 0x29C140, 0x2A326C, 0x2A3EB0, 0x2A4710,
         0x2A48C8, 0x2A4D54, 0x2A681C, 0x2A6D18)
    hook(0x1CE7C, "hd_results_font", 0x2A3C04, 0x2A3CDC, 0x2A3D28, 0x2A3DAC,
         0x2A3E44, 0x2A3E7C, 0x2A5B54, 0x2A5BB8, 0x2A5CCC, 0x2A5D24, 0x2A5E30,
         0x2A5EEC, 0x2A6088, 0x2A62F0, 0x2A6354, 0x2A6468, 0x2A64C0, 0x2A6560,
         0x2A6624, 0x2A66DC)
    hook(0x1D030, "hd_stallion_text", 0x2A3D4C, 0x2A3ECC, 0x2A5C2C, 0x2A5C54,
         0x2A5CB4, 0x2A5DA0, 0x2A63C8, 0x2A63F0, 0x2A6450)
    for site in (0x2A5C24, 0x2A63C0):
        replace(site, 0x3407001E, 0x3407002F)
        replace(site + 4, 0x3408001E, 0x34080000)
    for site in (0x2A5C4C, 0x2A63E8):
        replace(site, 0x34070057, 0x3407005F)
    hook(0x75E98, "hd_rotation_surface", 0x2A5CDC, 0x2A6478)
    for site in (0x2A5CF0, 0x2A648C):
        replace(site, 0x34040064, 0x34040001)
