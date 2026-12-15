# Race presentation and horse editor in 0.4.74

These checks use a muted, isolated PPSSPP profile. The race is the Tenno Sho (Spring) at Kyoto, race 10, from a copy of the May 1987 week 1 save.

| Screen | What to look for |
| --- | --- |
| [Paddock](../work/ui/runs/v0474-paddock.png) | Runner 5 is Kasima Wing. Matoya, M4, 462kg and Pick 7 fit beside their labels. |
| [Race introduction](../work/ui/runs/v0474-intro.png) | M3 means the third Kyoto meeting. The top and bottom captions are in English. The large Japanese race title remains in the center. |
| [Starting lineup](../work/ui/runs/v0474-field.png) | The two columns show the runners in number order, with Shin Brown in red. |
| [Live race](../work/ui/runs/v0474-live.png) | The orange name and white commentary use proportional spacing. The footer reads Kyoto Track and Live Cam. |
| [Finish](../work/ui/runs/v0474-finish.png) | Each row keeps the rider separate from the time or margin. The winner panel shows Miho Shinzan out of Napoli Jo-Oh, by Shinzan. |
| [Edit Real Racehorses](../work/ui/runs/v0474-horses.png) | Page 2 shows Idol Marie and 1986 in both the heading area and the selected row. |
| [Starting stallions](../work/ui/runs/v0474-stallions.png) | Akane Tenryu has space between Deep Cl. and Stride. The six grades line up with their column labels. |
| [Horse details](../work/ui/runs/v0474-details.png) | I Am Actress shows the updated chart letters and labels, including Stamina and Distance. |

## Layout and compatibility

The race display resolves names from the active runner IDs. The lookup leaves the stored names and save format unchanged. Unrecognized custom names can retain their original spelling. The commentary keeps the game's three rows of 48 glyphs and its reveal timing. The new spacing uses the project font's advances and checks the next word before starting it.

This local HD build uses the existing 64 MB profile. The additional UI textures and executable code have only been tested in PPSSPP. Memory use and compatibility on physical PSP hardware are unverified.

## Verification

Both `tools/check_racing_ui.py` and `tools/check_message_pages.py` passed. The commentary buffer check covers 1,023 entries. With a 30-byte allowance per name, the longest expanded entry uses 277 of the 302 available bytes. Decoding the xdelta against the original Japanese v1.02 ISO reproduced the local build byte for byte.

| File | SHA-256 |
| --- | --- |
| ISO | `bac0cb06a4f014e6a8988f504b44adafaab55d1eaea18b2a12e27f1aba2ce396` |
| xdelta | `2534af9165ed93d28b94b8fb1560f5d62b9143a5bb0152dbfc4c44e0d2ef2781` |
