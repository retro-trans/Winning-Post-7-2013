# Text review for 0.4.40

[Local search index](../work/source/japanese-review/index.html) · [Captures](../work/ui/v0440-text-review.json) · [Previous inventory and build instructions](v0439-text-review.md)

All 1,474 PH_HD records have a unique article. The English index preserves the underlying horse IDs, parent links and message IDs. The directory covers banks B46 through B58 plus B07.000–099 and B30.086–159. The Horse bios tab accepts a name in either language, a parent, a message ID or “Japanese in build”. Roman spellings come from HR_HN and the local name overrides. They still need editorial review.

The message file and archive directory match 0.4.39. Of 17,998 rows, 2,059 still contain original Japanese text. Of these, 1,286 are biographies. The executable scan found 7,747 candidate fields with 4,047 distinct strings, including 3,298 fields with reference hints. The runtime overlays and conditional paths require in-game checks.

A host test ran the C wrapper on all 188 English articles, using the game's proportional advances and comparing words after pagination. No words were lost. The longest article by page count was Transcend at six of nine pages. The fullest page contained 418 bytes of a 1,001-byte buffer.

Muted PPSSPP checks covered [A Shin Forward](../work/ui/runs/v0440-095821-059011.png), [A Shin G Line](../work/ui/runs/v0440-095825-468000.png), [the end of that article](../work/ui/runs/v0440-095844-667139.png) and [Finances](../work/ui/runs/v0440-095916-325026.png). Single race names and the negative graph limit still have excessive horizontal compression.

The builder authenticated 1,668 install-cache blocks. The stock v1.02 ISO and the xdelta reproduced the local ISO byte for byte. Expanded memory is required. Physical PSP hardware and install-data gameplay remain unverified.

| File | SHA-256 |
| --- | --- |
| ISO | `1eb4faa4d55da74c55a43fc55df2ab4b100ea1663a21359e4697f7de0912825d` |
| xdelta | `62788c438f72dde6376017d7d6219a7e0df81b4b5463751e2b8eefb41789d714` |
