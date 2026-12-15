# Text review for 0.4.56

[Evidence and hashes](../work/ui/v0456-text-review.json) · [Previous review](v0455-text-review.md) · [Local search](../work/source/japanese-review/index.html)

The [old editor](../work/ui/runs/v0455-132248-425432.png) drew the four color chips on top of the captions. The [new color panel](../work/ui/runs/v0456-134043-641448.png) keeps 55, 31, 38 and 18 pixels between the dark label text and the swatch frames at 2×. The same gaps held in the [sleeve preview](../work/ui/runs/v0456-134027-892123.png). The bottom strip uses 18 px and the [menu](../work/ui/runs/v0456-134104-430427.png) uses 19 px at 2×. Both retain native fallbacks. Trim denotes the pattern color.

## In-game verification

The two pattern tables start at 0x491700 and 0x491754. All 21 body and 20 sleeve selections in the Week 3 editor drew the expected English string at (172, 156) with 12/7/12 metrics. [Three Hoops](../work/ui/runs/v0456-body-pattern03.png) previously measured 5/5/12. The widest label, Two Chevrons, used 56 of 62 native pixels for both [body](../work/ui/runs/v0456-body-pattern08.png) and [sleeve](../work/ui/runs/v0456-sleeve-pattern08.png). The next [Auto Tack menu](../work/ui/runs/v0456-134253-644992.png) has its own swatches covering the text.

Six [profile](../work/ui/runs/v0456-wk3-graph.png) transitions produced 176 calls with no Japanese or narrow-width flags. All 2,367 newspaper draws across 34 pages matched the wording, fonts and positions in 0.4.55. The local index has 222 panel draws, including the extra sleeve entry, and 13 working tabs. The refreshed native silks page had a false OCR hit.

The patch decoded to the ISO hash. All 1,338 UI references, 62 tracks, 32 series, eight purchase prompts and 1,819 authenticated cache updates passed. Only member 392 changed stored size. The new payload occupies 21,221 bytes. Archive offsets, uncompressed lengths, non-executable disc layout and 17,998 script rows match 0.4.55. Tested in muted PPSSPP. The 180,224-byte disc increase and new sprite memory use have no real PSP verification. The original career save was left untouched.
