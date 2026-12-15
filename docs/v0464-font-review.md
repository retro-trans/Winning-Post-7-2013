# Horse and trainer typography in 0.4.64

Tested the local HD ISO in muted PPSSPP 1.17.1 using the January 1984 career. No career save was overwritten.

| Screen | What the replay showed |
| --- | --- |
| [Horisky, Details](../work/ui/runs/v0464-005326-488619.png) | Kikuka Sho uses the same face as the other detail values. The two-word coat fits before the shoulder button. |
| [Horisky, Results](../work/ui/runs/v0464-005328-169608.png) | Tenno Sho (Spring), Nikkei Sho and American JCC fit. G1 and G2 use Latin glyphs. Finishing places 2, 2 and 6 are legible. |
| [Alternate Results](../work/ui/runs/v0464-005345-738645.png) | The position markers fit between the favorite and running style columns. |
| [Trainer introduction](../work/ui/runs/v0464-005548-657422.png) | Yuusuke Nohara, Age 57, Male and Miho fit across the header. Rank 40 and runner Jewelry Shine are clear. The same layout serves Makoto Fuda. |

## Fit checks

The [display catalog](../work/translation/en/results-races.en.json) adds 129 short forms and retains 16 existing ones. Long sponsor names, explanatory text and racing terms such as Tokubetsu are abbreviated only in compact fields. The [checker](../tools/check_racing_ui.py) verified all 4,076 directory entries against the original English catalog and measured all 2,038 short entries in both Results paths and both Major Wins layouts. The limits after padding are 93 and 150 native pixels respectively.

The introduction panel uses a 205 × 80 source rectangle and the same 12/7/12 metrics for trainer and breeder values. The renderer supplies 2× captions and position markers. The four position styles retain the stock 15 × 15 rectangles. The breeder panel was checked in the generated atlas. The replay covered the trainer panel.

## Build verification

The executable uses the existing 64 MB profile. Physical PSP behavior remains unverified. The script scan found zero Japanese rows among 17,998 messages and zero Japanese biographies among 1,474 links. The generated-name checks passed. Decoding the patch against the Japanese v1.02 ISO reproduced the tested ISO exactly.

| File | SHA-256 |
| --- | --- |
| ISO | `A231A054ADBCF355CFF19DA23F1B3C6202C4B13538C699D0585672DE1FBFBAED` |
| xdelta | `568998DF26D98B7E0FE7112A32CA1FE69935C700472B6C7104EBE45057FB3C1E` |
