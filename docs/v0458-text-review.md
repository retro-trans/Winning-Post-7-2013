# Text review for 0.4.58

[Evidence, row IDs and hashes](../work/ui/v0458-text-review.json) · [Previous review](v0457-text-review.md) · [Local search](../work/source/japanese-review/index.html)

## My Racehorses

Tested both views of the January 1984 Week 3 list in muted PPSSPP. The compact view yielded 154 calls and the expanded view 147. Checked all 16 horizontal positions in each. No Japanese, full-width Latin or advances below five were detected in the 301 calls. The [panel check](../tools/panel_review.py) flagged both names and both maiden titles on the [previous build](../work/source/japanese-review/panels/WP7-2013-English-v0.4.57-PPSSPP-HD.iso/mytabs/t5.png) and passed all 486 current panel draws.

| Check | Observation |
| --- | --- |
| [Next race](../work/ui/runs/v0458-owned-t5.png) and [expanded view](../work/ui/runs/v0458-morealt-a5.png) | All 64 list name draws and ten maiden race title draws used 12/8/16. The two names start at the same text origin. Their first dark pixels at 2× were x 135 and 136 for K and R in both views. The larger profile heading has its own style. |
| [Previous race](../work/ui/runs/v0458-owned-t6.png) and [expanded view](../work/ui/runs/v0458-morealt-a6.png) | Verified 2yo Maiden, 2nd, 4.25M yen and 0 yen. The displayed earnings agree with the horse profile. The edge of a scrolling view can show a partial next column. |
| [Trainer](../work/ui/runs/v0458-owned-t9.png) and [sales](../work/ui/runs/v0458-owned-t14.png) | Both rows show Miho / Nohara. Chowa Farm and Hayasawa Farm have distinct sale types. The pre-stable horse reads At farm. |
| [Last column](../work/ui/runs/v0458-alternate-a0.png) | Horse Bios still uses a soft native label. Check the draw rectangle for atlas 215-01 at (86, 140). Turnout, DNF, TBD, longer names and other sale types still need live examples. |

## Jockey events

Reviewed B09.000–263 in order in groups of 80, 80, 80 and 24, checking adjacent lines and callers. The 264 rows include 220 English entries, two numeric rows and 42 control records. Of 180 changed rows, 84 received new translations, 78 used previously pending drafts and 18 revised earlier English. Edited 56 of those drafts before installation.

1. Checked meaning, speaker and addressee against the source. In .009, .014 and .090 the trainer addresses the owner about a rider. Restored the missing party reference in .037. Checked [Fred Archer](https://horseracinghof.com/notable-heroes/fred-archer/) in .097 and recorded the spelling in the glossary.
2. Edited for trainer, jockey and secretary voices. Adjusted shared endings in context, including congratulations and the New Year greeting. Standardized Triple Crown wording and corrected the Derby call order in .194.
3. Proofread joined sentences with sample names and dictionary substitutions. Removed duplicated race terms, fixed articles and restored spaces around timed phrases. The .164 division wording and the .171 Fillies' Triple Crown context remain provisional until those events occur in play.

The installed rows match the English catalog applied to the original records, with all 382 shared calls intact. No Japanese literals remain in B09. Rare event branches have only had script and structural checks.

## Build and regression checks

- The translated message file moved to sector 665160 and occupies 3,624,320 bytes. B09 uses 65,330 bytes padded to 65,344 within a 65,536-byte buffer. The [message check](../tools/check_message_pages.py) verified the disc directory, both executable tables, 91 pages and all 17,998 distinct row starts including 1,113 overflow rows.
- The archive and index match 0.4.57. The build authenticated 1,817 install-cache blocks. Checks passed for 1,338 UI references, eight purchase variants, 62 tracks, 32 series and both silks pattern tables. The ISO grew by 3,631,104 bytes over 0.4.57. Applying the xdelta reconstructed the ISO exactly.
- [Profile graph](../work/ui/runs/v0458-wk3-graph.png) and five tack selections produced 176 profile calls and nine tack calls without flags. The [silks](../work/ui/runs/v0458-143247-353919.png) and [blinkers](../work/ui/runs/v0458-tack-blinkers.png) swatch clearances matched the previous build. The [None preview](../work/ui/runs/v0458-143358-492174.png) is sharp. The smaller Off tile still needs a live check.
- All 2,367 calls across the 34 Week 2 newspaper pages matched 0.4.57 for text, position and type. Verified 1,364 adjacent pairs, 39 cards, 20 amounts and both table header styles. The 13 search tabs passed, with 486 panel calls indexed.
- Tested the larger executable, 64 MB memory request and relocated message file only in PPSSPP. Actual PSP loading, memory use and disc access remain unverified. No career save was overwritten.

## Remaining Japanese

The scan finds 1,897 of 17,998 rows with Japanese. These include 226 in B10, 1,286 biographies in B46–58 and 385 rows in B59. Each remaining row still matches the original. The search groups 2,562 referenced executable offsets into 2,142 candidates, including names and possible false positives. The image and movie queues flag 157 pages and 775 samples across 43 movies. The opening subtitle and a date stored in an older save are known examples. Other weeks and a second populated workout row need more screen checks.
