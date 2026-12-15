# Text review for 0.4.61

[Previous review](v0460-text-review.md) · [Local text inventory](../work/source/japanese-review/index.html)

## Screen checks

Used a separate muted PPSSPP 1.17.1 profile with copies of the January 1984 saves. The name editor, owner and jockey captures are from intermediate builds. The other captures below show the final ISO.

| Screen | Result |
| --- | --- |
| [Horse card](../work/ui/runs/v0461-223034-779318.png) | OP means Open class. Its two Latin letters use the same type as the start and win counts. |
| [Manual entry](../work/ui/runs/v0461-193835-096011.png) | The horse and prefix editors open on Alphabet. The game accepted ABC. The nine-slot horse editor retains the original length checks. [Voice initials](../work/ui/runs/v0461-193837-730380.png) and [word choices](../work/ui/runs/v0461-193855-765662.png) use Latin labels. The final build also labels the space key Sp and removes the short-word stretch. |
| [Auto](../work/ui/runs/v0461-193916-953517.png) | Two consecutive selections produced Round Strong and [Side Beauty](../work/ui/runs/v0461-193918-723842.png). The game chooses its usual pair of voice IDs. The editor looks up their Latin forms, preserving pronunciation and the stored IDs. |
| [Assessment](../work/ui/runs/v0461-223053-982110.png) | The chart and ability panel now agree on Burst, Resolve and Smarts. The redrawn labels, traits and stable field fit the available space. |
| [Owners](../work/ui/runs/v0461-174314-573857.png) | Hidaka Co. is one of seven fixed company names in both starting scenarios. Its representative and active horse are separate fields. The active horse lookup produces Hidaka Diamond. Farms use English name and suffix lookups. |
| [Trainers](../work/ui/runs/v0461-223116-186429.png) | Age, gender and base fit across the header. Both regular jockeys use roster names. Compact season records fit the table. |
| [Jockeys](../work/ui/runs/v0461-174251-013809.png) | Checked the stable affiliation, career totals and earnings in millions of yen. |
| [Broodmares](../work/ui/runs/v0461-223130-367977.png) | Hagino Top Lady shows 142M yen, 1700–2500m, Difficult and Hagihara Farm. The list and the card agree. |
| [Meet schedule](../work/ui/runs/v0461-223105-842299.png) | Redrew 114 sprites in member 630, including 52 weekly labels. T means turf, D means dirt and F indicates a race restricted to fillies or mares. Distances are in hundreds of metres. M1 W4 means January, week four. |
| [Monthly accounts](../work/ui/runs/v0461-223204-968241.png) | Labels and numbers have separate columns. The report shows 158.85M yen in funds and a loss of 96.15M yen. The amount suffixes k and M mean thousands and millions of yen. |

## Verification and limits

The [UI checks](../tools/check_racing_ui.py) cover seven company names, five trainer dialogue lookups, four naming settings and 13 display formats. The post-naming line B22.081 had used a Japanese surname. The installed trainer calls were checked after that correction. The final dialogue and voice picker still need an in-game replay. Later generated names, custom names, partial edits to Auto names and every possible save combination have not been exhaustively tested.

The [message checks](../tools/check_message_pages.py) found 17,998 unique row starts across 101 pages. All 1,474 biography links lead to English text. The scan found no Japanese biography and 385 remaining Japanese message rows, all in B59. The machine-assisted biographies still need further editorial review. The inventory also lists possible text in executable data, native artwork and movies. These candidates require separate review.

The HD build targets PPSSPP with 64 MB of emulated memory. It changes executable display calls, font and texture data and the install cache. It retains the original save format. The MIPS build disables compiler-inserted division checks to avoid unsupported trap instructions in PPSSPP. Physical PSP compatibility is unverified. No release was published.

Applying the 12,341,657-byte xdelta to the Japanese v1.02 ISO reproduced the 1,388,550,144-byte test image byte for byte.

| File | SHA-256 |
| --- | --- |
| ISO | `58E0D6F1402DB6CADE2B30CBF359BC1FF8B3B9FBDC39EFD6A26CA15917885E6E` |
| xdelta | `3E47A82F9EF7B5BB580C45C2453D76D1C02A227352AD327EF9DC05C96C3A6B2D` |
