# Continue on another PC

Start with [the v0.4.33 handoff](handoff-v0.4.33.md) for the status of each screen, known issues, and source locations. Use v0.4.32 for a gameplay baseline and rebuild v0.4.33 from the supplied v0.4.24 HD base. Both deltas take the same stock ISO as input.

## Set up the checkout

1. Sign in to GitHub with an account that can read the private repository, then clone it.

   ```powershell
   git clone https://github.com/retro-trans/Winning-Post-7-2013.git
   Set-Location Winning-Post-7-2013
   ```

2. Place your original `Winning Post 7 2013 (Japan) (v1.02).iso` in the repository root. Several tools use that exact filename. Check its SHA-256 against the table below. Allow roughly 5 GB of free space for the original, the build base, and a scratch ISO. A separate v0.4.32 gameplay copy needs another 1.4 GB.
3. Install Python 3.11, xdelta3, and Zig. The Windows build was prepared with Python 3.11.15, xdelta3 3.2.2, Zig 0.17.1, and the system Segoe UI font. Put `xdelta3.exe` and `zig.exe` on PATH. [xdelta3](https://github.com/jmacd/xdelta/releases/tag/v3.2.2) · [Zig](https://ziglang.org/download/)

   ```powershell
   python -m venv .venv
   $projectPython = '.venv/Scripts/python.exe'
   & $projectPython -m pip install -r tools/requirements.txt
   New-Item -ItemType Directory -Force work/source, work/output | Out-Null
   ```

## Recover the exact build base

```powershell
xdelta3 -d -s 'Winning Post 7 2013 (Japan) (v1.02).iso' 'patches/WP7-2013-v0.4.24-HD-build-base.xdelta' 'work/source/v0424-segoe-reviewed.iso'
Get-FileHash -Algorithm SHA256 'work/source/v0424-segoe-reviewed.iso'
```

| File | SHA-256 |
| --- | --- |
| Stock Japanese v1.02 ISO, NPJH50747 | `ceb972e02db46b2ddcecfac94061ce637d648502c78ecec5c896cc2f6df0d106` |
| `WP7-2013-v0.4.24-HD-build-base.xdelta` | `8d16d243d21c1e17a931f8b1f4b2cb4422c975fe14694e33bb50ae2a0f8bbe96` |
| Reconstructed `v0424-segoe-reviewed.iso` | `6a1c7c718f57863fa1f5e23dfe4513b4ad6fc445e0db8d2aa8f442478137765e` |
| `Winning-Post-7-2013-English-v0.4.32-PPSSPP-HD.xdelta` | `b2683ebc511f0bac26df09d636b504267630cd0cebfa0c426df2252581ba2852` |
| Reconstructed v0.4.32 preview ISO | `521254dc06f69c93c5b2e12d4de389b2a492f39a3aa86dab038916b40040cfbd` |

## Extract, edit, and build

```powershell
& $projectPython tools/message_banks.py --write
& $projectPython tools/archive.py --write
& $projectPython -u tools/hd_console_font.py work/source/v0424-segoe-reviewed.iso work/output/v0433-next.iso --ui-compiler (Get-Command zig).Source
```

The two extraction commands produce local source references for translation, and the third builds a scratch ISO. Edit the relevant English catalog, preserve script IDs and control codes, and rerun the scratch build. Use the accuracy, editorial, and proofreading sequence in [BASE_RULES.md](../BASE_RULES.md). For a bilingual working catalog, use `python tools/strip_jp.py PATH --write` to produce the English copy before committing. Keep Japanese script, disc images, saves, checkpoints, and dumps in the ignored workspace folders.

The HD builder applies a defined set of script, UI, and font changes to the v0.4.24 development base. For archive changes outside that set, check which script catalogs the builder loads. The older [direct-from-disc workflow](localization.md#reproducing-the-build) uses a locally decrypted `work/source/EBOOT.ELF` and documents the additional extraction and packing steps.

## Verify in PPSSPP

Set up the isolated PPSSPP 1.17.1 profile as described in the [debugger guide](debug_tools.md). The launcher mutes sound and disables texture replacement. Use your own in-game save or start the 1984 scenario and finish registration and the opening auction to reach the Week 1 office menus. Load the same in-game progress in v0.4.32 and the scratch build when comparing screens.

```powershell
& $projectPython tools/coverage.py --messages-only --translated-iso work/output/v0433-next.iso
.\tools\emulator.ps1 start -Image work/output/v0433-next.iso
& $projectPython tools/psp_debug.py screenshot
```

Prioritize opening and closing dictionary definitions and following their links, then the office menus, finance graph, and horse biographies. The handoff identifies captures, disassembly dumps, and the experimental bio draft by their old local paths for reference. Use the stock ISO, source offsets, and debugger commands to recreate relevant evidence on the new PC.
