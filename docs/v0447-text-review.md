# Text review for 0.4.47

[Local search](../work/source/japanese-review/index.html) · [Captures and hashes](../work/ui/v0447-text-review.json) · [Earlier career checks](v0446-text-review.md)

## January 1984, week 2

In muted PPSSPP 1.17.1, two passes through all 34 pages produced identical strings, font settings and coordinates for 2,367 draws. These are calls to the renderer. Some rows are offscreen until the player scrolls. The **In-game news** tab contains 252 Japanese draws with 156 distinct strings plus 35 compressed labels. The latter use a half-width setting below five. The threshold is a review aid and does not catch every overlap.

| Pages | Japanese draws | Examples to check |
| --- | ---: | --- |
| 3–5 | 9 | Trainer column in [results](../work/ui/runs/v0447-112653-677896.png). The Pick heading shrinks and Deep Close overlaps the next column. |
| 17–18 | 20 | Horse owner names |
| 19–20 | 40 | Sires and damsires |
| 21–24 | 118 | Sire lines and leading runners |
| 25 and 28 | 32 | Owner and breeder abbreviations, amounts in units of ten thousand yen |
| 29, 31–33 | 33 | Record holders and payout names |

The [front page](../work/ui/runs/v0447-112550-467998.png) now uses an English debut heading and consistent separators. The [Fairy Stakes preview](../work/ui/runs/v0447-112601-013114.png) wraps across six lines, shows Ikei and Inaho and separates the grade from the race name. The three photo captions use 12/7/12. All six [probables headings](../work/ui/runs/v0447-112613-725784.png) and ten jockey surnames use 12/6/12. The table still spans 506 layout units. The four article bodies use 10/6/10. Other combinations of articles and longer words need review. Text fragments can still join incorrectly in results prose, and one preview sentence starts with a lowercase word.

The [name editor](../work/ui/runs/v0447-112446-716262.png) clips the final letter of Kyowa Thunder. The full Latin name was present in memory and in [dialogue](../work/ui/runs/v0447-112424-922770.png). No career slot was overwritten.

## Repeat the survey

With the scanned build running in the project emulator, open Koei Sports. Run `python tools/weekly_review.py new-issue` from the root with an unused folder name. It presses the right shoulder button once per page and stops after a complete issue. Use `python tools/review_index.py` to refresh the search page. Raw text stays under the ignored local review directory. The trace belongs to the issue played and cannot establish coverage of other dates, scenarios, artwork or video.

## Build checks

The installed image passed the 1,008-reference check across 683 catalog entries, 255 relocated labels and three additional autumn headings. The archive directory and message data match 0.4.46. All 1,824 changed install-cache blocks authenticated, and decoding the xdelta against the original v1.02 ISO reproduced the build hash. English UI scratch space is now included in the loaded section. Extended memory and the executable layout remain untested on a physical PSP.

The current scan found 2,820 referenced offsets in 2,362 groups, including 99 full-width Latin or number groups. There are 7,531 executable candidates overall. The same 2,059 of 17,998 message rows still contain 35,365 Japanese spans. The remaining biography count is 1,286.
