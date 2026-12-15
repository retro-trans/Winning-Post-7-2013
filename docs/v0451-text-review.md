# Text review for 0.4.51

[Evidence and hashes](../work/ui/v0451-text-review.json) · [Previous review](v0450-text-review.md) · [Local search](../work/source/japanese-review/index.html)

The [race day catalog](../work/translation/en/race-day.en.json) adds 185 English labels across 210 references. It covers odds, form notes, race planning, the trainer card, bonuses, add-ons and system messages. The checker validated 94 relocated strings and all format arguments. Referenced candidate groups fell from 2,362 to 2,199. The 2,059 message rows containing Japanese remain unchanged. The odds, add-on and bonus screens need visual testing. The [development team interview](https://www.gamecity.ne.jp/products/products/ee/new/wp7/interview04_3.htm) informed the spelling Kappagi. The reading Donzaka and compact form comments remain provisional.

The [January weekend](../work/ui/runs/v0451-122927-540601.png) uses 15/7/15 for race winners and 12/6/12 for jockeys and times. All 15,846 stock Latin horse-name parts fit at width seven. Compound names can be longer. The [trainer card](../work/ui/runs/v0451-122941-771410.png) displays Age 57, Rank 40 and Jewelry Shine without overlap. The [upcoming race](../work/ui/runs/v0451-122956-922416.png) now matches the completed races. Kokura, 3yo Maiden, T 1800 and Hizawa are legible in separate columns.

The [alternate view](../work/ui/runs/v0451-123014-855407.png) still compresses the run style. The [editor](../work/ui/runs/v0451-122656-752343.png) shows the full horse name. At 0x1972C the game compared that name with the original Japanese spelling, routed the unchanged name to the custom name conversion and later displayed Kyowa Thu. No career save was written.

All 34 newspaper pages retained the checks from 0.4.50. The build passed 1,243 references, 62 tracks, 32 series, 1,824 authenticated cache changes and the decoded patch. The trainer graphic in archive member 236 compressed to 2,112 bytes from 2,638. Its unpacked size and all archive and file start positions stayed fixed. The executable grew by 1,284 bytes and the ISO by one sector. Only muted PPSSPP was tested. Real PSP loading and memory use remain unverified.
