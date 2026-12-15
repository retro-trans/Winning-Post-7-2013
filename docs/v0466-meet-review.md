# Race cards and schedules in 0.4.66

I replayed January 1984 in muted PPSSPP 1.17.1 with a copy of an existing career. I did not save changes to the career. These captures show the nine reported layouts.

| Screen | Verification |
| --- | --- |
| [Kyoto race 3](../work/ui/runs/v0466-013038-747580.png) | Sound Quartet, Sayama and Umegaki fit the results columns. The date and race title are centered. |
| [Kyoto entries](../work/ui/runs/v0466-013045-920554.png) and [Nikkei Shinshun Hai](../work/ui/runs/v0466-013112-631149.png) | The field count, weights and earnings use Latin digits. The G2 race had already run in this save, so I checked the populated Entries tab on a week 4 race. The native circled foreign-runner badge remains beside Pia Escape and Bubble Allegro. |
| [Kyoto meet list](../work/ui/runs/v0466-013020-230215.png) | The 12 month headings span 13 meeting columns. Set Wt leaves space for the F on Kyoto Himba S. |
| [Selected race](../work/ui/runs/v0466-013100-601942.png) | The popup separates Nikkei Shinshun and G2. The full name appears on the race card. |
| [Chukyo](../work/ui/runs/v0466-013116-255441.png) | Local appears alongside the meet name. |
| [US and Europe](../work/ui/runs/v0466-013120-388564.png) | Int 1, USA, Eur and 3/4+ use the same face as the domestic calendar. |
| [International stakes](../work/ui/runs/v0466-013118-785823.png) | The four columns fit the card titles, grades and weight conditions without crossing card edges. |
| [Rotation list](../work/ui/runs/v0466-013154-988254.png) | The nine previously joined names display separately. The month and week columns use the same digits as the row numbers. |
| [Rotation details](../work/ui/runs/v0466-013227-688646.png) | The preset title, tracks, races, grades, full distances in metres and rest intervals fit. |

## Translation and layout decisions

I checked the race conditions against the original labels, edited the compact captions for racing usage and proofread them on the screens above. WFA means weight for age, Hcp means handicap and Set Wt means set weights. T and D indicate turf and dirt. The regional meeting labels use short course codes and meeting numbers. The table uses rider and trainer surnames to leave room for the stable prefix.

The [translation catalog](../work/translation/en/meet-grid.en.json) holds the short forms. The [display changes](../tools/meet_ui.py) keep the 19-byte schedule fields and reserve a terminator in new presets. The original translation shares suffixes between unrelated labels. Version 0.4.66 redirects only the 25 preset pointers, preserving the Turf suffix that disappeared in 0.4.65. [Kyoto race 5](../work/ui/runs/v0466-013041-549831.png) shows Turf R again.

For older English saves the reader matches the original 19 bytes and preset slot before displaying a repaired label. A full unrecognized field is bounded to 19 bytes. Moved legacy presets with identical truncated prefixes may still be ambiguous. US and European Rotation were disabled in the replay career. I tested the display function on the host with all 60 saved fields, a custom name and a full field followed by a sentinel. No save layout or write routine changed.

## Regression checks

The [racing UI checker](../tools/check_racing_ui.py) verified the shared surface strings, preset pointers, date arguments, race directory and fit of 2,038 compact race captions. The message scan returned zero Japanese rows out of 17,998 and zero Japanese biographies out of 1,474. Generated-name checks covered 6,806 roster fields and 36,419 name prefixes. Graphics and movies require separate review.

The HD build keeps the existing 64 MB memory profile. Physical PSP compatibility remains unverified. The extra HD tiles, executable code and buffers use the expanded load segment. The xdelta decoded against the Japanese v1.02 ISO to the same SHA-256 as the tested ISO.

| File | SHA-256 |
| --- | --- |
| ISO | `BFDCFF1300FE427AB18A75A66F93585B71570E056E686AE7857D46918BF1C6DA` |
| xdelta | `3F87F466C4484FA7EF95AC3F1740EBFFF084CA74C1873026981A357E73BF1FCD` |
