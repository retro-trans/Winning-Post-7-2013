# Versus character map for 0.4.68

In Versus Race, open Edit Data, choose Use Password and select Code Keys. Enter the letters exactly as shown, including capitalization. Each group fills six boxes. Spaces between groups are for reading only. The digits stay the same. Square deletes the last character.

## Key positions

Each character in an original row maps to the character in the same position in its English row. The unoccupied cells in the last three rows stay blank.

| Left keys | English | Right keys | English |
| --- | --- | --- | --- |
| アイウエオ | `ABCDE` | ガギグゲゴ | `uvwxy` |
| カキクケコ | `FGHIJ` | ザジズゼゾ | `z!?+-` |
| サシスセソ | `KLMNO` | ダヂヅデド | `=@&/:` |
| タチツテト | `PQRST` | バビブベボ | `()#$*` |
| ナニヌネノ | `UVWXY` | パピプペポ | `[]<>^` |
| ハヒフヘホ | `Zabcd` | ０１２３４ | `01234` |
| マミムメモ | `efghi` | ５６７８９ | `56789` |
| ヤユヨ | `jkl` | | |
| ラリルレロ | `mnopq` | | |
| ワヲン | `rst` | | |

## Compatibility and testing

The [mapping file](../work/translation/en/versus-keys.en.json) supplies the same characters for all three displays. The original editor still inserts the two-byte key at the same position. The 48-cell code format, stored data and import logic are unchanged. In the HD renderer, six ASCII symbols now retain their own glyphs when the original atlas would have substituted @.

The [installed UI check](../tools/check_racing_ui.py) checks every key against the original grid, verifies 81 unique assignments and covers all 66 symbols in the output table. Other naming keyboards keep their existing mappings.

In muted PPSSPP 1.17.1 I entered the 48 characters from the supplied screenshot on the [new keyboard](../work/ui/runs/v0468-083120-360630.png). The game accepted the entry. The [destination list](../work/ui/runs/v0468-083135-292618.png) shows Great Sir Pen, using the existing English name components Great and Sir Pen. The [reopened card](../work/ui/runs/v0468-083136-777594.png) showed the same eight groups. I did not save the imported entry. The editor keeps the original horse record and displays a romanization where no English spelling is known.

The patch decoded against the original Japanese v1.02 ISO to the tested image. This HD build uses the existing 64 MB profile and expanded executable segment. Physical PSP compatibility is unverified.

| File | SHA-256 |
| --- | --- |
| ISO | `B4933E78A8C8AD505C78B201E6B0D9397782E314485E064C6B51564556ECDE3F` |
| xdelta | `22A7828C6B8AE031D2443122A3CB2E586622F832DA1FB81201FD81F56BC9536C` |
