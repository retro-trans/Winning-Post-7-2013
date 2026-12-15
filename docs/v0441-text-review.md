# Text review for 0.4.41

[Open the local search index](../work/source/japanese-review/index.html) · [Screen captures](../work/ui/v0441-text-review.json) · [Biography mapping](v0440-text-review.md) · [Build instructions](v0435-text-review.md)

## What still needs translation

The installed message data is unchanged from 0.4.40. All 2,059 rows containing Japanese match the original v1.02 data byte for byte. The parser examined 17,998 rows and 147,641 literal spans, of which 35,365 contain Japanese. The residual scan found no additional runs of three Japanese characters outside those spans.

The [short sequence report](../work/source/japanese-review/short-runs.json) records 22,549 shorter matches by row and byte offset. Each occurs within one byte of a recurring command prefix. There are 20,476 after 02, 706 after 01 4A and 1,367 after 01 43. These are likely command operands. Prefixes alone cannot prove the role of every byte. Keep them separate from the translation count and check substitutions at runtime.

| Bank | Rows | Search help |
| --- | ---: | --- |
| B09 | 162 | Jockey events. Search Script rows for “English draft” to find the 78 pending drafts. |
| B10 | 226 | Auctions |
| B46–B58 | 1,286 | Search Horse bios by horse, parent or article ID. The other 188 biographies are in English. |
| B59 | 385 | Management and other events |

The executable scan has 7,747 candidates and 4,047 distinct strings. Of the candidates, 3,298 have reference hints. The Names tab contains 15,846 horse spellings and 6,806 personnel and organization records. These totals include internal fields and alternate scenarios. Some names need a spelling check. For example the biography for Rulership currently joins two fragments as “Ruler Ship”.

**Movies** links to 43 local timelines. All 1,396 one-second samples are available, including 621 samples without OCR flags. All 775 Movie OCR results link to the corresponding frame in context. The 207 distinct caption IDs in the existing movie layouts match the draft catalogs. Ten of these IDs are already in the build. Moving text can be absent from the nearest sample. Short captions can fall between samples entirely.

- [EV01](../work/source/japanese-review/films/EV01.html) shows the final English title alongside earlier captions awaiting work. EV01–EV15 have partial caption layouts.
- [EV16](../work/source/japanese-review/films/EV16.html) through [EV39](../work/source/japanese-review/films/EV39.html) all contain Japanese captions. The movie subjects and sampled scenes are indexed. Individual caption rectangles and exact display times are outstanding.
- The [opening](../work/source/japanese-review/films/WP7OP.html), [credits](../work/source/japanese-review/films/WP7ED.html), [publisher logo](../work/source/japanese-review/films/KTLOGO.html) and [previews](../work/source/japanese-review/films/PREVIEWS.html) have separate timelines. OCR also misreads some English and scenery.

## Typography and visual checks

The native plan selected a common size and baseline offset within each of 87 groups covering 1,212 placements. This pass added 67 placements on nine native pages. All nine decoded ISO pages matched their reviewed previews and both copies of the status badges matched each other. The changes preserved the archive offsets and uncompressed sizes.

| Pages | Changes |
| --- | --- |
| [048-01](../work/source/japanese-review/images/048-01.png), [564-00](../work/source/japanese-review/images/564-00.png) | Farm scenarios and race entry decisions |
| [218-00](../work/source/japanese-review/images/218-00.png), [248-07](../work/source/japanese-review/images/248-07.png) | Shares heading and offering states |
| [305-13](../work/source/japanese-review/images/305-13.png), [380-01](../work/source/japanese-review/images/380-01.png) | Matching editor and report badges |
| [339-02](../work/source/japanese-review/images/339-02.png) | Finish order and race result headings |
| [463-00](../work/source/japanese-review/images/463-00.png), [463-09](../work/source/japanese-review/images/463-09.png) | Betting panel and menu choices |

The updated OCR set flags 158 images among 19,891 FTX variants and five disc images. The three flags on the new pages were English text misread by OCR. The separate printed bet slips, newspaper graphics, gallery photos, race boards and other artwork still require review. The nine new pages have been checked as decoded assets. Their individual gameplay states and any overlays remain unverified.

In muted PPSSPP 1.17.1 with external texture replacement disabled, each of the [ten tabs](../work/ui/runs/v0441-tabs.png) opened at the expected alphabetical position. Navigation returned to the first tab. The win fields use the full row for [one](../work/ui/runs/v0441-100522-309859.png) or [two](../work/ui/runs/v0441-100516-469391.png) races. With [three](../work/ui/runs/v0441-100528-365337.png) or [four](../work/ui/runs/v0441-100525-663429.png) wins, the shared rows divide the available width in proportion to the names. Long pairs can still appear narrow. The [balance graph](../work/ui/runs/v0441-100603-300098.png) shows matching widths and right alignment at both limits, and 255M yen in the legend.

## Local verification

The builder authenticated 1,782 changed install-cache blocks. The original v1.02 ISO and xdelta reproduced the tested ISO byte for byte. The HD build uses an appended executable and requests expanded memory. Physical PSP hardware, install-data gameplay, other financial scales, every dynamic screen and all story branches remain untested.

| File | SHA-256 |
| --- | --- |
| Stock v1.02 ISO | `ceb972e02db46b2ddcecfac94061ce637d648502c78ecec5c896cc2f6df0d106` |
| 0.4.41 ISO | `31cea4e3389b108ea6a5afde95271db1e5933b6dfd10ca66f2baef95c373f522` |
| 0.4.41 xdelta | `603d9f9deebfe8cfe9b26ecd9817054e7102d094b1f40272787b4bb4485be21b` |

Rebuild using the 0.4.35 instructions with a fresh output filename. Recreate the local index using `tools/japanese_review.py IMAGE --write --pictures`, the texture OCR script and `tools/review_index.py`. The film timelines use the existing local movie samples and their OCR. Refresh both whenever a PMF changes.
