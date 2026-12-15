# Versus review for 0.4.43

[Local translation index](../work/source/japanese-review/index.html) · [Captures and hashes](../work/ui/v0443-text-review.json) · [Previous captures](../work/ui/v0442-text-review.json) · [Message and movie inventory](v0441-text-review.md)

The local search page has 7,650 executable candidates with 3,966 distinct strings. Of these candidates, 3,175 have reference hints. Some matches are internal data or words left behind after redirection. Search the Script rows tab for 35,365 Japanese spans in 2,059 unchanged original rows. The ten tabs passed navigation, pagination and search checks.

Native text covers 1,462 placements across 110 groups. The 0.4.42 artwork added betting slips, tactics, race result boards and Versus labels. OCR flagged 156 art images and 775 movie frames across the project. English text and scenery cause some flags. Gameplay checks are still needed for conditional layouts.

## Live review in muted PPSSPP

- [Versus](../work/ui/runs/v0443-103200-238833.png) and [Custom Race](../work/ui/runs/v0443-103119-156162.png) show crisp HD buttons. The top status line still mixes widths.
- Checked all five track groups. Compare [North America before](../work/ui/runs/v0442-102049-501019.png) and [after](../work/ui/runs/v0443-103129-036669.png). Monmouth Park and Louisiana Downs still trigger a narrower width.
- [Distances](../work/ui/runs/v0443-103139-765724.png) use meters. The [going menu](../work/ui/runs/v0443-103141-501516.png) includes Random. Both exit prompts appear in English.
- The [32 race lists](../work/ui/runs/v0443-all-series.png) include narrow names such as Prix de l'Abbaye de Longchamp. Changing pages preserves the selected row. The capture manifest gives the series ID for each cell in reading order.
- [Password entry](../work/ui/runs/v0443-103541-040189.png) keeps the original kana and digits for compatibility. Input and destructive save operations were outside this test.

## Build checks

All 138 references reach the expected English bytes, including 30 relocated strings. The password tables are byte-identical. The only changed native page, 315-01, matches its exported preview. Message data, archive positions and uncompressed sizes are unchanged. Reconstructing the image with the original disc and xdelta produced a matching SHA-256. The extended executable and expanded memory settings remain unverified on a physical PSP.
