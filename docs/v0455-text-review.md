# Text review for 0.4.55

[Evidence and hashes](../work/ui/v0455-text-review.json) · [Previous review](v0454-text-review.md) · [Local search](../work/source/japanese-review/index.html)

## Horse profile

The [Week 3 graph](../work/ui/runs/v0455-wk3-graph.png) now shows Form, Fatigue, Weight, Miho Wood, B and With Crimson Bank. All ten cells in the timed workout use 10/6/10. The partner lookup uses both stored name parts and requests Latin only at the Graph call site. The internal comparison at 0x177048 is unchanged. Names over 64 pixels omit the prefix to make room. The width check covered eight training courses, nine efforts, four named gaits and 15,846 individual name parts. The second populated week, long compound names and edited names still need examples.

The [Details](../work/ui/runs/v0455-131937-285504.png), [Results](../work/ui/runs/v0455-wk3-results.png), [alternate](../work/ui/runs/v0455-wk3-alternate.png), [pedigree with factors](../work/ui/runs/v0455-wk3-factors.png) and [Stats](../work/ui/runs/v0455-wk3-stats.png) screens kept English labels. The smallest pedigree generation is still dense. A live trace covered 176 text draws during six tab changes. It found no Japanese and no narrow advances below five. From Details, run `tools/panel_review.py wk3 results=right alternate=select pedigree=right factors=select graph=right stats=right` under the project Python after scanning the matching ISO. Give each new run a fresh folder name. Rebuild the local index with `tools/review_index.py` to search all captured panels for that ISO.

Archive member 248 gained 70 native caption cells, including fallbacks for previously translated HD sprites. The indexed image and HD metrics use a common size within each role. Three OCR flags in the updated profile artwork came from English and icons on inspection. Nagamine and the compact terms on the advisory and breeding screens remain provisional. The [silks editor](../work/ui/runs/v0455-132248-425432.png) still has swatch overlap, and its pattern captions switch widths.

## Verification

The ISO and decoded patch matched. Only archive member 248 changed stored size. It fits the 169,984-byte slot at 106,943 bytes. Non-executable file locations and 17,998 message rows matched 0.4.54. The build authenticated 1,820 changed cache blocks. All 1,338 UI references, eight prompt variants, 62 tracks and 32 series passed. All 34 newspaper pages and 20 earnings values passed the previous replay checks. The 13 search tabs include six profile and five pattern captures. No save was overwritten. The additional 90,112 bytes on disc and the display routines have only been tested with muted PPSSPP.
