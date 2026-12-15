# 0.4.88 Horse cards and the farm introduction

The [Results placeholder](../work/ui/runs/v0488-result-test.png) reads “Not yet stabled”. The original describes a horse that has yet to enter the trainer's stable. The display helper at file offset `0xD82B0` centers the English label over the same row and restores the previous font before drawing the rest of the card.

The three Stable cells at `0xD721C`, `0xDF63C` and `0xE06DC` now measure the training base, separator and trainer together. The stock renderer halved the advances for some names that were only slightly wider than the column. [Miho / Takayoshi Nidera](../work/ui/runs/v0488-nidera.png) now fits at 125 native pixels in a 135-pixel cell. [Ritto / Makoto Fuda](../work/ui/runs/v0488-stable.png) uses the save's own data.

I used the debugger in a muted PPSSPP profile to supply the long trainer string and trigger the pre-entry display condition on the first row of an existing horse's record. The other results in the screenshot belong to the test horse. No career was saved. The executable in these previews matches the final executable byte for byte. The only message that changed afterwards was B22.054.

## 2014 farm dialogue

In the [previous build](../work/ui/runs/v0488-manager-before.png), selecting Gen Ogawa inserted his Japanese surname twice. Both calls returned the family name directly from the roster. The dialogue now uses both name components to look up the same English spelling as the contract screen and returns the surname. The unnamed foal uses the same display formatter as the auction card. The changes affect display only.

- **Accuracy** — Compared B22.053–056 in order. All three versions of B22.054 recall the manager, mention the request to discuss the horse and suggest visiting immediately. The next scene explains the horse's progress. The editor removed the early assumption about that progress.
- **Editorial review** — Kept the casual invitation and the more formal reply distinct. Removed the repeated explanation that the manager had something to say. The speaker and manager references remain explicit. No gender was inferred.
- **Proofreading** — Checked punctuation and spacing around both surname insertions and the foal in each version. The installed row retains the three branch conditions and all nine name substitutions. No unresolved reading remained for the tested manager.

In a new 2014 game on the [final build](../work/ui/runs/v0488-manager-final.png), I selected Gen Ogawa after buying Run For The Dream '12. Satsuki Yasuda used “Ogawa” twice, and the foal's name and year fit on the second line. The debugger paused at the dialogue call to prevent skipping the line. The game supplied both names. The other two branches were checked from the installed message data.

## Build checks

The racing UI, message page and generated name checks passed. Decoding the xdelta against the Japanese v1.02 ISO reproduced the test ISO byte for byte. This local HD build keeps the existing 64 MB memory setting. The extra code and the expanded executable have not been tested on physical PSP hardware.

| File | SHA-256 |
| --- | --- |
| ISO | `6c8b2ab62a6e4c0c7dc5df802b83cd52a521b169166be7cba815e7942545f362` |
| xdelta | `5bb0cd9468713faecf4e3e4e4ea2a722526a5ed2cf44e94a9d1fb6cbc53c4f93` |
