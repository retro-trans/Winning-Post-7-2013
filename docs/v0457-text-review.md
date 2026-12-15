# Text review for 0.4.57

[Evidence and hashes](../work/ui/v0457-text-review.json) · [Previous review](v0456-text-review.md) · [Local search](../work/source/japanese-review/index.html)

## Week 3 tack editor

The [old blinkers panel](../work/source/japanese-review/panels/WP7-2013-English-v0.4.56-PPSSPP-HD.iso/tack/blinkers.png) ran to four lines. The last line crossed the frame, and the color chips obscured text. The [revised panel](../work/ui/runs/v0457-tack-blinkers.png) leaves 25, 12, 53 and 34 pixels between dark caption text and the four swatch frames at 2×. The labels use 18 px for captions, 19 px for menu items and 21 px for section titles. The indexed texture retains the native fallback.

Reviewed B01.103–109 against the original help and controls. Only the following rows changed. After editing for clarity and line length, I proofread all four on the live screens and verified that replacing the stock literals reproduces each complete record byte for byte.

| Row | Editorial change | Lines | Widest line in native pixels |
| --- | --- | ---: | ---: |
| [B01.104](../work/ui/runs/v0457-tack-roll.png) | Kept the examples of startling sights and the effect on form within the frame. | 3 | 222 |
| [B01.105](../work/ui/runs/v0457-tack-hood.png) | Reworded noise sensitivity to avoid an isolated last word. | 2 | 189 |
| [B01.106](../work/ui/runs/v0457-tack-blinkers.png) | Combined the split phrase about looking ahead. | 3 | 212 |
| [B01.107](../work/ui/runs/v0457-tack-bandages.png) | Clarified the limited protection and used a plural pronoun. | 2 | 211 |

All descriptions begin at (208, 262) with 16/10/16 metrics. The width budget is 246 native pixels. The trace check caught both prior overflows and passed all nine calls across five selections including [Done](../work/ui/runs/v0457-tack-done.png). The [color picker](../work/ui/runs/v0457-140108-537918.png) still uses the softer native None tile.

## Regression checks

The [graph](../work/ui/runs/v0457-wk3-graph.png) used 10/6/10 across the ten populated fields. Six profile transitions produced 176 draws with no flags. The [Three Hoops preview](../work/ui/runs/v0457-135959-034904.png) and [color menu](../work/ui/runs/v0457-135951-091561.png) retained the four gaps measured in 0.4.56. The complete 41-selection replay was on 0.4.56.

All 2,367 draws on the 34 newspaper pages matched 0.4.56. The checks passed 1,364 adjacent pairs, 39 cards, 20 earnings amounts and all 13 local search tabs. The search includes 185 in-game panel draws.

The patch reconstructed the ISO exactly. The build authenticated 1,817 updated cache blocks. All 1,338 UI references, eight purchase variants, 62 tracks and 32 series passed. Only member 606 changed stored size. Its 14,168-byte payload fits in place. The ISO grew by 258,048 bytes. The renderer and disc changes have only been tested in muted PPSSPP. No career save was overwritten.

## Remaining coverage

The [opening movie](../work/ui/runs/v0457-135144-033423.png) shows a Japanese subtitle over the logo at the sample mapped as WP7OP-00050. The [interactive title](../work/ui/runs/v0457-135201-378303.png) already uses English. The index has 2,059 Japanese-bearing rows among 17,998 script rows, including 1,286 biographies. It groups 2,568 referenced executable offsets into 2,147 candidates. Names, formatting codes and false positives require review before replacement. The OCR tabs flag 157 art pages and 775 movie samples. The updated 606-00 page is a false hit. Other weeks, including a second populated workout row, still need in-game checks.
