# Text review for 0.4.60

[Previous review](v0459-text-review.md) · [Search local evidence](../work/source/japanese-review/index.html)

## Screen checks

Checked these views in a separate muted PPSSPP 1.17.1 profile using a copy of the January 1984 save. Screenshots include intermediate layout checks during development.

| Screen | Result |
| --- | --- |
| [Trophy shelf](../work/ui/runs/v0460-161557-946247.png) | Satsuki Sho is centered without its explanatory subtitle. All 22 achievements and 59 race titles have short display forms and a 12/8/14 font. The builder measures all 81. |
| [Eclipse tree](../work/ui/runs/v0460-161530-033379.png) | Guersant, Yodo Hero and Hokkai Dia now use the same type as Neckar and Waidwerk. Checked all 457 distinct Japanese names in the two scenario tables against the English mapping. Later generated horses and custom names remain untested. |
| [Horse Bios](../work/ui/runs/v0460-163935-252296.png) | Checked Admire Japan through [page two](../work/ui/runs/v0460-163213-279451.png) and [page three](../work/ui/runs/v0460-163221-954657.png). [A Shin Forward](../work/ui/runs/v0460-163920-632865.png) exercises a new overflow page. |
| [Display](../work/ui/runs/v0460-163250-499057.png) and [Sound](../work/ui/runs/v0460-163256-756394.png) | Rebuilt the headers, rows, button labels and selection values for member 217 at double resolution. Matched the six headings to the icon centers and retained the game's state tinting. |
| [Pedigree](../work/ui/runs/v0460-164328-179738.png) | Checked all 16 rightmost names. Six-pixel text lost fine strokes, while the old eight-pixel letters touched adjacent rows. The seven-pixel style uses a five-pixel narrow advance, with its origin raised one unit. The final Horisky card also shows the gap before the R button and the localized Open class. |

## Articles

The [catalog](../work/translation/en/horse-bios.en.json) supplies 1,286 new English articles from B46.014 through B58.099. The other 188 English links remain intact. The first pass used Qwen3-4B-Instruct-2507 locally, with the project's horse and race names. A targeted second pass generated alternatives for 315 articles with suspect names, pronouns, racing terms or characters. I checked selected passages against the source and edited the English, including the full group from Admire Aura through Admire Jupiter. Admire Japan challenged the favorite Deep Impact in the Yayoi Sho. The revised account also distinguishes his Derby result from his front-running second in the Kikuka Sho.

All new articles passed automated character, buffer and pagination checks. The meaning and English of every paragraph have yet to receive a complete human review. Race names, placings and references to relatives or rivals are the main remaining accuracy risks. The [message checker](../tools/check_message_pages.py) follows all 1,474 historical links, checks for residual Japanese and compares the installed text of each new article against the catalog. Four entries retain five calls for the original gelding glyph. The panel expands these to the word “gelding.” The [Arashi check](../work/ui/runs/v0460-164201-478584.png) shows the G header and the expanded term in the body.

## Archive and limits

The installed message archive occupies 4,021,504 bytes starting at sector 665160. All 17,998 logical rows resolve uniquely across 101 pages, including 1,227 overflow rows. Every page fits the original 64 KiB cache slot. Both directories, the remap table, 1,817 install-cache blocks and 1,338 UI references were checked. This HD executable uses the extended 64 MB memory configuration and PPSSPP-specific drawing hooks. Physical PSP operation is unverified.

The [local inventory](../work/source/japanese-review/index.html) identifies 385 untranslated message rows in B59. Executable candidates, native textures and movie frames require separate confirmation. The Japanese date on an existing PSP load thumbnail comes from the saved data. The original save was left untouched. A separate [weekend results view](../work/ui/runs/v0460-164243-984915.png) still squeezes some jockey names and uses a native badge for foreign runners. Check long names against factor icons when the additional pedigree overlay is enabled.

The 12,262,403-byte xdelta applied to the original Japanese v1.02 ISO reproduced the 1,386,950,656-byte English ISO with a matching SHA-256 hash.

| File | SHA-256 |
| --- | --- |
| ISO | `4AA6A5273B75A9D432F363CC7F0308E8369BD895B45C89EF2F340C84E4EC4C5F` |
| xdelta | `0A924CBAF66AEF7946117CEFAD93B82F988EB1946B1B53D828CCA4A164CE4F94` |
