# PSP localization debugger

## Emulator and tools

Place PPSSPP 1.17.1 in work/emulator/ppsspp-1.17.1. Run **tools/emulator.ps1 start** for the original, or pass **-Image** with a preview ISO. The launcher uses its own Memory Stick profile, mutes audio, and scopes start and stop to the exact executable path. WP7_DEBUG_PORT overrides the default localhost port 49317. [PPSSPP 1.17.1 portable Windows build](https://www.ppsspp.org/files/1_17_1/ppsspp_win.zip)

| Command | Purpose |
| --- | --- |
| tools/emulator.ps1 status or stop | Find or stop the project's emulator |
| python tools/psp_debug.py status, threads, modules, or regs | Inspect the running PSP game |
| python tools/psp_debug.py press circle --frames 4 | Send frame-timed virtual input without window focus |
| python tools/psp_debug.py screenshot | Capture the GPU framebuffer to a new file in work/ui/runs |
| python tools/psp_debug.py snapshot 0x08800000 0x1000 work/source/ram.bin | Pause, read a memory range, and resume |
| python tools/psp_debug.py trace 0x08c28478 --hits 10 | Log observed calls with the register arguments and a pointer sample when available |
| python tools/psp_debug.py check-code-range 0x08c28478 0x08c28494 | Check each thread's PC, return address and first 256 bytes of stack before a code edit |
| python tools/psp_debug.py reset | Resume the CPU. Pass --breakpoint with an explicit address to clear a breakpoint left by an interrupted run |
| python tools/savestate.py work/emulator/states/v010_final_no-system-data.ppst | Validate a PPSSPP state. Use --dump for RAM and VRAM or --compare for a range diff |
| python tools/hot_reload_ui.py previous.en.json --updated current.en.json | Inspect in-place UI changes for a running preview. Add --write after checking the planned changes |
| python tools/scene_preview.py --iso IMAGE --row B60.077 --write | Display a compatible script row in the live New Game dialog and capture a framebuffer |
| python tools/texture_text.py --export work/ui/runs/texture-preview | Render English atlas pages directly from the stock ISO. Use --group to select a specific atlas group |
| python tools/movie_frames.py --movie WP7OP.PMF --frame-step 5 --write | Export every fifth decoded picture and index its source frame, timestamp, and PSMF packet counts |
| python tools/localize_previews.py --output work/source/PREVIEWS-en.PMF | Render the localized Champion Jockey captions, compile the affected H.264 groups with FFmpeg and libx264, and verify the resulting frame timestamps and original audio packets |
| python tools/localize_previews.py --movie EV01.PMF --output work/source/EV01-en.PMF | Compile the localized final Triple Crown title. Use WP7OP.PMF instead to compile the opening genre card |

## Addresses

| Address | Observed use |
| --- | --- |
| 0x08804000 | Module load base in NPJH50747 on PPSSPP |
| 0x08c064bc | Returns from sceCtrlReadBufferPositive and reads the button word from sp+4. The title path can use a separate controller read. Direct input uses PPSSPP's frame-timed API |
| 0x08c5ca04 | sceCtrlPeekBufferPositive import, called at 0x08c25ebc |
| 0x08c28478 | Shared glyph-advance calculation. Nine direct call sites observed in the loaded module |
| 0x08c6506c / 0x08c65108 | Static system-data warning and create prompt strings |
| 0x08c316a8 | Game heap allocator. Arguments: a2 is the size and t0 is the alignment. A fault inside it at 0x08c31190 means that a heap block header was overwritten |
| 0x0882d458 | Sprite draw-list walk. A bad call from 0x0882d49c usually comes from earlier heap corruption, not from the sprite itself |
| 0x08bd53ac | Race-day Paper reporter comment allocation. Raised from 0x95 to 0x400 bytes in 0.4.71 |
| 0x04000000 | Start of PSP VRAM. Framebuffer PNGs use the debugger output and need no PSP scratch region |

## Finding heap corruption

PPSSPP ignores bad memory accesses by default, so a crash appears long after the write that caused it. For a crash investigation, start a copy of the launcher with `IgnoreBadMemAccess = False` under `[General]`. Emulation then stops at the first bad access. Read `cpu.getAllRegs` in the same debugger session. A reconnect after a large memory read can stall PPSSPP 1.17.1's debugger until restart. Memory write breakpoints (`memory.breakpoint.add`) show which code wrote a corrupted word. Heap addresses repeat when the same save is replayed with the same inputs. The 0.4.71 [Paper crash notes](v0471-paper-crash.md) show the full procedure.

## Savestates and reload limits

- work/emulator/states/v010_final_no-system-data.ppst captures the “No system data found” prompt in 0.1.0. The earlier v010_no-system-data.ppst is a checkpoint from the proportional-font prototype. The offline reader verified 32 MiB of RAM and 2 MiB of VRAM.
- Launch with **-State** to load a named checkpoint on boot. The v010 final checkpoint was booted in 0.1.0 and resumed in the expected dialog.
- work/emulator/states/v011_new-game-selected.ppst captures the main menu with New Game selected. Press circle to replay the first translated setup dialog in 0.1.1.
- UI hot reload matches live bytes against the previous catalog before writing to in-place static text slots. Already copied strings need to be reopened. Changes to pools, executable code, disc tables, or message banks need a new image boot.
- In the preview, a temporary edit to the create-system-data prompt was written, read back, and reverted. A trace on the controller-peek call captured hits from the startup dialog and its update path.
- PPSSPP supplies thread contexts and GP registers. The code-range tool treats a saved return pointer or stack word in the edited range as an unsafe halt. Editing code live remains unverified.

## Scene preview

Start the requested ISO with New Game highlighted. The v011 menu checkpoint was also tested with 0.1.2. The preview tool presses Circle, intercepts the first dialog format call, and captures the game's UI. Omit **--write** to validate the selected row without touching the emulator. Use **--text** for an ASCII draft or **--row** for compatible WP7MSG bytecode. Reload the menu checkpoint before each preview. The output defaults to a new file in work/ui/runs.

Add **--draft work/translation/en/intro-reviewed-draft.en.json** to a row preview to apply catalog edits at stock offsets in memory. The tool wraps compatible English text against the tested dialog bounds. The 0.1.3 preview of B60.128 used this workflow directly from the draft catalog. At the time, the static fit check accepted 43 of the 234 draft rows in this carrier. The setup and event draft contains 1,134 rows. The 0.1.9 static fit accepts 159 of those rows for the dialog carrier. The 0.2.0 static checks accept 97 of the 240 newly drafted race-registration rows and four of the 503 race-response drafts. The remaining rows require control or layout review. Use **python tools/dialogue_layout.py DRAFT --fit-original-width** to check that each new literal preserves the original line breaks, fits its original byte count, and stays within the proportional glyph advance. This mode also accepts rows with preserved branches and lookups.

| Location | Use |
| --- | --- |
| 0x0883411c / 0x08834124 | Before and after the formatter call |
| 0x088374bc | Verified caller return address for the New Game dialog |
| 0x08d068c8 | Interpreter context used by the New Game dialog |
| Context + 0xa0c | Read cursor relative to the message buffer |
| Context + 0xa34 / 0xa5c / 0xa84 | Cache pointers, bank tags and initialization flag |
| 0x08c8858c | Pointer used to derive the main message buffer |

The tool checks the exact carrier row and cached bank header. It uses the last 2 KiB of the B60 cache slot after checking that the bank ends before the scratch range and that the range is zeroed. It restores the cursor and scratch bytes after formatting. It supports plain text, line breaks, two observed width switches, and one guide-name lookup. More runtime variables, branches, choices, and scene carriers still need fixtures. An oversized probe caused a bad-execution fault in PPSSPP. The current tool rejects Latin output beyond the verified four-line budget before resuming the renderer.

In the expanded build, the 0x08831DB8 wrap hook checks the 34-pointer glyph array initialized at 0x08831364–0x08831374. Once a line is full, rendering follows the same branch as the stock width-triggered wrap. Scene injection keeps its independently measured four-line bounds and input checks.

## Movie frames

The frame sampler uses the decoded video presentation timestamp and the stream time base. The PSMF section of each timing index records aligned pack counts, stream IDs, and the byte count and digest of the complete private-stream packets in file order. WP7OP.PMF has 419 private-stream packets carrying the audio. FFprobe reports the video only for that file, so remux work must account for the private stream through the PSMF container. The frame sampler leaves the disc image untouched.
