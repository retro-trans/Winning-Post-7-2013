# Standings and stallion selection in 0.4.76

Tested in a muted, isolated PPSSPP profile in May 1987, week 1.

| Screen | Verified behavior |
| --- | --- |
| [Leading Owners](../work/ui/runs/v0476-owners.png) and [last page](../work/ui/runs/v0476-zero.png) | The first row reads 726.66M yen in this save. The last row reads 0 yen. The reported value of 77,844 units of 10,000 yen converts to 778.44M yen. |
| [Leading Breeders](../work/ui/runs/v0476-breeders.png) | The first row reads 915.48M yen. Both tables use the existing compact yen formatter. At one billion yen and above it displays up to two decimal places in the larger unit. |
| [Mating](../work/ui/runs/v0476-mating.png) | The picker draws a 45 × 20 crop at (275, 200) inside the 47 × 20 label. Its HD replacement uses the same typeface, size and color as Mating and Sire. |
| [Status](../work/ui/runs/v0476-private.png) | Private leaves space before Shizunai Stud and Hidaka Stud. Only the stallion roster's Status column substitutes this exact phrase. |

## Racecard proposal

### Keep the original columns

The [name layout comparison](../work/ui/v0476-newspaper.html) keeps the upper grid from the Kyoto captures. Select **Original** to see the vertical lettering. The two alternatives only demonstrate the name area of the sheet.

- [Horizontal names](../work/ui/runs/v0476-stacked.png) keeps each horse under its own marks and odds. The horse, sire and dam each have a separate band. The footer repeats the selected pedigree on one line for long names. See the [second half](../work/ui/runs/v0476-stacked2.png) and [native size](../work/ui/runs/v0476-stacked-native.png).
- [Linked rows](../work/ui/runs/v0476-linked.png) puts the same nine horses in a table beneath the marks. The highlighted row follows the selected column.

The two local backgrounds are `runs/v0473-card.png` and `runs/v0473-field.png`. The data covers 18 runners from one race. Other races, runner counts, longer names and the game's scrolling behavior still need in-game testing. The lower sections of the original newspaper would retain their existing layout.

### Horizontal table alternative

The [British Racing Post](https://www.racingpost.com/news/find-out-what-is-new-on-the-updated-racing-post-racecards-agNRD5B1qzui/) lets readers sort by number or odds on small screens and puts tips and the verdict in the race header. The [US Daily Racing Form guide](https://tvg.equibase.com/newsite2/samples/drfDigitalPaperSample/files/basic-html/page74.html) groups the runner's number, name and odds together and identifies sire and dam in a separate part of each entry.

The [interactive study](../work/ui/v0476-racecard.html) uses the [first](../work/ui/runs/v0473-card.png) and [second](../work/ui/runs/v0473-field.png) halves of a Kyoto test field. The [480 × 272 screen](../work/ui/runs/v0476-native.png) shows nine runners per page. Br. is the bracket, No. is the runner number. Tinted cells carry the original bracket colors. The grid keeps each horse's number, name and odds in place when switching views.

| Preview | What it shows |
| --- | --- |
| [Tips](../work/ui/runs/v0476-preview.png) | The five tipsters' marks and the selected runner's pedigree. |
| [Pedigree](../work/ui/runs/v0476-pedigree.png) | Sire and dam for all nine runners, with the selected jockey and tips below. |
| [Form](../work/ui/runs/v0476-form.png) | Weight, sex, age, jockey and the grade and finishing position for the two most recent starts. |
| [Predictions](../work/ui/runs/v0476-predictions.png) | Three condensed columns with the number combinations from the [first](../work/ui/runs/v0471-paper-comments.png) and [last](../work/ui/runs/v0471-paper-long-comment.png) press captures. |

Select a runner with the mouse or up and down arrows. Left and right change pages. Space cycles through views. S toggles sorting by number or odds. Enter opens predictions or returns to the same runner. The 1× button shows the layout at native resolution.

The HTML references two local project captures for the track, frame and badges. Keep `runs/v0473-card.png` and `runs/v0473-paper-more2.png` beside the HTML in their existing subfolder. No racecard layout or controls changed in the ISO.

## Verification and hardware

The racing UI, message page and generated name checks passed. The patch decoded against the original Japanese v1.02 ISO matched the test ISO byte for byte.

This build keeps the existing 64 MB HD profile and adds 8 KiB to the ISO relative to 0.4.75. The additional label texture and display code have not been tested on physical PSP hardware. These changes leave save data, ownership records and prize values intact.

| File | SHA-256 |
| --- | --- |
| ISO | `d2487f89b9c0680a4419b552316a1a0f28d74b8e2ec845a7968a8429519e4d88` |
| xdelta | `7fd612c7096de055856e17080ed9c8cd2ec9201383b25cbf2cb13811ef4b96fd` |
