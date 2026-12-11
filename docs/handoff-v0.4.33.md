# Winning Post 7 2013 localization handoff

Translation work stopped on December 11, 2026. **v0.4.32 remains the latest gameplay-tested build.** The v0.4.33 source compiled from a clean checkout during the repository handoff. Its gameplay testing and patch packaging are pending. The older scratch ISO at `work/source/v0433-test.iso` predates the last source edits.

## Status by screenshot

| Screenshot | Status at handoff |
| --- | --- |
| 1. Racing Dictionary | Built the alphabetical index for 236 entries, with ten letter ranges and a symbols group. The index maps back to the stock article IDs. The tab captions and in-game verification are pending. |
| 2. Dictionary definition | Added a word-boundary check to the native line-wrap routine after the scratch build. Definition styling, stranded punctuation, visible heading delimiters, and link behavior still need verification. |
| 3. Horse Bios | Mapped the UI atlas and added English Sire, Dam, Major Win, and Bio labels. Horse and parent names, birth-year formatting, English alphabetical tabs and ordering, biography reflow, and the full biography translation are pending. |
| 4. Finances | Added English artwork for the graph heading, month ticks, and region labels. Axis amounts and the money total still need conversion from Japanese units. The artwork is untested. |
| 5. People submenu | Added Owners, Farms, Trainers, and Jockeys to the embedded menu artwork. Check the precise sprite cells and the selected and unavailable states in PPSSPP. |
| 6. Farm roster | Reproduced the stock roster in PPSSPP. Name lookup hooks, currency and count formats, 2× table typography, and column alignment are pending. |
| 7. Farm details and commands | Added shared Foals, Stallions, and Broodmares menu artwork. Farm and manager names, ranking chart labels and units, and native screen verification are pending. |
| 8. Options | Added Save, Load, Legends Challenge, Silks, Settings, Auto Advance, Rotation, Gallery, Auto Tack, and Quit to the embedded artwork. In-game verification is pending. |
| 9. Legends Challenge | Located the executable's list header, sorting labels, and row renderer. Translation and testing are pending. |

## Code and evidence

- `tools/reference_ui.py` emits dictionary group counts, starts, and forward and reverse ID mappings. The main list displays alphabetical order while the stock definition and script-link paths continue to use stock IDs. `tools/hd_ui_bind.s` contains the navigation and wrap shims. `tools/hd_ui_draw.c` contains the headword lookup and width check.
- The original dictionary has 236 index entries at ELF file offset `0x48F46C` and 475 text rows in message bank B11, including linked content and internal rows. Preserve stock IDs and verify that opening a definition, following a cross-reference, and closing the modal all restore the expected selection. Check the first and last entries in each range and the symbols page.
- The dictionary's tab draw calls are near ELF offsets `0x28773C0` and `0x2877434` in `work/source/v0433-disasm-dictionary-ui.txt`. The first ten tab sprites are 25×14 native pixels and Symbols is 32×14. Archive member 57 page 0 appears blank in the extracted atlas, so confirm the actual texture and palette at draw time before editing the captions.
- `work/ui/ftx/records-menu.json`, `work/ui/ftx/records-panels.json`, and `work/translation/en/records.en.json` hold the artwork and captions. Finance graph artwork is member 534 page 0. The bio artwork is member 637 page 0. The original finance and bio screenshots are `work/source/v0433-atlas-534.png` and `work/source/v0433-atlas-637.png`. The last farm detail capture is `work/source/v0433-farm-nav-8.png`.
- Horse bio prose is compiled into logical banks B46–B58, which contain 1,300 rows. The photo in screenshot 3 is **Iron Look**, and its Japanese article is **B56.056**. The base archive comparison found 14 rewritten rows in B46 and zero changes in B47–B58. A live capture also showed some English bio text, so reconcile the screen's actual row ID and any alternate text paths before reporting an exact remaining count. `work/source/v0433-bio-src.json` holds locally decoded source. `work/source/v0433-bio-machine.json` is an experimental offline draft. Its samples misidentify horses and races and repeat passages, so it was kept out of the build.
- For Legends Challenge, `work/source/v0433-disasm-2c0000.txt` maps the main list renderer around `0x2C7FC0–0x2C82B8`, the column value routine at `0x2C7C24`, and heading and sort text around `0x46DA0C–0x46DAD8`. Use the existing English horse-name getter where the relevant calls are confirmed. Preserve stock ordering and record counters.

## Resume and verify

For a fresh clone, use the [setup guide](continue-on-another-pc.md) to restore the exact HD build base from your original v1.02 ISO and install the compiler. The `work/source/` captures and dumps referenced above are local research files.

1. Build the current source into a fresh scratch ISO. The portability check compiled the current source with Windows Segoe UI and Zig 0.17.1, and the scene preview's offline script check passed.

   ```powershell
   python -u tools/hd_console_font.py work/source/v0424-segoe-reviewed.iso work/source/v0433-next.iso --ui-compiler work/source/zig-runtime/ziglang/zig.exe
   ```

2. Boot through `tools/emulator.ps1`. It configures the isolated PPSSPP 1.17.1 installation with sound off and texture replacement disabled. Load the existing in-game 1984 Week 1 save in that profile. The saved game is compatible with v0.4.32 and was used for baseline captures. Test the dictionary first, then the office menus and the new finance and bio captions.
3. Complete the outstanding firmware-side formatting and biography work. Leave original Japanese script data in ignored working files. Preserve stock links and flags, check the fit in the real UI, and review English bios for accuracy, editorial quality, and proofreading before integrating them.
4. Once a build passes, add the versioned changelog entry, produce and round-trip the xdelta against the original Japanese v1.02 ISO, and apply the workspace retention rule. Physical PSP validation is still pending. GitHub release requires the user's explicit request.
