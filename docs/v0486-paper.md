# 0.4.86 Race paper pedigree facts

When the Paper substitutes family information for past results, it shows one fact per runner. The game chooses a race won by the dam, a notable offspring of the sire, or a race won by the sire. The two layouts for these records previously used vertical text and a 22-byte copy. They now use horizontal lines, the complete display name and the same English race lookup as the main heading.

The number in a pedigree cell identifies its runner. Square moves to the next visible horse. The triangle and the footer follow the selection. For example, the footer for French Shoes lists Stay Gold as the sire and Dai Quick as the dam. The name under “Sire's Top Foal” refers to an offspring of the sire and can be different from the selected runner.

When all runners show pedigree facts, the side labels read “Pedigree” and “Detail.” Fields with previous starts retain “2 Back” and “Last.”

## Verification

I used a copy of a May 1987 career in muted PPSSPP. No career was saved.

- The [ordinary field](../work/ui/runs/v0486-ordinary.png) still shows the [previous races](../work/ui/runs/v0486-past-starts.png).
- For the [pedigree preview](../work/ui/runs/v0486-sample.png), I selected the pedigree display branch in the debugger and supplied the name IDs for Orfevre, Gentildonna, Ingrandire and Curren Black Hill plus one race ID. These examples demonstrate the layout and are not the Kyoto runners' actual family records. Square moved the marker and footer to [No. 3](../work/ui/runs/v0486-selection.png).
- The [mixed field preview](../work/ui/runs/v0486-mixed-check.png) shows pedigree facts alongside actual race form. The marker stayed with No. 15 after panning and selecting. The separate guest byline at the left remains Japanese.
- Racing UI, message page and generated name checks passed, including all three headings and 18,457 horse and race labels in the pedigree cells. Applying the xdelta to the Japanese v1.02 disc produced a byte-for-byte copy of the local ISO.

The HD profile uses 64 MB. The footer reserves 24 more reusable glyphs, and pedigree facts can add a marker, number and divider to the sheet. Physical PSP memory use and rendering are unverified. The changes affect display only.

| File | SHA-256 |
| --- | --- |
| ISO | `7529037505bc45301fd28fedfa42a0b8bf84cda662ecd92ce57c8faca2012e5f` |
| xdelta | `52caa9391130df81ee9f70166d25de580f70b98e99f3b0b84797d4e084b0ccb3` |
