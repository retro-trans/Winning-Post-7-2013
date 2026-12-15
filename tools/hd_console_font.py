"""Build an opt-in native-font PPSSPP experiment from the verified preview ISO."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import struct

from build_preview import PROGRAM, align, redirect_code_pointer
from console_font import glyph_pixels
from game_image import ARCHIVE_DATA, Disc, EBOOT, MESSAGE, SECTOR, UMD_CAPACITY, default_iso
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
    # The first horse list also needs room for sex, price and class.
    (0xF6204, 0x34020100, 0x340200E0),
    # Align the next visible column with the edge of the list. Two
    # parent columns plus the gutter now fit in the scrolling area.
    *((at, 224, 160) for at in (0x488908, 0x488918, 0x488928)),
    # Use regular Roman metrics for sire, dam, line and notable runners.
    *((at, 0x00010000, 0) for at in (0x48890C, 0x48891C, 0x48892C, 0x4894BC, 0x48954C)),
    (0x489538, 184, 112),
    (0x489548, 304, 198),
    # The Name and Active Years columns trade 32 layout units. This keeps
    # the first page's rightmost columns at their original positions.
    (0x489598, 144, 176), (0x489638, 140, 108),  # Trainer
    (0x489888, 144, 176), (0x489908, 140, 108),  # Jockey
    # Shift the sex label left of the affiliation and give the two-base
    # jockey affiliation its own line within the same header.
    (0xE7E88, 0x3415020C, 0x341501D8),
    (0xE7F0C, 0x341501CE, 0x341501D8),
    (0xE7EF0, 0x3406001C, 0x3406000B),
    (0xEAAC8, 0x34050228, 0x34050240),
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
# Only the six/seven-command custom editor uses this menu and jump table.
# Keep the two optional Auto Stats paths and preserve each slot's relocation.
JOCKEY_EDITOR_WORDS = (
    (0x10CB08, 0x34140006, 0x34140005),
    (0x10CB24, 0x34140007, 0x34140006),
    (0x10CB5C, 0x2E640007, 0x2E640006),
    (0x489B58, 0x66, 0x6D),
    (0x489B5C, 0x6D, 0x6F),
    (0x489B60, 0x6F, 0x72),
    (0x4679AC, 0x10CB14, 0x10CB50),
    (0x4679B0, 0x10CB50, 0x10CB70),
    (0x4679B4, 0x10CB70, 0x10CB90),
    # Pass the jockey ID in a2 to distinguish an existing stock jockey.
    (0x10C2D8, 0x00003025, 0x02403025),
    (0x10C388, 0x00003025, 0x02403025),
)
OWNER_NAME_CALLS = (
    (0x10C2D4, 0x161D8, "hd_jockey_surname"),
    (0x10C384, 0x16204, "hd_jockey_given"),
    (0x10C2F4, 0x118050, "hd_jockey_save_family"),
    (0x10C3A4, 0x1180AC, "hd_jockey_save_given"),
    (0x1170EC, 0x5C3E4, "hd_jockey_display"),
    (0x118110, 0x5C3E4, "hd_jockey_display"),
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
    (0xDC314, 0x34070069, 0x340700B8),  # Keep major wins clear of the award years.
    (0xDC458, 0x3407006E, 0x3407007C),
    (0x488CB8, 224, 208), (0x488CD8, 128, 88), (0x488CE8, 224, 112),
    (0x488DF8, 224, 208), (0x488E18, 128, 88), (0x488E28, 224, 112),
)
STALLION_CALLS = (
    (0x2AFBE0, 0xA3198, "hd_trophy_title"),
    (0x2ADC10, 0x9CCC8, "hd_sire_tree_name"),
    (0x3F9A0, 0x3F918, "hd_horse_display_name"),
    (0xDAE64, 0x4C1F4, "hd_stallion_farm"),
    (0xD4BFC, 0x42E80, "hd_stallion_line"),
    (0x101C10, 0x3F98F0, "hd_format_stud_fee"),
    (0xDC22C, 0x3F98F0, "hd_format_stallion_record"),
    *((at, 0x1D030, "hd_stallion_text")
      for at in (0xDAD78, 0xDAEAC, 0xDAED8, 0xDAF28, 0xDAF78,
                 0xDBC90, 0xDBD30, 0xDC31C, 0xDC460, 0xD4C2C)),
    (0xC9530, 0x1D030, "hd_factor_text"),
    *((at, 0x42E80, "hd_stallion_line")
      for at in (0xC93F8, 0xC9448, 0xC9474, 0xD5034, 0xD5074, 0xD50CC, 0xD50E0)),
)

AUCTION_CALLS = (
    *((at, 0x56610, "hd_foal_title") for at in (0xE1D50, 0x10385C, 0x262B24, 0x262E78)),
    *((at, 0xA2518, "hd_foal_sex") for at in (0xE1D9C, 0x262B7C)),
    *((at, 0x1D030, "hd_pedigree_text") for at in (0xE1D40, 0xE1D6C, 0xE1E8C, 0xE1EC4)),
    *((at, 0x4C1B0, "hd_auction_farm") for at in (
        0xE1E70, 0xE1EA8, 0x2986D4, 0x31A78, 0x32278, 0xE98D0, 0x109388, 0xE8978)),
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
    # Ask the starred-name formatter for the stock Latin field. Its star
    # prefix is part of the auction tutorial and must stay visible.
    *((at, 0x00002825, 0x34050001)
      for at in (0x34510, 0xE1D28, 0x10383C, 0x262B08)),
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
    (0x298720, 0x34050062, 0x34050090),  # Horse name after the farm card label
    (0x298728, 0x340700C8, 0x3407006C),
    (0x298788, 0x340700C8, 0x34070082),
    (0x2986E8, 0x340700F0, 0x340700B4),
)
SILKS_WORDS = (
    # 100 layout units give body and sleeve patterns 62 pixels each.
    (0x2B4BD8, 0x3406000A, 0x34060007),
    (0x2B4CE0, 0x3406000A, 0x34060007),
)
RACEHORSE_CARD_WORDS = (
    # The attribute rows have a 29-unit pitch. Keep the distance, text
    # and weight fields on the same 14/8/14 face across the three paths.
    *((at, 0x34050000 | before, 0x3405000E) for at, before in (
        (0xD6B38, 10), (0xD6C00, 16), (0xD6C54, 16))),
    *((at, 0x34060000 | before, 0x34060008) for at, before in (
        (0xD6B3C, 6), (0xD6C04, 10), (0xD6C58, 10))),
    *((at, 0x34070010, 0x3407000E) for at in (0xD6B44, 0xD6C0C, 0xD6C60)),
    *((at, 0x3407003C, 0x34070048) for at in (0xD6C2C, 0xD6C8C, 0xD6CDC, 0xD6D34)),
    *((at, 0x34050240, 0x34050234) for at in (0xD6D78, 0xD6DC8, 0xD6E18)),
    *((at, 0x3407001E, 0x3407002B) for at in (0xD6D80, 0xD6DD0, 0xD6E20)),
    # Major Wins draws two columns 256 layout units (160 pixels) apart.
    # Keep a gutter and use the same limits on active and retired cards.
    *((at, 0x34070069, 0x34070099) for at in (0xD7474, 0xDF858)),
    # Keep the secondary history list in step with the Results tab.
    *((at, 0x34050084, 0x34050068) for at in (0xE0C58, 0xE10C0)),
    *((at, 0x3407001E, 0x34070036) for at in (0xE0C60, 0xE10C4)),
    *((at, 0x340501B2, 0x340501A8) for at in (0xE0EDC, 0xE13C8)),
    *((at, 0x00004012, 0x00404025) for at in (0xE0EE0, 0xE13CC)),
    # Centre the compact G1/G2/G3 forms under Class.
    *((at, 0x34050166, 0x3405016E) for at in (0xD8884, 0xD8EBC, 0xD944C, 0xE0CF8, 0xE11D0)),
    # Graph. Both weeks share a 10/6/10 face, including the non-timed rows.
    *((at, 0x34050000 | old, 0x3405000A)
      for at, old in ((0xD7D60, 8), (0xD7EE0, 7))),
    *((at, 0x34060007, 0x34060006) for at in (0xD7D64, 0xD7DDC, 0xD7E18, 0xD7EE4)),
    *((at, 0x3405004A, 0x34050047) for at in (0xD7F00, 0xD7F28)),  # Rider
    *((at, 0x34070016, 0x34070022) for at in (0xD7F08, 0xD7F30)),
    (0xD7F4C, 0x34050076, 0x34050084),  # Course
    (0xD7F54, 0x34070023, 0x34070028),
    (0xD7F68, 0x341100B8, 0x341100CA),  # Five split times
    (0xD7F84, 0x34070017, 0x34070014),
    (0xD7F98, 0x2631002F, 0x26310025),
    (0xD7FB4, 0x340501A3, 0x34050183),  # Effort
    (0xD7FBC, 0x3407001E, 0x34070027),
    *((at, 0x340501D9, 0x340501CC) for at in (0xD7DA4, 0xD7FD8)),
    (0xD801C, 0x340501EA, 0x340501DE),  # Training partner
    # Pending entries use a separate draw path above the recorded runs.
    (0xD8780, 0x34050084, 0x34050068),
    (0xD8788, 0x3407001E, 0x34070036),
    (0xD88F4, 0x340501B2, 0x340501A8),
    (0xD88FC, 0x00004012, 0x00404025),
    (0xD8A28, 0x3405017C, 0x34050172),
    (0xD8A30, 0x00004012, 0x00404025),
    # Both stored and current results use two views of the same table.
    # Start the track earlier and leave the whole race-name field intact.
    *((at, 0x34050084, 0x34050068) for at in (0xD8E04, 0xD93A4)),
    *((at, 0x3407001E, 0x34070036) for at in (0xD8E0C, 0xD93AC)),
    # Show the original number of metres beside a one-letter surface code.
    *((at, 0x00004012, 0x00404025) for at in (0xD8F24, 0xD90D4, 0xD94C0, 0xD968C)),
    *((at, 0x340501B2, 0x340501A8) for at in (0xD8F1C, 0xD94B8)),
    *((at, 0x3405017C, 0x34050172) for at in (0xD90CC, 0xD9684)),
    (0xC9250, 0x00002825, 0x34050001),  # Use the Latin spelling after the star.
    (0xD68C0, 0x00002825, 0x34050001),
    (0xC9298, 0x2C450001, 0x34050001),  # Latin dam name when the foal has no registered name.
    (0xD685C, 0x3405000C, 0x34050014),  # Keep the title's Latin glyphs proportional.
    (0xD6860, 0x3406000A, 0x3406000D),
    (0xD6954, 0x34070084, 0x3407006E),
    (0xD696C, 0x3405000C, 0x3405000D),  # Shared age, sex, and coat metrics.
    (0xD6970, 0x3406000A, 0x34060007),
    (0xD6978, 0x3407000C, 0x3407000D),
    (0xD699C, 0x34050204, 0x340501D8),
    (0xD69D4, 0x34050230, 0x34050224),
    (0xD69A0, 0x3406001C, 0x3406001A),
    (0xD69D8, 0x3406001C, 0x3406001A),
    (0xD6AE4, 0x340501C0, 0x340501C8),
    (0xD6AEC, 0x3407001E, 0x34070021),
)
RACEHORSE_CARD_CALLS = (
    *((at, 0x1D030, "hd_stallion_text") for at in (
        0xD6C34, 0xD6C94, 0xD6CE4, 0xD6D3C, 0xD6D88, 0xD6DD8, 0xD6E28)),
    *((at, 0x75914, "hd_results_race") for at in (
        0xD7460, 0xDF844, 0xDE7B0, 0xE8A28, 0xE9D08, 0xE1110, 0x298764)),
    *((at, 0x1D030, "hd_stallion_text") for at in (
        0xD747C, 0xDF860, 0xDE7F8, 0xE8A54, 0xE0C68, 0xE0CB0, 0xE0D08,
        0xE0F9C, 0xE10D8, 0xE112C, 0xE11E8, 0xE14B0)),
    *((at, 0x1E230, "hd_stallion_text") for at in (0x2986F0, 0x298730, 0x298790)),
    *((at, 0x1CE7C, "hd_results_font") for at in (
        0xE0B8C, 0xE0C1C, 0xE0E9C, 0xE0F08, 0xE0F50, 0xE0FE0,
        0xE1048, 0xE120C, 0xE1388, 0xE13F4, 0xE143C)),
    *((at, 0x1CF5C, "hd_results_surface") for at in (0xE0E78, 0xE1364)),
    (0xE1458, 0x5D0B4, "hd_weekly_jockey"),
    (0xE1468, 0x5CEB4, "hd_weekly_jockey"),
    *((at, 0x76BAC, "hd_stakes_grade") for at in (0xD884C, 0xD9434, 0xE11A4)),
    (0xD8830, 0x76C0C, "hd_pending_grade"),
    (0xD6AC8, 0xA2648, "hd_card_class"),
    (0xD7F1C, 0x5CEB4, "hd_weekly_jockey"),
    (0xD7F40, 0xA27D8, "hd_training_course"),
    (0xD7FA8, 0xA2804, "hd_training_effort"),
    *((at, 0xA28A4, "hd_training_grade") for at in (0xD7D98, 0xD7FCC)),
    (0xD8010, 0xA8CA4, "hd_training_partner"),
    (0xD8028, 0x1D7E0, "hd_training_pair"),
    *((at, 0x1CE7C, "hd_results_font") for at in (
        0xD86B4, 0xD86F4, 0xD88D4, 0xD8934, 0xD8A08, 0xD8A68)),
    *((at, 0x1D030, "hd_stallion_text") for at in (0xD8790, 0xD87B4, 0xD8894, 0xD89C0)),
    *((at, 0x1CF5C, "hd_results_surface") for at in (0xD88C0, 0xD89F4)),
    (0xD896C, 0x5D0B4, "hd_weekly_jockey"),
    (0xD897C, 0x5CEB4, "hd_weekly_jockey"),
    (0xD8798, 0x75914, "hd_results_race"),
    *((at, 0x1CE7C, "hd_results_font") for at in (
        0xD8D60, 0xD8DF0, 0xD8F04, 0xD8F3C, 0xD9010, 0xD9044, 0xD90B4, 0xD914C,
        0xD92A8, 0xD931C, 0xD9470, 0xD94A0, 0xD94D8, 0xD95B0, 0xD95DC, 0xD966C)),
    *((at, 0x1D030, "hd_stallion_text") for at in (
        0xD8E14, 0xD8E34, 0xD8ECC, 0xD9074, 0xD93B4, 0xD93D8, 0xD945C, 0xD9634)),
    *((at, 0x1D030, "hd_weekly_heading") for at in (0xD9270, 0xD97FC)),
    *((at, 0x1CF5C, "hd_results_surface") for at in (0xD8EF0, 0xD90A0, 0xD948C, 0xD9658)),
    (0xD95F8, 0x5D0B4, "hd_weekly_jockey"),
    (0xD9608, 0x5CEB4, "hd_weekly_jockey"),
    (0xD93BC, 0x75914, "hd_results_race"),
    (0xFF0A4, 0x3F98F0, "hd_format_stud_fee"),
    *((at, 0x53170, "hd_roster_class") for at in (0xFF160, 0xFF198)),
    *((at, 0x56308, "hd_farm_runner") for at in (0xFF6F8, 0xFF794)),
    (0xFF818, 0x426668, "hd_draw_roster_horse"),
    (0xFF298, 0x3F98F0, "hd_format_stud_fee"),
    (0xFF374, 0xA4008, "hd_news_trainer"),
    (0xFF43C, 0x4C1F4, "hd_stallion_farm"),
    (0xFF484, 0xA259C, "hd_sale_label"),
    (0xFFAC4, 0x75914, "hd_results_race"),
    (0xFFCA0, 0x75914, "hd_results_race"),
    (0xFFB34, 0x425624, "hd_next_race"),
    (0xFFD10, 0x425624, "hd_last_race"),
    (0xFFD50, 0x3F98F0, "hd_roster_finish"),
    (0xD6934, 0x56308, "hd_farm_runner"),
    # The decorated name helper appends its own origin symbol before the
    # returned spelling. Only its display copy should use the Latin name.
    (0x56154, 0x56308, "hd_marked_runner"),
    *((at, 0x56308, "hd_farm_runner") for at in (0xEE774, 0x2A54F8)),
    (0xD7184, 0x4C1B0, "hd_auction_farm"),
    (0xD71A0, 0x1D030, "hd_stallion_text"),
    *((at, 0x3F98F0, "hd_format_stud_fee") for at in (0xD72F0, 0xD733C)),
    (0xD695C, 0x1D030, "hd_stallion_text"),
    (0xD69AC, 0x1D7E0, "hd_racehorse_age_text"),
    (0xD69DC, 0x1CF5C, "hd_racehorse_coat"),
    (0xD6AF0, 0x1D030, "hd_stallion_text"),
)


def patch_gelding_labels(elf):
    # The private-use glyph at F040 is outside the normal Japanese scan.
    # Verify the adjacent male/female entries and the shared M/F/G table.
    if (struct.unpack_from("<3I", elf, 0x485B14) != (0x462638, 0x46263C, 0x462648)
            or elf[0x4626F8:0x46270C] != b"M\0\0\0F\0\0\0\xf0@\x94n\0\0\0\0\xf0@\0\0"):
        raise ValueError("Unexpected gelding name table")
    elf[0x462700:0x46270C] = b"Gelding\0G\0\0\0"


def patch_stallion_display(elf, symbols, load_base):
    patch_gelding_labels(elf)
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
                              + SILKS_WORDS + RACEHORSE_CARD_WORDS + racehorse_record):
        if elf[at:at + 4] != pack([stock]):
            raise ValueError(f"Unexpected stallion display instruction or column at {at:#x}")
        elf[at:at + 4] = pack([target])
    for at, stock, symbol in STALLION_CALLS + AUCTION_CALLS + RACEHORSE_CARD_CALLS:
        if elf[at:at + 4] != pack([0x0C000000 | (stock - 0xC0) >> 2]):
            raise ValueError(f"Unexpected stallion display call at {at:#x}")
        elf[at:at + 4] = pack([0x0C000000 | (symbols[symbol] - load_base) >> 2])
    for at, source, target in (
        (0x465FA0, b"%y\x8d\xce\0\0\0\0", b"%d yo"),
        (0x465DA8, b"%s\x8c\x6e\0\0\0\0", b"%s Line"),
        (0x465D74, b"\x8c\x6e\0\0", b""),
        (0x466078, b"%s0\0", b"%s"),
        (0x466774, b"Appears\0", b"Status"),
        (0x4668C8, b"%s\x81E%s\0\0", b"%s / %s"),
        (0x4668E8, b"\x93\xfc\x89X\x91O\0\0", b"At farm"),
        (0x4668F0, b"\x95\xfa\x96q\0\0\0\0", b"Turnout"),
        (0x4668F8, b"\x95\xfa\x96q  %s\0\0\0\0", b"Turnout %s"),
        (0x466904, b"%2d/%d\0\0", b"%2d/%d "),
        (0x46690C, b"%2d/%d%s \0\0\0", b"%2d/%d %s "),
        (0x466920, b"\x96\xa2\x92\xe8\0\0\0\0", b"TBD"),
        (0x466930, b"\x92\x86\x8e~\0\0\0\0", b"DNF"),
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


PAPER_COMMENT_ALLOC = 0x3D146C   # 0x08BD53AC: ori a2, zero, 0x95
PAPER_COMMENT_SPLIT = 0x3D15D4   # 0x08BD5514: lb a0, 0(s0)
PAPER_COMMENT_EXIT = 0x3D1768    # 0x08BD56A8: lw s0, 0x30(sp)
PAPER_COMMENT_BYTES = 0x400


def patch_paper_comments(elf, symbols):
    # The race-day Paper sprintf()s each reporter comment into a 149-byte
    # heap block sized for Japanese. English comments reach about 330 bytes
    # and overwrote the next heap block, which crashed the game. None of the
    # three sites carries a loader relocation.
    for at, stock in ((PAPER_COMMENT_ALLOC, 0x34060095), (PAPER_COMMENT_SPLIT, 0x82040000),
                      (PAPER_COMMENT_SPLIT + 4, 0x34080000), (PAPER_COMMENT_EXIT, 0x8FB00030),
                      (PAPER_COMMENT_EXIT + 4, 0x8FB20040)):
        if elf[at:at + 4] != pack([stock]):
            raise ValueError(f"Unexpected Paper comment instruction at {at:#x}")
    struct.pack_into("<I", elf, PAPER_COMMENT_ALLOC, 0x34060000 | PAPER_COMMENT_BYTES)
    # Keep each delay slot: t0 = 0 and the s2 reload are harmless there.
    for at, symbol in ((PAPER_COMMENT_SPLIT, "hd_paper_comment_line"),
                       (PAPER_COMMENT_EXIT, "hd_paper_comment_done")):
        struct.pack_into("<I", elf, at, 0x08000000 | (symbols[symbol] & 0x0FFFFFFF) >> 2)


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
    if elf[0x46629E:0x4662A3] != b"(%s)\0" or elf[0x46748C:0x46748F] != b"%d\0":
        raise ValueError("Unexpected farm data format strings")
    for at, width, source, english in (
        (0x465D50, 12, "%4d～%4dm", "%d-%dm"),
        (0x466258, 4, "歳", "yo"),
        (0x46628C, 8, "%4d勝", "%d"),
        (0x466294, 8, "%3d勝", "%d"),
        (0x4662A4, 12, "(代表 %s)", "(Rep. %s)"),
        (0x4662B4, 8, "%3d頭", "%d"),
        (0x4662C4, 8, "%5d勝", "%d"),
        (0x4662D4, 8, "%s　%s", "%s / %s"),
        (0x468588, 16, "－－－－－－", "--"),
        (0x46B218, 8, "所持金", "Funds"),
        (0x46B224, 8, "%d回", "%d"),
        (0x46B4D8, 8, "確定", "In"),
        (0x46B4E0, 8, "抽選", "Draw"),
        (0x46B4E8, 8, "除外", "Out"),
        (0x46B4F0, 8, "－－", "--"),
        (0x46B4F8, 12, "出走登録", "Race Entry"),
        (0x46B504, 12, "%w月%w週", "M%d W%d"),
        (0x46B510, 8, "%3d/%3d", "%d/%d"),
        (0x46C31C, 4, "～", "to"),
        (0x46C3D4, 8, "%y/%y", "%d/%d"),
        (0x46C3DC, 4, "%y", "%d"),
        (0x46C3E8, 12, "%4d～%4dm", "%d-%dm"),
        (0x46CED8, 8, "%2d週", "%d wk"),
        (0x46CEE0, 8, "－－－", "---"),
        (0x46D574, 12, "%w月%w週", "M%d W%d"),
        (0x46D598, 8, "%w回%s", "%d %s"),
        (0x46D22C, 4, "%y", "%d"),
        (0x46D244, 8, "%s%y", "%s%d"),
        (0x46D24C, 8, "－－－", "---"),
        (0x46D554, 4, "牝", "F"),
        (0x46D568, 12, "ローカル", "Local"),
        (0x46D5E8, 8, " 欧米%y", "Int %d"),
        (0x46D6E0, 12, "%2d／%2d頭", "%d/%d"),
        (0x46D700, 4, "右", "R"),
        (0x46D704, 4, "左", "L"),
        (0x46D708, 4, "直", "Str"),
        (0x46D70C, 4, "（", " ("),
        (0x46D710, 4, "）", ")"),
        (0x46D714, 36, "%02d年第%y回%s%y日(%y月%y週)%yＲ", "'%02d Meet %d %s Day %d M%d W%d R%d"),
        (0x46D738, 24, "%s競馬場(%s) %y月%y週", "%s (%s) M%d W%d"),
        (0x46D750, 12, "サラ系%s", "TB %s"),
        (0x46D764, 8, "%s・%s", "%s %s"),
        (0x46D964, 4, "－", "-"),
        (0x46D968, 4, "%y", "%d"),
        (0x46D96C, 8, "%s%y", "%s%d"),
        (0x46D994, 12, "－－－－", "----"),
        (0x46D580, 12, "２東・３東", "Tokyo 2/3"),
        (0x46D58C, 12, "３京・３阪", "Kyo3 Han3"),
        (0x46D5A0, 12, "３東・２福", "Tok3 Fuk2"),
        (0x46D5AC, 12, "３阪・３中", "Han3 Nak3"),
        (0x46D5B8, 12, "２福・２新", "Fuk2 Nii2"),
        (0x46D5C4, 12, "３中・２小", "Nak3 Kok2"),
        (0x46D5D0, 12, "２函・１札", "Hak2 Sap1"),
        (0x46D5DC, 12, "OP・地方", "OP / NAR"),
        (0x46745C, 8, "馬主", "Owners"),
        (0x467464, 8, "牧場", "Farms"),
        (0x46746C, 8, "調教師", "Trainer"),
        (0x467484, 8, "（%s）", " (%s)"),
        # Domestic farm suffixes. The editor and three naming flows each
        # have their own copy. The second pair in the editor is for studs.
        (0x467898, 8, "牧場", "Ranch"),
        (0x4678A0, 12, "ファーム", "Farm"),
        (0x4678AC, 12, "スタリオン", "Stallion"),
        (0x4678B8, 12, "スタッド", "Stud"),
        (0x46A694, 8, "牧場", "Ranch"),
        (0x46A69C, 12, "ファーム", "Farm"),
        (0x46AB58, 8, "牧場", "Ranch"),
        (0x46AB60, 12, "ファーム", "Farm"),
        (0x46CEB0, 8, "牧場", "Ranch"),
        (0x46CEB8, 12, "ファーム", "Farm"),
        (0x465B24, 4, "%y", "%d"),
        (0x465DBC, 12, "%y月%y週", "M%d W%d"),
        (0x465E54, 8, "未定", "TBD"),
        (0x465EF8, 12, "%02d/%y/%y", "%02d/%d/%d"),
        (0x465F04, 4, "%y", "%d"),
        (0x465FA8, 8, "%y/%y", "%d/%d"),
        (0x465FBC, 20, "サイアーランキング", "Sire Rank"),
        (0x465FD0, 8, "%3d位", "%d"),
        (0x465FD8, 8, "%3d頭", "%d"),
        (0x465FE0, 8, "%3d勝", "%d"),
        (0x465FE8, 4, "回", ""),
        (0x466014, 8, "%2d頭", "%d"),  # Foals Born already identifies the count.
        (0x46601C, 8, "%s%w", "%s%d"),
        (0x46602C, 12, "%2d.%d勝", "%d.%d"),
        (0x46624C, 8, "%3d位", "%d"),
        (0x466874, 8, "%s%y", "%s%d"),
        (0x46606C, 8, "%d年生", "%d"),
        (0x46686C, 8, "%d年", "%d"),
        (0x4674AC, 8, "%d～", "%d-"),
        (0x4674B4, 8, "%d～%d", "%d-%d"),
        (0x467A04, 12, "%4d～%4dm", "%d-%dm"),
        (0x478B24, 8, "%s%w", "%s%d"),
        (0x472170, 8, "%s曜", "%s"),
        (0x472178, 4, "土", "Sat"),
        (0x47217C, 4, "日", "Sun"),
        (0x472180, 4, "%wR", "R%d"),
        (0x472184, 16, "%s%dm　%s　%s", "%s %dm  %s  %s"),
        (0x4721A8, 12, "日本ﾚｺｰﾄﾞ", "Japan Rec."),
        (0x4721B4, 12, "ｺｰｽﾚｺｰﾄﾞ", "Track Rec."),
        (0x4721F8, 8, "レース", "Race"),
        (0x472230, 12, "%sカメラ", "%s Cam"),
        (0x47223C, 12, "%s\x1bC0カメラ", "%s\x1bC0 Cam"),
        (0x472248, 8, "実況", "Live"),
        (0x472250, 12, "%s競馬場", "%s Track"),
        (0x472960, 8, "実況", "Live"),
        (0x472968, 12, "１番人気", "Favorite"),
        (0x472718, 8, "%d秒", "%ds"),
        (0x472720, 12, "%d分%d秒", "%dm %ds"),
        (0x47272C, 8, "%w馬身", "%d L"),
        (0x472734, 4, "%y", "%d"),
        (0x472738, 8, "%y番", "No. %d"),
        (0x466948, 4, "０", "0"),
        (0x46694C, 4, "１", "1"),
        (0x479600, 8, "中止", "Off"),
        (0x479614, 12, "%d.%02d.%d", "%d:%02d.%d"),
        (0x479690, 4, "%y", "%d"),
        (0x479698, 8, "%s%w", "%s%d"),
        (0x460F60, 20, "%4d年 %2d月%2d週", "%04d-%02d Wk %d"),
        (0x460F74, 28, "馬主名：%s %s\nレベル：%s", "Owner %s %s\nLevel %s"),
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
        (0x46D9F0, 8, "%d年生", "b. %d"),
        (0x46D9FC, 16, "%02d勝%02d敗", "%02dW %02dL"),
        (0x46DA0C, 8, "馬名", "Horse"),
        (0x46DA14, 4, "性", "Sex"),
        (0x46DA1C, 4, "母", "Dam"),
        (0x46DA20, 16, "対戦成績", "Record"),
        (0x46DA38, 12, "優勝カップ", "Trophies"),
        (0x46DA44, 8, "状態", "Status"),
        (0x46DA4C, 8, "生年", "Year"),
        (0x46DA60, 8, "中止", "DNF"),
        (0x46DA98, 8, "激闘譜", "Legends"),
        (0x46DAC0, 8, "%d年", "%d"),
        (0x46DAC8, 8, "　引退", "Retired"),
        (0x46DAD0, 8, "未登場", "Pending"),
        (0x46DAD8, 8, "　当歳", "Foal"),
        (0x46DAE0, 8, "　１歳", "Year 1"),
        (0x46DAE8, 8, "競走馬", "Racing"),
    ):
        expected = source.encode("cp932") + b"\0"
        replacement = english.encode("ascii") + b"\0"
        if len(replacement) > width or not elf[at:at + width].startswith(expected):
            raise ValueError(f"Unexpected records text slot at {at:#x}")
        elf[at:at + width] = replacement.ljust(width, b"\0")

    # Sire needs a fifth byte. Reuse the tail of the adjacent Record slot
    # for both the column and its sort label, preserving the relocation sites.
    elf[0x46DA28:0x46DA2D] = b"Sire\0"
    for at in (0x491BF0, 0x491C4C):
        if struct.unpack_from("<I", elf, at)[0] != 0x46DA18 - 0xC0:
            raise ValueError("Unexpected Legends sire pointer")
        struct.pack_into("<I", elf, at, 0x46DA28 - 0xC0)

    for at, stock, target in (
        # Weekly results. The HD fit routine takes pixels, so convert the
        # stock 144/72 layout units at 5/8 before bypassing the scaler.
        (0x3D99CC, 0x3405000A, 0x3405000F),
        (0x3D99D0, 0x3406000A, 0x34060007),
        # Reserve enough room for the full-width origin mark.
        (0x3D99EC, 0x27D30010, 0x27D3001A),
        # Use the Latin keyboard for horse names and name affixes.
        (0x17C70, 0x34A50001, 0x34A50002),
        (0x17C90, 0x34A50001, 0x34A50002),
        (0x191D8, 0x00003025, 0x34060001),  # Latin voice candidates, same IDs.
        (0x191EC, 0x34080010, 0x34080000),  # Don't stretch short names.
        *((at, 0xAC8001A8, 0x34060001) for at in (0x17C78, 0x17CA0)),
        *((at, 0x34060001, 0xAC8601A8) for at in (0x17C80, 0x17CA8)),
        # Keep the origin, temper and maturity fields within the right column.
        *((at, 0x3407001E, 0x3407002B) for at in (0xDCD38, 0xDCD78, 0xDCDB8)),
        *((at, 0x34050240, 0x34050234) for at in (0xDCD30, 0xDCD70, 0xDCDB0)),
        (0xDCBF4, 0x3407003C, 0x34070048),
        (0xDCC2C, 0x3405000A, 0x3405000E),
        (0xDCC30, 0x34060006, 0x34060008),
        (0xDCC38, 0x34070010, 0x3407000F),
        (0xE85B8, 0x3407005F, 0x34070080),
        (0x247D90, 0x34060006, 0x34060008),
        (0x248230, 0x34050010, 0x3405000E),
        (0x24823C, 0x34070010, 0x3407000E),
        (0x3D9AB8, 0x34070090, 0x34070054),
        (0x3D9AF8, 0x3406000A, 0x34060006),
        (0x3D9B2C, 0x34070048, 0x34070027),
        # Keep the farm's top runner and race in the same row, above the list.
        (0xE98C4, 0x3406000A, 0x3406000D),
        (0xE98E4, 0x34070084, 0x34070099),
        (0xE9900, 0x34060006, 0x34060008),
        (0xE9918, 0x34050232, 0x34050224),
        (0xE991C, 0x3406001C, 0x34060018),
        (0xE9920, 0x34070017, 0x34070032),
        (0xE9CC8, 0x3407009E, 0x34070050),
        (0xE9D20, 0x8FA6002C, 0x8FA60028),
        (0xE9D28, 0x34050164, 0x340501EE),
        (0xE9D2C, 0x3407009E, 0x3407004E),
        # Reuse the stock integer and parenthesis formats without changing other menus.
        (0xE9D0C, 0x24B261FC, 0x24B261DE),
        (0xE9B8C, 0x24B161F4, 0x24B173CC),
        *((at, 0x26A561D4, 0x26A573CC) for at in (0xE9AF4, 0xE9B48)),
        # Legends uses separate text metrics for list, detail and challenge rows.
        (0x2C7D84, 0x34080010, 0x34080000),  # Do not stretch one-letter sex markers.
        *((at, 0x3405000A, 0x34050010) for at in (
            0x2C38CC, 0x2C39E8, 0x2C3A20, 0x2C7084, 0x2C70BC, 0x2C70F0)),
        *((at, 0x34060010, 0x3406000A) for at in (0x2C3948, 0x2C3980, 0x2C3A5C)),
        (0x2C39D0, 0x340501BC, 0x340501E8),
        *((at, 0x34050160, 0x34050178) for at in (0x2C3A04, 0x2C3A3C)),
        *((at, 0x3407008C, 0x340700C0) for at in (0x2C3A0C, 0x2C3A44)),
        (0x2C3A98, 0x34070070, 0x340700BC),
        (0x2C667C, 0x34050006, 0x3405000C),
        (0x2C6680, 0x34060006, 0x34060008),
        (0x2C8010, 0x3406000A, 0x34060008),
        (0x2C7CF4, 0x3405000A, 0x34050010),
        (0x2C7EE8, 0x3405000A, 0x34050010),
        (0x2AF5A4, 0x34050006, 0x3405000A),
        (0x2AF5A8, 0x34060006, 0x34060007),
        (0x2AF5B0, 0x3407000C, 0x3407000B),
        # All 81 shelf slots use their display titles, including the 59 races.
        (0x2AFBBC, 0x2E450016, 0x2E450051),
        (0x2AFBF4, 0x2C440015, 0x2C440040),
        (0x2AFC08, 0x3406000A, 0x34060008),
        (0x2AFC10, 0x3407000C, 0x3407000E),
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
        (0x3D9AA4, 0x56180, "hd_farm_runner"),
        (0x18180, 0x1CF5C, "hd_horse_input"),
        *((at, 0x171CC, "hd_editor_key") for at in (
            0x1739C, 0x1848C, 0x18558, 0x18590, 0x18670, 0x1873C, 0x18774)),
        *((at, 0x171CC, "hd_key_label") for at in (0x19EF4, 0x1A1E8)),
        *((at, 0x1CF5C, "hd_key_draw") for at in (0x19F08, 0x1A1FC)),
        (0x191F0, 0x1D030, "hd_profile_text"),
        *((at, 0x17A34, "hd_finish_input") for at in (0x189F4, 0x1B028)),
        (0xE89D0, 0x56308, "hd_farm_runner"),
        (0xDCCEC, 0x4C1B0, "hd_auction_farm"),
        *((at, 0x5CEB4, "hd_weekly_jockey") for at in (0xEACF8, 0xEAD20)),
        # Dialogue substitutions include the handoff after horse naming.
        (0x36478, 0xA3EF4, "hd_trainer_family"),
        *((at, 0xA41C8, "hd_trainer_full") for at in (0x36494, 0x36500)),
        (0x364DC, 0xA413C, "hd_trainer_first"),
        *((at, 0xA4008, "hd_news_trainer") for at in (0x364B8, 0xE75C0, 0xE94EC, 0xE95E4)),
        *((at, 0x1D030, "hd_profile_text") for at in (
            0xE7374, 0xE760C, 0xE856C, 0xE85C0, 0xE85F0, 0xE8994, 0xE89EC,
            0xEA9BC, 0xEAD60, 0xDCB1C, 0xDCCC0, 0xDCD08, 0xDCD40, 0xDCD80, 0xDCDC0, 0xEE79C)),
        *((at, 0x3F98F0, "hd_format_stud_fee") for at in (
            0xDCBE0, 0xE76C0, 0xE8848, 0xEAE14, 0x247C7C)),
        (0x247C08, 0x3F98F0, "hd_report_title"),
        *((at, 0x3F98F0, "hd_report_amount") for at in (
            0x247DA4, *range(0x247EF0, 0x248209, 0x2C), 0x248248, 0x248274, 0x2482AC)),
        (0x1094DC, 0x3F98F0, "hd_format_stud_fee"),
        *((at, 0x56308, "hd_farm_runner") for at in (0x108E00, 0x1095B8)),
        (0x3D9B18, 0x5CEB4, "hd_weekly_jockey"),
        *((at, 0x1E230, "hd_stallion_text") for at in (0x3D9AC0, 0x3D9B34)),
        (0xE9AB4, 0x3F98F0, "hd_format_stud_fee"),
        (0xE9CB4, 0x56308, "hd_farm_runner"),
        *((at, 0x1D030, "hd_stallion_text") for at in (0xE98EC, 0xE9928, 0xE9CD0, 0xE9D34)),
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
        (0x2C6788, 0x3F98F0, "hd_format_stakes_percent"),
        *((at, 0x2C8B34, "hd_legend_horse") for at in (0x2C38DC, 0x2C7094, 0x2C7D14)),
        (0x2C39F8, 0x2C8C10, "hd_legend_sire"),
        (0x2C3A30, 0x2C8CEC, "hd_legend_dam"),
        *((at, 0x1D030, "hd_stallion_text") for at in (
            0x2C38F8, 0x2C3A14, 0x2C3A4C, 0x2C3AA8, 0x2C7114,
            0x2C7D40, 0x2C7D88, 0x2C7DC8, 0x2C7F0C)),
    ):
        if elf[at:at + 4] != pack([0x0C000000 | (stock - 0xC0) >> 2]):
            raise ValueError(f"Unexpected records display call at {at:#x}")
        elf[at:at + 4] = pack([0x0C000000 | (symbols[symbol] - load_base) >> 2])


def update_dialogue(blob):
    catalog = Path(__file__).resolve().parents[1] / "work/translation/en/auction-dialogue.en.json"
    auctions = json.loads(catalog.read_text(encoding="utf-8"))
    original = parse(Disc(default_iso()).read(MESSAGE))
    # Some auction and jockey rows are already in English in the base.
    # Both catalogs address literal offsets in the original game.
    stock_auctions = {r.identifier: r for r in original[10].rows}
    if len(auctions) != 244 or not auctions.keys() <= stock_auctions.keys():
        raise ValueError("Unexpected auction event coverage")
    punctuation = json.loads(catalog.with_name("message.en.json").read_text(encoding="utf-8"))
    breeding = json.loads(catalog.with_name("breeding-events.en.json").read_text(encoding="utf-8"))
    keys = {"B20.005", "B20.006", "B20.185", "B22.033", "B22.094", "B22.112", "B60.073", "B62.112"}
    rows = {row.identifier: row for bank in parse(blob) for row in bank.rows if row.identifier in keys}
    # Use stock offsets for all variants, including the seven previously
    # localized rows. The remaining sixteen entries contain only script calls.
    replacements = {r.identifier: replace_literals(r, breeding[r.identifier])
                    for r in original[59].rows if r.identifier in breeding}
    if len(replacements) != 392 or replacements.keys() != breeding.keys():
        raise ValueError("Incomplete breeding and owner event catalog")
    replacements.update({key: replace_literals(stock_auctions[key], values)
                         for key, values in auctions.items()})
    # The reviewed base wraps these facility descriptions for dialogue.
    # Restore the two stock lines and leave the third for the upgrade bonus.
    for number in (*range(149, 155), 172):
        row = original[1].rows[number]
        replacements[row.identifier] = replace_literals(row, punctuation[row.identifier])
    # The base already has the first two English fragments, so locate the
    # tab-delimited closing sentence at its new offset in the installed row.
    farewell = json.loads(catalog.with_name("intro-reviewed-draft.en.json").read_text(encoding="utf-8"))
    row = rows["B62.112"]
    marker = b'\x01"\t'
    if row.data.count(marker) != 1:
        raise ValueError("Unexpected farewell marker in B62.112")
    start = row.data.index(marker) + len(marker)
    replacements[row.identifier] = replace_literals(row, {str(start): farewell[row.identifier]["33"]})
    # These prompts are shared by people with different keyboard capacities.
    for key in ("B20.005", "B20.006"):
        limit = b" of up to 3 characters"
        if rows[key].data.count(limit) != 2:
            raise ValueError(f"Unexpected person name prompt {key}")
        replacements[key] = rows[key].data.replace(limit, b"")
    prompt = rows["B20.185"]
    updated = prompt.data
    for phrase in (b"put in the", b"p\x1bHlease insert the"):
        old = b" " + phrase + b"\n"
        if updated.count(old) != 1:
            raise ValueError("Unexpected edit import prompt")
        updated = updated.replace(old, b"\n" + phrase + b" ")
    replacements[prompt.identifier] = updated
    for key in ("B22.094", "B22.112"):
        label = b"K\x1bKatakan\x1bHa"
        if rows[key].data.count(label) != (2 if key == "B22.094" else 1):
            raise ValueError("Unexpected horse input instructions")
        replacements[key] = rows[key].data.replace(label, b"A\x1bKlphabe\x1bHt")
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
    # 02 38 c8 already supplies the currency. Keep the following literal
    # marker and the surrounding punctuation for both speaker variants.
    edits = {
        "B24.093": [(b"drew a strong field.", b"drew a strong field for the "),
                    (b" The race was the ", b" "), (b"It was a fine win.", b"it was a fine win.")],
        "B24.107": [(b"They ran the ", b" was run"),
                    (b'. \x01C,^\x01"it was a fine win.', b'. No. \x01C,^\x01"it was a fine win.')],
        "B24.109": [(b' said \x01C.^', b' outlined the plans. \x01C.^')],
        "B24.118": [(b"middle distances.", b"middle distances in the "), (b" The race was the ", b" ")],
        "B24.125": [(b" Racecourse.", b" Racecourse for the "), (b" The race was the ", b" ")],
        "B29.220": [(b"This Week", b"this week"), (b"Last Week", b"last week")],
    }
    # The base has already inserted line breaks in two of these help rows.
    # Replace only the affected text and keep the game's width switches.
    for number, before in (
        (104, {"2": b"Helps horses easily startled by",
               "22": b"other horses, their own shadow, or similar sights."}),
        (105, {"2": b"Helps horses that are sensitive to\nnoise."}),
        (106, {"37": b"horse looking\nforward"}),
        (107, {"2": b"Gives the legs some protection.",
               "30": b"Some owners also use it for looks."}),
    ):
        key = f"B01.{number}"
        edits[key] = [(text, punctuation[key][offset].encode("ascii")) for offset, text in before.items()]
    for key in ("B29.218", "B29.219"):
        edits[key] = [(b"for debut runners.", b" for debut runners."),
                      (b"The debut races at %s numbered ", b", %s hosted "),
                      (b"\x1bK i\x1bHn \x1bKal\x1bHl.", b"\x1bK d\x1bHebut \x1bKrac\x1bHes.")]
    # The race-day prompt uses distinct balance and limit substitutions.
    # Both supply the currency. The general pass below handles the balance.
    tips = json.loads(catalog.with_name("race-preview-tips-draft.en.json").read_text(encoding="utf-8"))
    limit_row = original[16].rows[377]
    replacements[limit_row.identifier] = replace_literals(limit_row, tips[limit_row.identifier])
    amount = b'\x02\x38\xc8\x01"'
    purchase = json.loads(catalog.with_name("stock-purchase.en.json").read_text(encoding="utf-8"))
    price_count = 0
    for bank in parse(blob):
        for row in bank.rows:
            key = row.identifier
            text = replacements.get(key, row.data)
            if key in purchase:
                # These two rows each have casual and formal variants. The
                # formatter inserts the entire noun phrase from season.en.json.
                choices = purchase.pop(key)
                prefix = b'\x05\x05\x04\x02\x19i\x01"'
                stop = b'\x05\x05\x05'
                if (key not in ("B08.422", "B08.424") or not text.startswith(prefix)
                        or len(choices) != 2 or any(value.count("%s") != 1 for value in choices)):
                    raise ValueError(f"Unexpected purchase prompt in {key}")
                bodies = text[len(prefix):].split(stop)
                if (len(bodies) != 3 or bodies[2] or not bodies[1].startswith(b'\x01"')
                        or any(body.count(b"%s") != 1 or not body.isascii() or not body.decode("ascii").isprintable()
                               for body in (bodies[0], bodies[1][2:]))):
                    raise ValueError(f"Unexpected purchase prompt controls in {key}")
                text = prefix + choices[0].encode("ascii") + stop + b'\x01"' + choices[1].encode("ascii") + stop
            for old, new in edits.pop(key, ()):
                if text.count(old) != (3 if key == "B24.109" else 1):
                    raise ValueError(f"Unexpected racing article in {key}")
                text = text.replace(old, new)
            price_count += text.count(amount + b" yen")
            text = text.replace(amount + b" yen", amount)
            if text != row.data:
                replacements[key] = text
    if edits or purchase or price_count != 71:
        raise ValueError("Unexpected article or currency coverage")
    events = json.loads(catalog.with_name("post-parade-draft.en.json").read_text(encoding="utf-8"))
    event_rows = {r.identifier: replace_literals(r, events[r.identifier])
                  for r in original[9].rows if r.identifier in events}
    if len(event_rows) != 220 or replacements.keys() & event_rows.keys():
        raise ValueError("Unexpected jockey event coverage")
    replacements.update(event_rows)
    # After selecting a manager, retain all three secretary variants and
    # let the game insert the chosen surname and auction foal.
    manager = original[22].rows[54]
    replacements[manager.identifier] = replace_literals(manager, events[manager.identifier])
    # Keep district descriptions within the three single-line map rows.
    for row in original[60].rows:
        if row.identifier in {"B60.048", "B60.050", "B60.051", "B60.055", "B60.057"}:
            replacements[row.identifier] = replace_literals(row, events[row.identifier])
    from horse_bios import english_articles
    replacements.update(english_articles(original))
    return rebuild(blob, replacements, relocate_banks=True, overflow_pages=True)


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


def patch_elf(source, disc=None, ui_compiler=None, atlas_data=None):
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
        compiled, symbols = compile_ui(disc, address, ui_compiler, LOAD_BASE + code_address, atlas_data)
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
        for at, stock, updated in JOCKEY_HEADER_WORDS + JOCKEY_EDITOR_WORDS:
            if elf[at:at + 4] != pack([stock]):
                raise ValueError(f"Unexpected jockey layout at {at:#x}")
            elf[at:at + 4] = pack([updated])
        # Square in the trait picker uses footer entry 33 in the English pool.
        at = segment[1] + struct.unpack_from("<I", elf, 0x48237C)[0] - segment[2]
        old = b"Switch Setting\0"
        if elf[at:at + len(old)] != old:
            raise ValueError("Unexpected trait picker footer")
        elf[at:at + len(old)] = b"Select Trait".ljust(len(old), b"\0")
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
        patch_paper_comments(elf, symbols)
        patch_records_display(elf, symbols, LOAD_BASE)
        patch_reference_ui(elf, symbols, LOAD_BASE)
        elf.extend(compiled)
        from meet_ui import patch_meet_ui
        patch_meet_ui(elf, symbols, LOAD_BASE, segment)
        from versus_ui import patch_versus
        patch_versus(elf, segment, symbols, LOAD_BASE)
    segment[4] = segment[5] = len(elf) - segment[1]
    PROGRAM.pack_into(elf, pos, *segment)
    return bytes(elf)


def native_atlases(disc, helper):
    import zlib
    from archive import entries
    from console_font import FONT_PATH
    from install_cache import build_patches as sync_cache
    from texture_text import build_patches

    stock = Disc(default_iso())
    base_index = entries(disc)
    offsets = {r.offset: r.index for r in entries(stock) if r.stored_size}
    patches = build_patches(stock, FONT_PATH)
    updated = {}
    for member, offset, payload in patches:
        if member == ARCHIVE_DATA:
            number = offsets[offset]
            row = base_index[number]
            data = zlib.decompress(payload)
            limit = min(r.offset for r in base_index if r.stored_size and r.offset > offset)
            if row.offset != offset or len(data) != row.size or offset + len(payload) > limit:
                raise ValueError(f"Unexpected base atlas extent for {number}")
            updated[number] = data
    marker = bytes.fromhex("20fc3fc49e54d048b1cd60a010408011f21273e77764a47dd29b588e4d911c7b")
    return updated, patches + sync_cache(disc, patches, helper, previous_marker=marker)


def build(disc, output, ui_compiler=None, install_cache_helper=None):
    """Append the executable and relocate the message archive if it outgrows its extent."""
    if not disc.single_descriptor or disc.volume_sectors != (disc.size // SECTOR,) * 2:
        raise ValueError("Unexpected ISO volume")
    updates, patches = native_atlases(disc, install_cache_helper) if install_cache_helper else ({}, ())
    program = patch_elf(disc.read(EBOOT), disc, ui_compiler, updates)
    messages = update_dialogue(disc.read(MESSAGE)) if ui_compiler is not None else None
    message_entry = disc.files[MESSAGE]
    if messages is not None:
        from message_pages import update_directories
        program = update_directories(program, disc.read(MESSAGE), messages)
        (message_entry, _), = disc.replacement_plan({MESSAGE: messages}, append_message=True)
    params = request_slim_memory(disc.read(PARAM))
    param_entry = disc.files[PARAM]
    param_capacity = min(extent for extent in disc.extents if extent > param_entry.offset) - param_entry.offset
    if len(params) > param_capacity:
        raise ValueError("Extended PARAM.SFO exceeds its disc extent")
    program_start = disc.size
    if message_entry.offset == disc.size:
        program_start += align(len(messages), SECTOR)
    new_size = program_start + align(len(program), SECTOR)
    if new_size > UMD_CAPACITY:
        raise ValueError("Expanded ISO exceeds UMD capacity")
    with disc.path.open("rb") as source, output.open("xb") as dest:
        shutil.copyfileobj(source, dest, 8 << 20)
        dest.seek(program_start)
        dest.write(program)
        dest.write(bytes(new_size - program_start - len(program)))
        dest.seek(16 * SECTOR + 80)
        sectors = new_size // SECTOR
        dest.write(struct.pack("<I", sectors) + struct.pack(">I", sectors))
        dest.seek(disc.files[EBOOT].directory_record + 2)
        lba = program_start // SECTOR
        dest.write(struct.pack("<I", lba) + struct.pack(">I", lba))
        dest.write(struct.pack("<I", len(program)) + struct.pack(">I", len(program)))
        dest.seek(param_entry.offset)
        dest.write(params)
        dest.seek(param_entry.directory_record + 10)
        dest.write(struct.pack("<I", len(params)) + struct.pack(">I", len(params)))
        if messages is not None:
            dest.seek(message_entry.directory_record + 2)
            dest.write(struct.pack("<I", message_entry.lba) + struct.pack(">I", message_entry.lba))
            dest.write(struct.pack("<I", len(messages)) + struct.pack(">I", len(messages)))
            dest.seek(message_entry.offset)
            dest.write(messages)
        for name, offset, data in patches:
            if offset < 0 or offset + len(data) > disc.files[name].size:
                raise ValueError(f"Patch outside {name}")
            dest.seek(disc.files[name].offset + offset)
            dest.write(data)
    checked = Disc(output)
    assert checked.read(EBOOT) == program and checked.size == new_size
    assert checked.read(PARAM) == params
    if messages is not None:
        assert checked.read(MESSAGE) == messages
    assert checked.files[MESSAGE].offset == message_entry.offset
    assert all(checked.files[p] == f for p, f in disc.files.items() if p not in {EBOOT, PARAM, MESSAGE})
    if updates:
        from archive import entries, extract
        index = entries(checked)
        for row, payload in extract(checked, [index[i] for i in updates]):
            assert updates[row.index] == payload
        with output.open("rb") as image:
            for name, offset, data in patches:
                image.seek(checked.files[name].offset + offset)
                assert image.read(len(data)) == data


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--ui-compiler", type=Path, help="Zig compiler for the HD title and profile sprites")
    cli.add_argument("--install-cache-helper", type=Path, help="Rebuild native atlases and their install cache")
    args = cli.parse_args()
    if args.install_cache_helper and not args.ui_compiler:
        cli.error("The HD atlas rebuild also requires --ui-compiler")
    build(Disc(args.source), args.output, args.ui_compiler, args.install_cache_helper)
