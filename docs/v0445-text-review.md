# Text review for 0.4.45

[Open the local translation index](../work/source/japanese-review/index.html) · [Screen checks and hashes](../work/ui/v0445-text-review.json) · [Earlier Versus review](v0443-text-review.md) · [Script and movie review](v0441-text-review.md)

## Where to look next

The local index covers all 17,998 message rows, 638 populated archive members, 19,891 texture variants, five PNGs and 43 movie timelines. The full Japanese text stays in local review files.

| Area | Remaining work |
| --- | --- |
| Script rows | 35,365 Japanese spans in 2,059 rows, each identical to the original game. B09 has 162, B10 has 226, B46–58 have 1,286 and B59 has 385. Of these, 78 B09 rows have English drafts awaiting review and integration. |
| Referenced text | 3,137 offsets grouped into 2,593 exact strings. Of these groups, 2,493 contain Japanese and 100 contain only full-width Latin or numeric characters among the detected scripts. Internal data and names are included. |
| Executable | All 7,713 candidates, including 133 full-width Latin or numeric entries. Unreferenced copies can remain after relocation. |
| Names | 15,846 horse records and 6,806 personnel or organization fields. Two HR_LH names appear in both scenario copies. Their on-screen roles are unconfirmed. |
| Artwork | 156 OCR flags, 108 selected pages and 1,462 planned native placements. Verify the HD overlays, including conditional race panels. |
| Movies | 775 flagged samples. One-second sampling can miss brief captions. |
| Data tables | 225,330 possible fields across 109 inspected tables. Many are binary data or names already indexed. |

Search **Referenced text** for “Format string” to find 137 groups with substitutions. “Name match” finds 597 groups matching existing name fields. “Review in game” finds 1,563 groups without these or other specific tags. The index retains every offset and groups by the unmodified string, including spaces. References alone cannot confirm that the player sees the text.

The revised scan of 0.4.44 exposed 42 Japanese strings with full-width spaces, nine containing trademark glyphs and 150 additional full-width Latin or numeric strings. The reviewed translations cover saving, linking a PS3, training, travel costs, race conditions, wagers and payout headings. The only remaining referenced result with an ideographic space is the full-width JC abbreviation. No referenced Japanese trademark prompts remain in this scan.

## Typography

[Custom Race](../work/ui/runs/v0445-105128-290329.png) shows the outlined entry headings. The [North American list](../work/ui/runs/v0445-105136-700388.png) includes the two longest track names. Every region header uses 16/10/16 for full width, half width and height. All 62 track names use 14/8/14. The maximum measured width is 76 pixels for Louisiana Downs.

The [Series Mode table](../work/ui/runs/v0445-104933-034570.png) has four headings with matching bottom edges. Their visible left edges match the first three rows within one capture pixel. Compared with [0.4.44](../work/ui/runs/v0444-104353-727713.png), Series and Rules move four pixels right and Race and Points move two. On [Dubai WC Day](../work/ui/runs/v0445-105012-077429.png), Dubai Golden Shaheen fits with the regular spacing.

In muted PPSSPP 1.17.1, 33 selections covered all 32 series. The 468 data draws used 14/8/14 and the two page counters used 12/6/10. Both the series and track traces matched the 0.4.44 traces byte for byte. The traces contain the text and the three recorded font bytes for each call.

## Verification

Run `python tools/check_racing_ui.py work/output/WP7-2013-English-v0.4.45-PPSSPP-HD.iso` from the project root with the local 0.4.24 base in place. The check validated 559 original references for 368 strings across three catalogs, including 117 relocated strings. It also checked formatting tokens and the unchanged password and dispatch tables. The archive directory and message data match 0.4.44. The build authenticated 1,826 updated cache blocks. Decoding the xdelta against the original v1.02 ISO produced a matching SHA-256.

These checks do not exercise every career event, error prompt, save operation, PS3 connection or news layout. Expanded memory and the extended executable remain untested on a physical PSP.
