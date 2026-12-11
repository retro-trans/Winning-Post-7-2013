"""Build an opt-in native-font PPSSPP experiment from the verified preview ISO."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import struct

from build_preview import PROGRAM, align, redirect_code_pointer
from console_font import glyph_pixels
from game_image import Disc, EBOOT, MESSAGE, SECTOR, UMD_CAPACITY
import hd_dialogue
from reference_ui import patch_reference_ui
from message_banks import parse, rebuild, replace_literals
from vwf import i_type, pack, r_type


UV = 0x421410
UV_CALL_OFFSETS = (0x4254C8, 0x4254E8)
CELL = 32
PARAM = "PSP_GAME/PARAM.SFO"
PREVIEW_EBOOT = "63fe0ee3ebf013cc0211d9ca7ad271a30190b2221c434914ba9bf75c862d2f64"
SETUP_EBOOT = "bab488bf96cf8873059004c866c60a65a03df7023b9c6f46141ae41a91527319"
OWNER_EBOOT = "ab4c7c39ffc514e797625d95b167a6848f555ccefc5391b275c5b7632b0a541a"
WRAP_EBOOT = "3198e0148a956d98c18b505e98ab5d29fd027e14ccb5ba5086721273b38c3bb5"
BIZIN_EBOOT = "a2acfffa01c480d5c8b35776365c9c7e154f79559c5376bd65003813d6b82acb"
BIZIN_CURRENT_EBOOT = "a426f21aa96175b26b28711072c0b32b7d975c085469e071d46be5c9fe3c75d5"
SEGOE_EBOOT = "1650a0043a7c6d183e3e855411f5c66fead95b599642252d826b8d2461098e13"
SEGOE_CURRENT_EBOOT = "84a14864c6e01e5471c44ba049025c838147990d00018cb24e0e1886662ed8c3"
SORT_FORMATS = (0x45EF90, 0x465B14, 0x46D394, 0x46DAA0, 0x470AFC)
DIALOGUE_WRAP_BRANCH = 0x2E1A8
DIALOGUE_REVEAL_MASK = 0x2C3EC
DIALOGUE_CIRCLE_HOOKS = (
    (0x2C410, 0x1480000D, "hd_dialogue_circle_raw"),
    (0x2C430, 0x14800005, "hd_dialogue_circle_polled"),
)
DIALOGUE_FIXED_BANK_EXIT = 0x2FA4C
DIALOGUE_CACHED_OFFSET_LOAD = 0x2FAC4
ROSTER_NAME_RESUME = 0x27D00
ROSTER_LAYOUT = (
    # The Name and Active Years columns trade 32 layout units. This keeps
    # the first page's rightmost columns at their original positions.
    (0x489598, 144, 176), (0x489638, 140, 108),  # Trainer
    (0x489888, 144, 176), (0x489908, 140, 108),  # Jockey
    # Shift the sex label left of the affiliation and give the two-base
    # jockey affiliation its own line within the same header.
    (0xE7E88, 0x3415020C, 0x341501D8),
    (0xE7F0C, 0x341501CE, 0x341501D8),
    (0xE7EF0, 0x3406001C, 0x3406000B),
    (0xEAA8C, 0x3405020C, 0x340501D8),
    (0xEB25C, 0x3405020C, 0x340501D8),
)
JOCKEY_HEADER_WORDS = (
    (0xE7D9C, 0x8E040000, 0x1000000E),  # Skip the reading strip.
    (0xE8064, 0x34050110, 0x34050400),  # Keep the reading label sprite outside the viewport.
    (0xE8084, 0x12E0000F, 0x1000001C),  # Skip the reading in all jockey modes.
    (0xE7E30, 0x34050014, 0x34050010),  # Standard Roman widths and height for names.
    (0xE7E3C, 0x34070014, 0x34070010),
    (0xE7E50, 0x34060010, 0x34060012),
    (0xE7E54, 0x34070069, 0x3407006C),
    (0xE7E70, 0x3405000C, 0x3405000D),  # Standard Roman proportions for short labels.
    (0xE7E74, 0x3406000A, 0x34060008),
    (0xE7E7C, 0x3407000C, 0x3407000D),
    (0xE7F34, 0x3406001C, 0x34060016),
    (0xE7F80, 0x3406001C, 0x34060016),
    # Use the first header row's Y coordinates for the tactic labels and marks.
    *((at, 0x8FA80004, 0x8FA80000) for at in (0xE7FC8, 0xE7FEC, 0xE8014)),
    *((at, 0x8FB4000C, 0x8FB40008) for at in (0xE8168, 0xE81E4, 0xE824C)),
    *((at, 0x8FB2000C, 0x8FB20008) for at in (0xE81A4, 0xE8218)),
    # Raise the frame and its 16 skill tiles by the same 28 layout units.
    (0xE811C, 0x34060076, 0x3406005A),
    (0xE8150, 0x3409007C, 0x34090060),
)
OWNER_NAME_CALLS = (
    (0xF0E8, 0x161D8, "hd_owner_surname"),
    (0xF3B8, 0x16204, "hd_owner_given"),
    (0xFF28, 0x16230, "hd_owner_nickname"),
    (0x1B43C, 0x17768, "hd_owner_try_insert"),
    (0x1B91C, 0x17768, "hd_owner_try_insert"),
    # Keep the later form editor able to set an optional reading.
    (0xFB94, 0xF500, "hd_owner_clear_reading"),
)
REGISTRATION_DISPLAY_CALLS = (
    (0xFE74, 0x1C888, "hd_owner_address_menu"),
    (0x2966E8, 0x3F98F0, "hd_format_balance"),
)

# These fields use the same stock stallion card in the list and detail tabs.
STALLION_WORDS = (
    (0x3F9A4, 0x02002825, 0x34050001),  # Use stock Latin horse names for display.
    (0xA0618, 0x34050000, 0x34050001),  # Progeny names use the lower-level getter.
    (0xDACD4, 0x340501EC, 0x340501D8),  # Move the right-hand labels and values left.
    (0xDACFC, 0x340701EC, 0x340701D8),
    (0xDAD1C, 0x340501EC, 0x340501D8),
    (0xDAEC8, 0x34050240, 0x3405022C),
    (0xDAF18, 0x34050240, 0x3405022C),
    (0xDAF68, 0x34050240, 0x3405022C),
    (0xDAED0, 0x3407001E, 0x34070038),  # Fit within the expanded right column.
    (0xDAF20, 0x3407001E, 0x34070038),
    (0xDAF70, 0x3407001E, 0x34070038),
    (0xDBD28, 0x34070066, 0x34070144),  # Major wins on the Progeny and Record tabs.
    (0xDC314, 0x34070069, 0x340700B8),  # Keep major wins clear of the award years.
    (0xDC458, 0x3407006E, 0x3407007C),
    (0x488CB8, 224, 208), (0x488CD8, 128, 88), (0x488CE8, 224, 112),
    (0x488DF8, 224, 208), (0x488E18, 128, 88), (0x488E28, 224, 112),
)
STALLION_CALLS = (
    (0x3F9A0, 0x3F918, "hd_horse_display_name"),
    (0xDAE64, 0x4C1F4, "hd_stallion_farm"),
    (0xD4BFC, 0x42E80, "hd_stallion_line"),
    (0x101C10, 0x3F98F0, "hd_format_stud_fee"),
    (0xDC22C, 0x3F98F0, "hd_format_stallion_record"),
    *((at, 0x1D030, "hd_stallion_text")
      for at in (0xDAD78, 0xDAEAC, 0xDAED8, 0xDAF28, 0xDAF78,
                 0xDBC90, 0xDBD30, 0xDC31C, 0xDC460, 0xD4C2C)),
    (0xC9530, 0x1D030, "hd_pedigree_text"),
    *((at, 0x42E80, "hd_stallion_line")
      for at in (0xC93F8, 0xC9448, 0xC9474, 0xD5034, 0xD5074, 0xD50CC, 0xD50E0)),
)

AUCTION_CALLS = (
    *((at, 0x56610, "hd_foal_title") for at in (0xE1D50, 0x10385C, 0x262B24, 0x262E78)),
    *((at, 0xA2518, "hd_foal_sex") for at in (0xE1D9C, 0x262B7C)),
    *((at, 0x1D030, "hd_pedigree_text") for at in (0xE1D40, 0xE1D6C, 0xE1E8C, 0xE1EC4)),
    *((at, 0x4C1B0, "hd_auction_farm") for at in (0xE1E70, 0xE1EA8, 0x2986D4, 0x31A78, 0x32278)),
    *((at, 0x4C1F4, "hd_auction_farm") for at in (0x103A40, 0x103A6C)),
    (0x55AB4, 0x42E80, "hd_stallion_line"),
    *((at, 0x3F98F0, "hd_format_stud_fee")
      for at in (0x103920, 0xE1E38, 0x262BE0, 0x265F84, 0x26C39C, 0x2768E4, 0x275B5C, 0x275BA4)),
    (0x32F00, 0x3F98F0, "hd_format_script_amount"),
    (0x298714, 0x56308, "hd_bred_horse"),
    (0x275B30, 0x1CF5C, "hd_draw_auction_bidder"),
)
AUCTION_COLUMNS = (
    (0x488A88, 224, 184),  # Line
    (0x488AC8, 256, 152),  # Breeder
    (0x488AD8, 256, 144),  # Stands At
)
AUCTION_WORDS = (
    (0x262AC8, 0x3405000C, 0x34050014),  # Title font dimensions
    (0x262ACC, 0x3406000A, 0x3406000D),
    (0x262B5C, 0x3405000C, 0x3405000D),  # Sex font dimensions
    (0x262B60, 0x3406000C, 0x34060008),
    (0x262B68, 0x3407000C, 0x3407000D),
    (0x262B9C, 0x3406001C, 0x34060016),
    (0x275AFC, 0x3405000B, 0x3405000E),  # Bidder font dimensions
    (0x275B00, 0x3406000B, 0x34060009),
    (0x275B08, 0x3407000C, 0x3407000E),
    (0x275B2C, 0x34060066, 0x34060065),
    (0x34B68, 0x00002825, 0x34050001),  # Latin sire name in auctioneer and secretary dialogue
    (0x35230, 0x00002825, 0x34050001),
    (0x298720, 0x34050062, 0x340500A0),  # Horse name after the farm card label
    (0x298728, 0x340700C8, 0x34070096),
)
RACEHORSE_CARD_WORDS = (
    (0xC9298, 0x2C450001, 0x34050001),  # Latin dam name when the foal has no registered name.
    (0xD685C, 0x3405000C, 0x34050014),  # Keep the title's Latin glyphs proportional.
    (0xD6860, 0x3406000A, 0x3406000D),
    (0xD6954, 0x34070084, 0x34070076),
    (0xD696C, 0x3405000C, 0x3405000D),  # Shared age, sex, and coat metrics.
    (0xD6970, 0x3406000A, 0x34060008),
    (0xD6978, 0x3407000C, 0x3407000D),
    (0xD699C, 0x34050204, 0x340501E8),
    (0xD69A0, 0x3406001C, 0x3406001A),
    (0xD69D8, 0x3406001C, 0x3406001A),
    (0xD6AEC, 0x3407001E, 0x34070036),  # Debut status has room before the two badges.
)
RACEHORSE_CARD_CALLS = (
    (0xD695C, 0x1D030, "hd_stallion_text"),
    (0xD69AC, 0x1D7E0, "hd_racehorse_age_text"),
    (0xD6AF0, 0x1D030, "hd_stallion_text"),
)


def patch_stallion_display(elf, symbols, load_base):
    name = symbols["hd_auctioneer_name"] - load_base
    upper, lower = (name + 0x8000) >> 16, name & 0xFFFF
    auctioneer = (
        (0x2E7C8, 0x3C020046, 0x3C020000 | upper),
        (0x2E7D4, 0x3C020046, 0x3C020000 | upper),
        (0x2E804, 0x2442EF84, 0x24420000 | lower),
    )
    footer = tuple(
        (at, stock - 0xC0, symbols[symbol] - load_base)
        for at, stock, symbol in (
            (0x4822A4, 0x45E488, "hd_factors_off"),
            (0x4822F4, 0x45E4EC, "hd_auction_bid"),
            (0x4822FC, 0x5A36C6, "hd_auction_withdraw"),
            (0x482304, 0x45E4FC, "hd_auction_buy_now"),
        )
    )
    record = symbols["hd_racehorse_record_format"] - load_base
    racehorse_record = (
        (0xD6A30, 0x3C070046, 0x3C070000 | ((record + 0x8000) >> 16)),
        (0xD6A3C, 0x3C070046, 0x3C070000 | ((record + 0x8000) >> 16)),
        (0xD6A58, 0x24E75D28, 0x24E70000 | (record & 0xFFFF)),
    )
    for at, stock, target in (STALLION_WORDS + AUCTION_COLUMNS + AUCTION_WORDS + auctioneer + footer
                              + RACEHORSE_CARD_WORDS + racehorse_record):
        if elf[at:at + 4] != pack([stock]):
            raise ValueError(f"Unexpected stallion display instruction or column at {at:#x}")
        elf[at:at + 4] = pack([target])
    for at, stock, symbol in STALLION_CALLS + AUCTION_CALLS + RACEHORSE_CARD_CALLS:
        if elf[at:at + 4] != pack([0x0C000000 | (stock - 0xC0) >> 2]):
            raise ValueError(f"Unexpected stallion display call at {at:#x}")
        elf[at:at + 4] = pack([0x0C000000 | (symbols[symbol] - load_base) >> 2])
    for at, source, target in (
        (0x465FA0, b"%y\x8d\xce\0\0\0\0", b"%y yo"),
        (0x465DA8, b"%s\x8c\x6e\0\0\0\0", b"%s Line"),
        (0x465D74, b"\x8c\x6e\0\0", b""),
        (0x466078, b"%s0\0", b"%s"),
        (0x466774, b"Appears\0", b"Status"),
        (0x466964, b"%d.%02d\x81\x93\0\0\0", b"%d.%02d"),
        (0x46BD9C, b"%s\x82O\0\0\0\0", b"%s"),
        (0x465E08, b"%d\x87s\0\0\0\0", b"%d kg"),
    ):
        if elf[at:at + len(source)] != source:
            raise ValueError(f"Unexpected stallion display text at {at:#x}")
        elf[at:at + len(source)] = target.ljust(len(source), b"\0")
    redirect_code_pointer(elf, 0xC9274, 0xC9280, 0x465D5C - 0xC0,
                          symbols["hd_racehorse_foal_format"] - load_base)


def patch_registration_display(elf, symbols, load_base):
    for at, stock, symbol in REGISTRATION_DISPLAY_CALLS:
        if elf[at:at + 4] != pack([0x0C000000 | (stock - 0xC0) >> 2]):
            raise ValueError(f"Unexpected registration or header call at {at:#x}")
        elf[at:at + 4] = pack([0x0C000000 | (symbols[symbol] - load_base) >> 2])
    for at, stock, target in (
        (0x2A9790, 0x34100180, 0x34100189),
        (0x2A97F4, 0x2610FFEE, 0x2610FFF7),
        (0x2AABB8, 0x34100180, 0x34100189),
        (0x2AAC1C, 0x2610FFEE, 0x2610FFF7),
        (0x2AD394, 0x34060006, 0x34060008),
        (0x48265C, 0x45E874, 0x462628),
        (0x482660, 0x45E878, 0x462630),
        (0x4837CC, 0x45EDD8, symbols["owner_nickname_label"] - load_base),
    ):
        if elf[at:at + 4] != pack([stock]):
            raise ValueError(f"Unexpected registration label pointer at {at:#x}")
        elf[at:at + 4] = pack([target])
    if elf[0x45E94C:0x45E951] != bytes.fromhex("82b382f100"):
        raise ValueError("Unexpected stock name suffix")
    elf[0x45E94C] = 0
    date_offset = 0x46D170
    if elf[date_offset:date_offset + 16] != bytes.fromhex("253464944e202532648c8e25648f5400"):
        raise ValueError("Unexpected gameplay date format")
    elf[date_offset:date_offset + 16] = b"%4d-%02d Wk %d".ljust(16, b"\0")


def patch_office_dialogue(elf):
    path = Path(__file__).resolve().parents[1] / "work/translation/en/office.en.json"
    translations = json.loads(path.read_text(encoding="utf-8"))
    for at, limit, key in (
        (0x46CFE0, 0x46D014, "newspaper.launch"),
        (0x46D014, 0x46D04C, "newspaper.available"),
    ):
        source = elf[at:limit]
        english = translations[key].encode("ascii") + b"\0"
        if not source.startswith(bytes.fromhex("81758352815b8358837c8176")) or not source.endswith(b"\0"):
            raise ValueError(f"Unexpected stock announcement at {at:#x}")
        if len(english) > len(source):
            raise ValueError(f"Announcement exceeds its string slot: {key}")
        elf[at:limit] = english.ljust(len(source), b"\0")


def patch_records_display(elf, symbols, load_base):
    for at, width, source, english in (
        (0x46D298, 16, "～%sの歩み～", "%s Timeline"),
        (0x46D2A8, 16, "%4d年%2d月", "%04d-%02d"),
        (0x46D330, 12, "優勝レース", "Trophy Wins"),
        (0x46D33C, 12, "レース名", "Race"),
        (0x46D348, 4, "格", "Gr."),
        (0x46D34C, 4, "月", "Mo."),
        (0x46D350, 4, "週", "Wk"),
        (0x46D354, 8, "条件", "Age"),
        (0x46D35C, 8, "距離", "Dist."),
        (0x46D364, 8, "開催", "Course"),
        (0x46D374, 8, "%4d回", "%d"),
        (0x46D37C, 8, "日本", "Japan"),
        (0x46D384, 8, "米国", "U.S."),
        (0x46D38C, 8, "欧州", "Europe"),
        (0x46D39C, 4, "%y", "%d"),
        (0x46D3A0, 8, "%s牡", "%s M"),
        (0x46D3A8, 8, "%s牝", "%s F"),
        (0x46D3BC, 12, "国内展示室", "Japan"),
        (0x46D3C8, 12, "海外展示室", "Overseas"),
        (0x46D3D4, 12, "賞状", "Awards"),
        (0x46D9B4, 12, "%d.%02d.%d", "%d:%02d.%d"),
    ):
        expected = source.encode("cp932") + b"\0"
        replacement = english.encode("ascii") + b"\0"
        if len(replacement) > width or not elf[at:at + width].startswith(expected):
            raise ValueError(f"Unexpected records text slot at {at:#x}")
        elf[at:at + width] = replacement.ljust(width, b"\0")

    for at, stock, target in (
        (0x2AF5A4, 0x34050006, 0x3405000A),
        (0x2AF5A8, 0x34060006, 0x34060007),
        (0x2AF5B0, 0x3407000C, 0x3407000B),
        (0x2AFC48, 0x3406000A, 0x34060008),
        (0x2AFC50, 0x3407000C, 0x3407000E),
        (0x2B1090, 0x3406000A, 0x34060009),
        (0x2B1098, 0x34070010, 0x3407000E),
        (0x2B10A8, 0x34050040, 0x34050030),
        (0x2B1230, 0x00003812, 0x00403825),
        (0x2B10C8, 0x3406000A, 0x34060009),
        (0x2B10D0, 0x34070010, 0x3407000E),
        (0x2B10E0, 0x3405013C, 0x3405012C),
        (0x2B10E8, 0x34070014, 0x3407001C),
        (0x2B1110, 0x34050168, 0x34050162),
        (0x2B1140, 0x34050188, 0x34050180),
        (0x2B1158, 0x3406000A, 0x34060009),
        (0x2B1160, 0x34070010, 0x3407000E),
        (0x2B1200, 0x340501A8, 0x3405019A),
        (0x2B1240, 0x340501EA, 0x340501DE),
        (0x2B1254, 0x3405000C, 0x34050009),
        (0x2B1258, 0x3406000A, 0x34060006),
        (0x2B1260, 0x34070010, 0x3407000A),
        (0x2B12AC, 0x34050221, 0x3405021D),
        (0x2B12B0, 0x02403025, 0x26460003),
        (0x2B12B4, 0x3407001E, 0x3407002D),
        (0x2C2488, 0x3406000A, 0x34060008),
        (0x2C2490, 0x3407000A, 0x3407000C),
    ):
        if elf[at:at + 4] != pack([stock]):
            raise ValueError(f"Unexpected records layout instruction at {at:#x}")
        elf[at:at + 4] = pack([target])

    for at, stock, symbol in (
        (0x2A88B8, 0x3F98F0, "hd_format_timeline_title"),
        *((at, 0x42E80, "hd_stallion_line") for at in (
            0x2A9680, 0x2A9730, 0x2A9994,
            0x2AAA40, 0x2AAB58, 0x2ACBBC, 0x2AD3B0, 0x2ADCB4)),
        (0x2AF680, 0x3F98F0, "hd_format_stakes_percent"),
        (0x2B10B8, 0x1D030, "hd_stallion_text"),
        (0x2B10D4, 0x76BAC, "hd_stakes_grade"),
        (0x2B10F0, 0x1D030, "hd_stallion_text"),
        *((at, 0xA2B90, "hd_stakes_age_group") for at in (0x2B1184, 0x2B11B8, 0x2B11E0)),
        (0x2B1234, 0x3F98F0, "hd_format_stakes_distance"),
        (0x2B12BC, 0x1D030, "hd_stallion_text"),
        (0x2C250C, 0x946DC, "hd_course_record_name"),
        (0x2C268C, 0x946DC, "hd_course_record_name"),
        (0x2C264C, 0x1D030, "hd_stallion_text"),
        (0x2C27CC, 0x1D030, "hd_stallion_text"),
    ):
        if elf[at:at + 4] != pack([0x0C000000 | (stock - 0xC0) >> 2]):
            raise ValueError(f"Unexpected records display call at {at:#x}")
        elf[at:at + 4] = pack([0x0C000000 | (symbols[symbol] - load_base) >> 2])


def update_dialogue(blob):
    catalog = Path(__file__).resolve().parents[1] / "work/translation/en/auction-dialogue.en.json"
    edits = json.loads(catalog.read_text(encoding="utf-8"))
    keys = edits.keys() | {"B22.033", "B60.073"}
    rows = {row.identifier: row for bank in parse(blob) for row in bank.rows if row.identifier in keys}
    replacements = {key: replace_literals(rows[key], row_edits) for key, row_edits in edits.items()}
    farm_intro = rows["B22.033"]
    old_intro = b"I'm sorry you've had to make the trip.\x02\x21\xc8\x01\x22's farm manager here, "
    intro = b"I'm sorry you had to make the trip.\nI'm \x02\x21\xc8\x01\x22's manager, "
    if old_intro in farm_intro.data:
        replacements[farm_intro.identifier] = farm_intro.data.replace(old_intro, intro)
    elif b"Welcome, " in farm_intro.data and intro not in farm_intro.data:
        raise ValueError("Unexpected farm introduction")
    nickname = rows["B60.073"]
    updated = nickname.data
    limit = b"Up to 12 Latin or 8 Japanese."
    if updated.count(limit) != 3:
        for old, count in ((b"Use up to 8 characters.", 1), (b"Please enter up to 8 characters.", 2)):
            if updated.count(old) != count:
                raise ValueError("Unexpected stock nickname limit prompt")
            updated = updated.replace(old, limit)
        replacements[nickname.identifier] = updated
    return rebuild(blob, replacements)


def request_slim_memory(source):
    magic, version, key_start, data_start, count = struct.unpack_from("<4s4I", source)
    if magic != b"\0PSF" or key_start != 20 + 16 * count:
        raise ValueError("Unexpected PARAM.SFO layout")
    directory = source[20:key_start]
    keys = source[key_start:data_start]
    if b"MEMSIZE\0" in keys:
        raise ValueError("PARAM.SFO already requests a memory mode")
    data = source[data_start:]
    new_keys = keys + b"MEMSIZE\0"
    header = struct.pack("<4s4I", magic, version, key_start + 16, data_start + 24, count + 1)
    record = struct.pack("<HHIII", len(keys), 0x0404, 4, 4, len(data))
    return header + directory + record + new_keys + data + struct.pack("<I", 1)


def tiles():
    chars = [chr(code) for code in range(0x21, 0x7F)]
    lookup = bytearray([255] * 95)
    rasters = bytearray()
    for number, char in enumerate(chars):
        lookup[ord(char) - 32] = number
        alpha = [(v + 8) // 17 for v in glyph_pixels(char, resolution=CELL)]
        rasters.extend(lo | hi << 4 for lo, hi in zip(alpha[::2], alpha[1::2], strict=True))
    return lookup, rasters


def hook(code_address, table_address, tiles_address):
    z, a0, a1, a2, a3, t0, t1, t2, t3, t4, t5, ra = 0, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 31
    base = code_address + 12

    def address(target, register):
        d = target - base
        return [i_type(15, z, register, d >> 16), i_type(13, register, register, d),
                r_type(register, ra, register, 0x21)]

    # Both calls originally set UVs immediately before drawing the existing
    # glyph quad. Change only the texture descriptor and texel coordinates.
    words = [
        r_type(ra, z, t5, 0x21),
        i_type(1, z, 17, 1), 0,
        i_type(0x25, a0, t1, 0x44),
        i_type(9, t1, t1, -32), i_type(11, t1, t2, 95),
        0, 0,  # Unsupported character takes the original draw path.
        *address(table_address, t2),
        r_type(t1, t2, t2, 0x21), i_type(0x24, t2, t1, 0),
        i_type(9, z, t3, 255),
        0, 0,
        *address(tiles_address, t2),
        r_type(z, t1, t1, 0) | (9 << 6),
        r_type(t1, t2, t2, 0x21),
        i_type(0x2B, a0, t2, 0x34),
        i_type(9, z, t1, CELL), i_type(0x28, a0, t1, 0x2D),
        i_type(9, z, t1, 5), i_type(0x28, a0, t1, 0x2E), i_type(0x28, a0, t1, 0x2F),
        r_type(z, z, a1, 0x21), i_type(9, z, a3, CELL),
        0, i_type(9, z, t0, CELL),
    ]
    original = len(words)
    words.extend([i_type(9, z, t1, 32), i_type(0x28, a0, t1, 0x2D),
                  i_type(9, z, t1, 5), i_type(0x28, a0, t1, 0x2E),
                  i_type(9, z, t1, 4), i_type(0x28, a0, t1, 0x2F)])
    finish = len(words)
    words.extend([*address(UV, t4), r_type(t4, z, z, 8), r_type(t5, z, ra, 0x21)])
    words[6] = i_type(4, t2, z, original - 7)
    words[14] = i_type(4, t1, t3, original - 15)
    words[29] = i_type(4, z, z, finish - 30)
    return pack(words)


def patch_elf(source, disc=None, ui_compiler=None):
    supported = ((PREVIEW_EBOOT, SETUP_EBOOT, OWNER_EBOOT, WRAP_EBOOT,
                  BIZIN_EBOOT, BIZIN_CURRENT_EBOOT, SEGOE_EBOOT, SEGOE_CURRENT_EBOOT)
                 if ui_compiler is not None else (PREVIEW_EBOOT,))
    digest = sha256(source).hexdigest()
    if digest not in supported:
        raise ValueError("Expected a supported translated executable")
    elf = bytearray(source)
    table, raster = tiles()
    phoff, = struct.unpack_from("<I", elf, 28)
    size, count = struct.unpack_from("<HH", elf, 42)
    pos = phoff + size * (count - 1)
    segment = list(PROGRAM.unpack_from(elf, pos))
    if segment[0] != 1 or segment[1] + segment[4] != len(elf) or segment[4] != segment[5]:
        raise ValueError("Expected the final English executable segment")
    relative = align(segment[4], 4)
    code_address = segment[2] + relative
    for at in UV_CALL_OFFSETS:
        if elf[at:at + 4] != pack([0x0C000000 | UV >> 2]):
            raise ValueError("Unexpected stock glyph UV call")
        struct.pack_into("<I", elf, at, 0x0C000000 | code_address >> 2)
    code_size = len(hook(code_address, 0, 0))
    table_address = code_address + code_size
    raster_address = align(table_address + len(table), 64)
    elf.extend(bytes(relative - segment[4]))
    elf.extend(hook(code_address, table_address, raster_address))
    elf.extend(table)
    elf.extend(bytes(raster_address - table_address - len(table)))
    elf.extend(raster)
    if ui_compiler is not None:
        from hd_ui import DRAW_CALL, IME_CHOICE_EXIT, JOIN_CALL, LOAD_BASE, compile_ui

        start = align(segment[2] + len(elf) - segment[1], 64)
        elf.extend(bytes(start - (segment[2] + len(elf) - segment[1])))
        if elf[DRAW_CALL:DRAW_CALL + 8] != pack([0x00E0F809, 0x02262021]):
            raise ValueError("Unexpected PPSSPP sprite dispatch call site")
        address = LOAD_BASE + start
        struct.pack_into("<I", elf, DRAW_CALL, 0x0C000000 | (address & 0x0FFFFFFF) >> 2)
        compiled, symbols = compile_ui(disc, address, ui_compiler, LOAD_BASE + code_address)
        for at in UV_CALL_OFFSETS:
            struct.pack_into("<I", elf, at, 0x0C000000 | (symbols["hd_dialogue_uv"] - LOAD_BASE) >> 2)
        if elf[JOIN_CALL + 4:JOIN_CALL + 8] != pack([0x02002825]):
            raise ValueError("Unexpected personnel name-join delay slot")
        struct.pack_into("<I", elf, JOIN_CALL, 0x0C000000 | (symbols["hd_name_join"] - LOAD_BASE) >> 2)
        if elf[IME_CHOICE_EXIT:IME_CHOICE_EXIT + 8] != pack([0x03E00008, 0xAC8501AC]):
            raise ValueError("Unexpected four-choice keyboard initializer")
        struct.pack_into("<I", elf, IME_CHOICE_EXIT,
                         0x08000000 | (symbols["hd_ime_latin"] & 0x0FFFFFFF) >> 2)
        if elf[DIALOGUE_WRAP_BRANCH:DIALOGUE_WRAP_BRANCH + 8] != pack([0x10400049, 0x02402025]):
            raise ValueError("Unexpected dialogue branch after the stock wrap check")
        struct.pack_into("<I", elf, DIALOGUE_WRAP_BRANCH,
                         0x08000000 | (symbols["hd_dialogue_after_space"] & 0x0FFFFFFF) >> 2)
        hd_dialogue.patch(elf, symbols, LOAD_BASE)
        # Triangle joins the glyph-delay cancellation mask. The separate input
        # mask used by the completed-page prompt does not contain Triangle.
        if elf[DIALOGUE_REVEAL_MASK:DIALOGUE_REVEAL_MASK + 4] != pack([0x26310300]):
            raise ValueError("Unexpected dialogue reveal input mask")
        struct.pack_into("<I", elf, DIALOGUE_REVEAL_MASK, 0x26311300)
        for at, stock, symbol in DIALOGUE_CIRCLE_HOOKS:
            if elf[at:at + 4] != pack([stock]):
                raise ValueError(f"Unexpected dialogue input branch at {at:#x}")
            struct.pack_into("<I", elf, at, 0x08000000 | (symbols[symbol] & 0x0FFFFFFF) >> 2)
        # Both bank readers copy a 16-bit row offset into a 32-bit cursor.
        # The staged bank starts at 0x29c0, so a previous row can leave the
        # upper half set even though every archived row offset is 16-bit.
        if elf[DIALOGUE_CACHED_OFFSET_LOAD:DIALOGUE_CACHED_OFFSET_LOAD + 4] != pack([0x8E240A0C]):
            raise ValueError("Unexpected cached dialogue offset load")
        elf[DIALOGUE_CACHED_OFFSET_LOAD:DIALOGUE_CACHED_OFFSET_LOAD + 4] = pack([0x96240A0C])
        if elf[DIALOGUE_FIXED_BANK_EXIT:DIALOGUE_FIXED_BANK_EXIT + 8] != pack([0x10000021, 0x97A20000]):
            raise ValueError("Unexpected fixed dialogue bank exit")
        struct.pack_into("<I", elf, DIALOGUE_FIXED_BANK_EXIT,
                         0x08000000 | (symbols["hd_fixed_bank_cursor"] & 0x0FFFFFFF) >> 2)
        surname_call = 0x31CB0
        if elf[surname_call:surname_call + 8] != pack([0x0C02715C, 0x02402025]):
            raise ValueError("Unexpected script secretary surname lookup")
        struct.pack_into("<I", elf, surname_call, 0x0C000000 | (symbols["hd_script_surname"] - LOAD_BASE) >> 2)
        for at in SORT_FORMATS:
            if elf[at:at + 8] != b"%s\x8f\x87\0\0\0\0":
                raise ValueError(f"Unexpected sort format at {at:#x}")
            elf[at:at + 8] = b"By %s\0\0\0"
        if elf[ROSTER_NAME_RESUME:ROSTER_NAME_RESUME + 8] != pack([0x00408025, 0x02402025]):
            raise ValueError("Unexpected roster name sizing instructions")
        elf[ROSTER_NAME_RESUME:ROSTER_NAME_RESUME + 8] = pack(
            [0x08000000 | (symbols["hd_roster_name"] & 0x0FFFFFFF) >> 2, 0])
        for at, stock, updated in ROSTER_LAYOUT:
            if elf[at:at + 4] != pack([stock]):
                raise ValueError(f"Unexpected roster layout at {at:#x}")
            elf[at:at + 4] = pack([updated])
        for at, stock, updated in JOCKEY_HEADER_WORDS:
            if elf[at:at + 4] != pack([stock]):
                raise ValueError(f"Unexpected jockey header instruction at {at:#x}")
            elf[at:at + 4] = pack([updated])
        jockey_name = 0xE7E5C
        if elf[jockey_name:jockey_name + 4] != pack([0x0C0073DC]):
            raise ValueError("Unexpected jockey header name call")
        struct.pack_into("<I", elf, jockey_name,
                         0x0C000000 | (symbols["hd_stallion_text"] - LOAD_BASE) >> 2)
        for at, stock, symbol in OWNER_NAME_CALLS:
            if elf[at:at + 4] != pack([0x0C000000 | (stock - 0xC0) >> 2]):
                raise ValueError(f"Unexpected owner keyboard call at {at:#x}")
            struct.pack_into("<I", elf, at, 0x0C000000 | (symbols[symbol] - LOAD_BASE) >> 2)
        patch_registration_display(elf, symbols, LOAD_BASE)
        patch_stallion_display(elf, symbols, LOAD_BASE)
        patch_office_dialogue(elf)
        patch_records_display(elf, symbols, LOAD_BASE)
        patch_reference_ui(elf, symbols, LOAD_BASE)
        elf.extend(compiled)
    segment[4] = segment[5] = len(elf) - segment[1]
    PROGRAM.pack_into(elf, pos, *segment)
    return bytes(elf)


def build(disc, output, ui_compiler=None):
    """Append only the expanded executable, leaving existing ISO extents intact."""
    if not disc.single_descriptor or disc.volume_sectors != (disc.size // SECTOR,) * 2:
        raise ValueError("Unexpected ISO volume")
    program = patch_elf(disc.read(EBOOT), disc, ui_compiler)
    messages = update_dialogue(disc.read(MESSAGE)) if ui_compiler is not None else None
    params = request_slim_memory(disc.read(PARAM))
    param_entry = disc.files[PARAM]
    param_capacity = min(extent for extent in disc.extents if extent > param_entry.offset) - param_entry.offset
    if len(params) > param_capacity:
        raise ValueError("Extended PARAM.SFO exceeds its disc extent")
    new_size = disc.size + align(len(program), SECTOR)
    if new_size > UMD_CAPACITY:
        raise ValueError("Expanded ISO exceeds UMD capacity")
    with disc.path.open("rb") as source, output.open("xb") as dest:
        shutil.copyfileobj(source, dest, 8 << 20)
        dest.write(program)
        dest.write(bytes(new_size - disc.size - len(program)))
        dest.seek(16 * SECTOR + 80)
        sectors = new_size // SECTOR
        dest.write(struct.pack("<I", sectors) + struct.pack(">I", sectors))
        dest.seek(disc.files[EBOOT].directory_record + 2)
        lba = disc.size // SECTOR
        dest.write(struct.pack("<I", lba) + struct.pack(">I", lba))
        dest.write(struct.pack("<I", len(program)) + struct.pack(">I", len(program)))
        dest.seek(param_entry.offset)
        dest.write(params)
        dest.seek(param_entry.directory_record + 10)
        dest.write(struct.pack("<I", len(params)) + struct.pack(">I", len(params)))
        if messages is not None:
            dest.seek(disc.files[MESSAGE].offset)
            dest.write(messages)
    checked = Disc(output)
    assert checked.read(EBOOT) == program and checked.size == new_size
    assert checked.read(PARAM) == params
    if messages is not None:
        assert checked.read(MESSAGE) == messages
    assert all(checked.files[p] == f for p, f in disc.files.items() if p not in {EBOOT, PARAM})


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--ui-compiler", type=Path, help="Zig compiler for the HD title and profile sprites")
    args = cli.parse_args()
    build(Disc(args.source), args.output, args.ui_compiler)
