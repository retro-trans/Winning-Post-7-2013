# 0.4.83 Farm districts and name confirmation

The original district map stored Japanese lettering in the background. Changing the highlighted name alone left the original text visible underneath. The new [English artwork](../work/ui/ftx/farm-districts-en.png) was generated from the map supplied with the project. I checked each name against the English farm glossary. The background and highlighted labels now use the same source lettering.

The host tool `tools/pack_farm_map.c` builds two indexed PSP tiles and eleven selection sprites from the artwork. Their [centers](../work/ui/ftx/farm-districts.json) are relative to the 386 × 218 map. The game numbers the two neighboring districts of Mitsuishi and Urakawa in a different order in its position table. The new coordinates preserve that ordering and leave the marker table alone.

## Farm names

After confirmation, the four domestic naming paths close the conversation and derive the reading from the farm name. The game still handles duplicate checks, suffix selection, keyboard limits and storage. The native encoder discards fullwidth Latin input, so the helper converts a local copy of the base name to ASCII first. Existing saved names are untouched. This change does not remove reading fields in the general editor or attempt to guess the pronunciation of kanji.

## Checks

I started a new 2014 game in the muted PPSSPP test profile, selected Mika Kirishima, and typed Hana on the Alphabet keyboard. I chose Farm and accepted [Hana Farm](../work/ui/runs/v0483-2014-confirm.png). The next screen was the [location dialogue](../work/ui/runs/v0483-2014-location.png). The debugger observed the native reading bytes `72 85 92 85 00` for Hana at the writer for farm 25. Execution continued at file offset `0x212890` without entering the reading keyboard.

I visited all eleven districts and selected [Mukawa](../work/ui/runs/v0483-mukawa.png). Mika [confirmed the district](../work/ui/runs/v0483-2014-district-confirm.png). No career was saved. This run used the normal setup menus. A separate debugger preview exercised the alternate introduction. The remaining two branches were checked statically.

The final text pass adjusted five map description rows after the playthrough. It matched Mombetsu to the map, preserved the dynamic farm references and kept the 16 conditional descriptions within 316 of 330 available pixels. Urakawa's longest observed line fell from 358 to 295 pixels. I compared the final executable with the one tested in PPSSPP byte for byte and verified that only those five message rows changed.

The racing UI, message page and generated name checks passed. The patch decoded against the Japanese v1.02 disc matched the test ISO byte for byte. This local HD build retains the 64 MB profile and adds 616,448 bytes to the previous ISO. The larger executable and texture allocation have not been tested on physical PSP hardware.

| File | SHA-256 |
| --- | --- |
| ISO | `34061c7f10b3e095ee6c4eb0598540247c3bf728d8fa2b01250b59fcc35d4122` |
| xdelta | `a081b0d068828f653bf7df6d560143775bea0462f468dcfc47496291fd93ff54` |
