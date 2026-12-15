# Japanese text and typography review for 0.4.35

Open [the local search page](../work/source/japanese-review/index.html) after generating the reports. The contents of work/source stay local. The search page normalizes half-width and full-width text. Select a tab before searching. A row ID opens its source report. Image links open a texture or a sampled frame.

## Installed script

The scan checked all 17,998 row IDs against the stock image. The 2,059 rows below still contain Japanese literals and were byte-for-byte identical to their stock payloads. The other rows include control-only records. The difference between these counts is not an English completion percentage.

| Bank | Japanese rows | Review focus |
| --- | ---: | --- |
| B09 | 162 | Jockey events and milestones. Search for “English draft” to find the 78 rows already present in the post-parade draft but absent from the built game. |
| B10 | 226 | Auction dialogue |
| B46–B58 | 1,286 | Horse articles and biographies |
| B59 | 385 | Management and other events |

The extractor follows literal starts, tabs, line breaks and formatting controls. A second pass masks the parsed spans and looks for residual runs of three or more Japanese characters. It found none. Single bytes can be control operands. Names and other values supplied at runtime require separate review. The scan cannot establish which story branches are reachable.

The B62.112 farewell was reviewed in context and proofread with its preceding English text. B59.164 and B59.212 preserve the letter formatting and pauses. The B20.185 line break was moved in both prompt variants without changing the control sequence. Check the final wrapping on the edit import route.

## Other sources

| Area | Scope | How to use it |
| --- | --- | --- |
| Executable | 7,659 candidate fields with 3,970 distinct strings | Search by ELF file offset or text. Confirm the rendering call. The read-only region contains lookup keys and binary coincidences. |
| Names | 15,846 horse spelling pairs and 60 personnel records across both copies | Look up the original ID and stock Latin spelling. Some screens already prefer English. Check spellings against the glossary. |
| Archive | 638 populated records, 109 tables scanned and 77 with candidate fields | Search for the filename, then open the per-member JSON. The 225,294 matches include audio bytes, structured numbers and strings duplicated in other tables. Do not treat this total as a translation count. |
| UI textures | 356 FTX files, 19,563 pages, 19,891 palette variants and 5 disc PNGs | Art review lists 108 manually selected pages, including partially localized ones. Japanese OCR flagged 157 images across the full export. The lists can overlap. Compare the in-game draw with the original texture because HD overlays can replace Japanese artwork. |
| Movies | 1,396 one-second samples across all 43 PMFs | 775 frames flagged by OCR. Fast captions, logos and low-contrast text can escape recognition. Compare with the caption layouts in work/ui and the existing movie drafts. |

Priority runtime checks include manager and horse substitutions during farm dialogue, horse biography navigation, race presentation and betting, short units, newspaper banners, gallery lettering and movie captions. Keep decorative lettering and unused lookup keys separate from live interface labels. Previously saved PSP slot descriptions retain their original language until the game writes new metadata.

## Typography and verification

The native planner selected one size per group across 1,145 labels in 76 groups. It measured the actual typeface at four times the drawing resolution, calculated common legal baseline offsets and checked cell extents. HD sprites have their own metrics in tools/hd_ui.py and the UI manifests. Narrow columns may compress long names horizontally while keeping their height. The farm list still mixes native and HD headings. Assess those headings and long names on additional screens before claiming uniformity throughout the game.

The [capture manifest](../work/ui/v0435-text-review.json) points to local screenshots. All 25 farm cards in the Week 1 save were cycled in 0.4.35. The farm result now shares a row with the horse. The 54 Legends list names, details for selected horses, 0% progress, status and year, and a new English save description were checked. The 11 dictionary groups were cycled in 0.4.34. Earlier setup checks in 0.4.33 included the four profiles, registration, keyboard, calendar and auction through Week 1. Some labels have only been tested by rasterizing and inspecting the atlas.

During 0.4.34 testing a temporary live instruction change stopped PPSSPP. The final build was compiled from the reviewed base, booted separately and tested without that live edit. PPSSPP 1.17.1 ran muted with external texture replacement disabled. The emulator logged JIT warnings and missing optional DLC probes. No physical PSP test was performed. This HD build retains the expanded memory request and appended executable. Do not assume compatibility with a 32 MB PSP. The builder preserves archive extents, verifies written data and authenticated 1,668 changed install-cache blocks. An actual install-data playthrough remains unverified.

## Reproduce locally

Use the project environment and the reviewed 0.4.24 ISO with the original v1.02 ISO in the project root. The build command expects a new output path. The native atlas pass requires the install-cache helper described in [localization](localization.md).

```powershell
$iso = 'work/output/WP7-2013-English-v0.4.35-PPSSPP-HD.iso'
python tools/hd_console_font.py work/source/v0424-segoe-reviewed.iso $iso --ui-compiler .venv/Lib/site-packages/ziglang/zig.exe --install-cache-helper work/source/libkirk-v1.20.4/install_cache.exe
python tools/japanese_review.py $iso --write --pictures
powershell -NoProfile -ExecutionPolicy Bypass -File tools/ocr_textures.ps1 work/source/japanese-review/images work/source/japanese-review/art-ocr.json
python tools/review_index.py
```

The movie tab additionally reads work/source/movie-hd-ocr.json and work/source/movie-frames-1s. Regenerate those from the same image when movie data changes. The final build reused the earlier sample set after checking the movie files. The seven changed native images were re-exported and rescanned after the first full OCR pass.

The 0.4.35 xdelta was decoded against the unmodified v1.02 ISO. The decoded and built images had the same SHA-256.

| File | SHA-256 |
| --- | --- |
| Stock ISO | `ceb972e02db46b2ddcecfac94061ce637d648502c78ecec5c896cc2f6df0d106` |
| 0.4.35 ISO | `b41a221826ce23b26b9e10ff3762d25e0777e20c72a8a52ff2adfb9e4f23e411` |
| 0.4.35 xdelta | `c67cd2c244b9e18c4d973caefd8edb209973def8f7aebcc646dd5d87ecb593e5` |
