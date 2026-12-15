# Variable-width custom names in 0.4.82

Custom Latin names should use the project’s variable-width font wherever they appear. The keyboard can store two-byte Shift-JIS characters even when the player chooses Alphabet. In 0.4.81 the farm preview used ASCII test data and missed this case.

The shared label renderer now measures and draws Latin letters, digits and supported punctuation using their ASCII glyphs. The game still advances through the original bytes. Dialogue converts the local formatted copy before wrapping, kerning and revealing the line. The newspaper, race ticker and camera captions also convert their display copies. These changes apply to fullwidth Latin characters in other labels using the same renderer. Kana, kanji and icon codes keep their original glyphs.

The keyboard shows a proportional Latin preview. Cursor placement follows the prefix width while the game continues editing fixed-size cells. No save conversion is needed.

## Checks

- A muted PPSSPP preview entered the farm naming flow from a May 1987 race-day dialogue. It supplied the fullwidth bytes `82 67 82 81 82 8E 82 81` for [Hana Farm](../work/ui/runs/v0482-hana-farm.png). The background and secretary belong to the test scene.
- I declined the confirmation, reopened the [keyboard](../work/ui/runs/v0482-keyboard.png), moved the cursor, deleted and retyped letters, and filled all six cells with [HanaWi](../work/ui/runs/v0482-mixed-width.png). The [Ranch confirmation](../work/ui/runs/v0482-ranch.png) retained the case and spacing. No career was saved.
- The host tests check all 62 Latin letters and digits, 13 formatted and mixed strings, and existing generated-name and jockey tests. The racing UI and message page checks passed. The xdelta decoded against Japanese v1.02 reproduced the ISO byte for byte.

The farm flow was tested in PPSSPP. Other name-entry screens and the full 2014 introduction were not individually tested. The ISO grew by one 2,048-byte sector. The HD build retains the 64 MB profile. The shared renderer changes remain untested on a physical PSP.

| File | SHA-256 |
| --- | --- |
| ISO | `561b4a9263ad0b2bfff0c1ce5378073c5f3a0b562a436f4c135b462220f57109` |
| xdelta | `49ea0e3f227b2732b868dcbb110d5e81d9507b172330293326de7f7ceb773453` |
