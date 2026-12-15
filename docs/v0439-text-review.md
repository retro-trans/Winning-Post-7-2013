# Text review for 0.4.39

[Open the local search index](../work/source/japanese-review/index.html) · [Screen captures](../work/ui/v0439-text-review.json) · [Earlier screen checks and reproduction steps](v0435-text-review.md)

## Remaining Japanese

The installed message scan covered 17,998 row IDs and 147,641 literal spans. All 2,059 rows containing Japanese still matched the original v1.02 data byte for byte. A residual pass found no further runs of at least three Japanese characters outside the parsed spans. Short control operands, substitutions and dynamically assembled messages still need context.

| Bank | Rows | Content |
| --- | ---: | --- |
| B09 | 162 | Jockey events. Search for “English draft” to find 78 rows with drafts awaiting integration. |
| B10 | 226 | Auctions |
| B46–B58 | 1,286 | Horse biographies and articles |
| B59 | 385 | Management and other events |

Other tabs of the index cover less certain sources. All source text and screenshots remain local.

- **Executable** has 7,748 candidate fields with 4,048 distinct strings. Of these fields, 3,299 have a direct data pointer or a code reference hint from relocation records and nearby instructions. Searching “Embedded start” finds 92 additional candidates included in the total, such as a name-reading prompt. Some entries point into binary tables or are superseded by HD replacements. Confirm usage before translating.
- **Names** includes 15,846 horse spelling pairs and 6,806 fields from 18 personnel, club, owner and farm files. The counts include both scenarios. Kana sort keys can refer to racing aliases. The Roman spellings of some fictional or foreign names remain provisional, especially entries based only on katakana.
- **Data tables** links to 77 of 109 tables with possible text. The 225,294 raw matches include binary coincidences and duplicate data. Use the parsed names tab first.
- **Art review** covers 108 selected pages. **Art OCR** flags 157 images from 19,891 FTX palette variants and five disc images. The images and OCR were reused from the unchanged texture archive. Some labels are covered by HD replacements at runtime. The gallery contains race photos and saddlecloth lettering. The KT publisher splash includes Japanese logo lettering. The older save slot retains Japanese in its original description.
- **Movie OCR** flags 775 of 1,396 frames sampled at one-second intervals across 43 PMFs. This can miss transient captions. Review the event movies, newspaper graphics, betting forms and race boards in their actual presentation before marking the visual inventory complete.

## Typography and testing

The **Native type** tab indexes 1,145 placements in 76 groups. Each entry links to its page and shows the cell position, dimensions, size and baseline. It reflects the current build plan before the HD overlay. The HD list renderer includes 251 heading variants, including ten narrower results crops, and 98 badge variants. Text can narrow horizontally when a name exceeds a fixed field.

The muted PPSSPP 1.17.1 checks used a January 1984 save with external texture replacement off.

- [Farm list](../work/ui/runs/v0439-farms.png) covers all 25 rows. The winner and race fit next to earnings, including Erimo Lola and Kinko Sho. The longest combinations still look dense.
- [Weekly board](../work/ui/runs/v0439-board5.png) shows English courses, names and race times. The original racing origin symbols remain separate from the horse name.
- [Gift list](../work/ui/runs/v0439-gifts.png) and [parent columns](../work/ui/runs/v0439-parents.png) cover all 75 horses. [Sire and dam](../work/ui/runs/v0439-094348-400501.png) and [dam and sire line](../work/ui/runs/v0439-094349-934787.png) show the revised column widths at full size.
- [Results](../work/ui/runs/v0439-094353-338304.png) and [alternate results](../work/ui/runs/v0439-094354-856364.png) show three prior races for Sakura Gaisen. Both views use 13-unit text height. T and D precede the distance in metres. Jockey names use the short form.

The 69 breeding staff and personnel records use exact name matches. Both scenario copies were compared while building. The builder also checked 859 populated jockey and trainer records. Other display paths and edited names require runtime testing. The 224 breeder entries and staff spellings are distinct catalogs.

## Local build

The installer authenticated 1,668 updated cache blocks. The original ISO plus the xdelta patch reproduced the tested image byte for byte. This is a PPSSPP HD build with an appended executable and expanded memory request. Physical PSP memory limits, install-data gameplay and every story branch remain unverified.

| File | SHA-256 |
| --- | --- |
| Original v1.02 ISO | `ceb972e02db46b2ddcecfac94061ce637d648502c78ecec5c896cc2f6df0d106` |
| 0.4.39 ISO | `570cca51f30694876a401486ec224a98c1d16b1299674a060fe82bdd80d00ebf` |
| 0.4.39 xdelta | `6e093c69deab37d09bb65f1995aeceb6dce69173db74c2d5457c43491ebd4f03` |

Use the procedure in the earlier review with version 0.4.39 in the output filename. Rebuild the local text reports with `tools/japanese_review.py IMAGE --write` and then `tools/review_index.py`. Regenerate pictures and OCR when the source artwork changes.
