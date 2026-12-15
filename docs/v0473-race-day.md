# Race day and horse lists in 0.4.73

The test profile runs muted PPSSPP with a separate copy of the May 1987, week 1 save. The race is the Tenno Sho (Spring) at Kyoto, race 10.

| Screen | Check |
| --- | --- |
| [Foals](../work/ui/runs/v0473-foal-list.png) and [detail view](../work/ui/runs/v0473-age.png) | Koei Hope '87 shows F0 with a matching digit in both views. |
| [Broodmares](../work/ui/runs/v0473-distance.png) | On page 8 of 231, Hikari Homare shows Middle and Long Grace shows Vers. (Mid). Both leave space for Temper. |
| [Paper, runners 1–9](../work/ui/runs/v0473-card.png) and [runners 9–18](../work/ui/runs/v0473-field.png) | The Latin runner names, sires and dams read down each column. The game still highlights Shin Brown in red. |
| [Recent starts](../work/ui/runs/v0473-form.png) | Each runner has a jockey, stable and owner. Short captions distinguish the two previous races. |
| [Win / Place Odds](../work/ui/runs/v0473-win-place.png) | All 18 names match the paper. Both columns keep the original runner numbers and odds. |
| [Place Bets](../work/ui/runs/v0473-counts.png) | The eight counts have separate space beside their labels. The limit reads 300k yen and the starting total reads 0 yen. The [introduction](../work/ui/runs/v0473-intro.png) gives each amount a single currency unit. |
| [Standard](../work/ui/runs/v0473-standard.png) and [Formation](../work/ui/runs/v0473-formation.png) | Check the headings, instructions, runner numbers and pencil position. A single marked selection reads “1 bet”. |
| [Banker](../work/ui/runs/v0473-banker.png), [Ordered Banker](../work/ui/runs/v0473-bankers.png) and [Box](../work/ui/runs/v0473-box.png) | The three other slips use the same type treatment. The Box table lists combinations for two through ten picks. |

## Layout and compatibility

The paper uses clockwise Segoe UI glyphs, including a blank advance between words. The game still controls scrolling, clipping and colors. The name lookups leave the save data intact. Unknown names can fall back to the original spelling. The small recent-start cells use abbreviations such as Hanshin D. for Hanshin Daishoten.

The slip text uses twice the native resolution. The printed numbers follow the centers in [bet-marks.json](../work/ui/ftx/bet-marks.json). The game draws the pencil and marks separately. No wager was submitted.

The HD build uses the existing 64 MB profile. The additional textures, glyphs and code increase the ISO by about 1.6 MiB over 0.4.72. Graphics memory use and compatibility on a physical PSP are unverified.

## Verification

Both `tools/check_racing_ui.py` and `tools/check_message_pages.py` passed. The xdelta decoded against the original Japanese v1.02 image and matched the local ISO byte for byte.

| File | SHA-256 |
| --- | --- |
| ISO | `494534681a28c135fa9c02c7fc61afd520bb0c9588e0fdd01fd6e0ff6eadac5d` |
| xdelta | `0f6286e52e4efc09ef5d5c97a99d9f1b9212a5e13b4540cfd65896c9811fba81` |
