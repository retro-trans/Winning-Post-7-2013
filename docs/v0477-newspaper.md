# Race newspaper in 0.4.77

The Paper screen uses the horizontal names layout from the [0.4.76 comparison](../work/ui/v0476-newspaper.html). Read down a column from the tipster marks and odds to the bracket, runner number, horse, sire and dam. The race title and pedigree labels read left to right in the rightmost column.

![Nishino Raiden and both parents in the footer](../work/ui/runs/v0477-pedigree.png)

## Controls

| Button | Result |
| --- | --- |
| Square | Advance to the next fully visible runner, wrapping around the visible field. A triangle above the name identifies the selection. |
| D-pad | Pan the original sheet. Scrolling down leaves the selected horse and parents in the footer. |
| L / R | Jump to the tipsters' comments or back to the race heading. |
| Cross | Return to the race menu. |

## Verification

Tested the 18-runner Kyoto R10 Tenno Sho (Spring) in a muted, isolated PPSSPP profile. The [opening view](../work/ui/runs/v0477-paper.png) retains the red player horse. The marker and pedigree stayed together while moving to [No. 16](../work/ui/runs/v0477-field.png), viewing [form](../work/ui/runs/v0477-form.png) and jumping to [commentary](../work/ui/runs/v0477-tips.png). Reopening Paper reset the selection to No. 1. The odds screen opened normally afterward.

The racing UI and message page checks passed. The generated name check with `--cc gcc` ran the game's line planner on 15,120 names in each of the horse and parent layouts and 3,337 race labels. It checked width and preservation of letters. Very long entries can still be small in the narrow columns. Names outside the English font can show question marks in the footer. The original tipster artwork still contains Japanese lettering.

The layout reuses the game's text objects, with up to 144 reusable glyphs for the footer. The new panel hooks and additional objects have only been tested on the 64 MB PPSSPP HD profile. Physical PSP memory use and behavior on smaller fields remain unverified. The change leaves race data and save formats intact.

Decoding the xdelta with the Japanese v1.02 ISO reproduced the test ISO byte for byte.

| File | SHA-256 |
| --- | --- |
| ISO | `8cdec4342f08abb2307862f0b243c14f53c8c59d0e6eabff46111a4059e23bcd` |
| xdelta | `4b717874319258e5b86ab94918f53b3768611a2d75c933f5664d9a0b77590d0c` |
