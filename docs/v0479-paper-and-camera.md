# Newspaper and race camera in 0.4.79

## Reading the paper

The green text before the numbers gives the bet type. The game draws it from six areas of the Paper artwork, including two layouts for the lower block of picks. The translated labels leave the numbers, connecting lines and tipster portraits intact.

| Original | In game | Meaning |
| --- | --- | --- |
| 馬連 | Quinella | First two horses in either order |
| 枠連 | Bracket Q. | The brackets of the first two finishers in either order |
| 馬単 | Exacta | First two horses in finishing order |
| 3連複 | Trio | First three horses in any order |

See the [first two picks](../work/ui/runs/v0479-tips.png), [Exacta](../work/ui/runs/v0479-exacta.png) and [lower picks](../work/ui/runs/v0479-grid.png). The decorative Japanese lettering in the tipster logos and the separate guest byline are unchanged.

The arrow now sits in the runner number row. The four labels below it distinguish foreign-bred horses (Import), horses visiting from abroad (Visitor), horses with earlier regional starts (Ex-NAR) and regional entrants (NAR). See the [JRA guide to race symbols](https://www.jra.go.jp/keiba/rules/).

The name catalog spells the dam's name “Par ci Par la”. The old line breaker filled the first line and left “la” alone. The new one minimizes the wider line when two lines suffice. The [layout test](../work/ui/runs/v0479-layout-test.png) uses temporary display values for Iron Kammuri, Par ci Par la and the four marks in a different Kyoto field. The numbers and parentage in that test are illustrative. The save was left unchanged.

## Live race

The ticker used to round the advance of every character and add one extra unit. It now keeps the fraction from one letter to the next and uses the font's letter-pair spacing. The camera caption is centered by the width of the printed name and suffix, excluding the color change. Its local buffer holds the full name and suffix.

Tested [Live Cam](../work/ui/runs/v0479-live.png), [Favorite Cam](../work/ui/runs/v0479-favorite.png) and [Shin Brown Cam](../work/ui/runs/v0479-camera.png) in a muted PPSSPP profile. The camera test used the horse in the May 1987 save.

## Checks and hardware

The racing UI, message pages and generated name checks passed. Checks cover all six installed label regions and the exact two-line pedigree split. The short-field Bracket Q. layouts were checked in the build only. The new artwork and display code add 262 KiB to the ISO. The build keeps the existing 64 MB HD profile. Physical PSP memory use and rendering remain untested.

The patch decoded against the Japanese v1.02 ISO matched the test build byte for byte.

| File | SHA-256 |
| --- | --- |
| ISO | `a969be04da723f868b7cf0bec2fbca91f7212897672c13ede7bacc8bc8636344` |
| xdelta | `3eecbf4d224d268a96cc40a9243721786a325fe908180c93df9552aa8b60302c` |
