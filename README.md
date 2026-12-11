# Winning Post 7 2013 — translation project

An English fan translation of the Japanese PSP edition of Winning Post 7 2013, disc ID **NPJH50747**, version **1.02**.

![Winning Post 7 2013 English translation for PSP](docs/media/social-preview.png)

## Contribute

The project needs English editing and playtesting, especially for the racing dictionary, horse biographies, farm screens, and Legends Challenge. For bug reports, include the patch version, scenario, in-game date, and a screenshot if available. [Retro Trans Discord](https://discord.gg/nZBZfTDfCP)

## Play it

**v0.4.32** is the latest tested PPSSPP preview. It includes English dialogue, menus, race and horse names, and an embedded 2× Segoe UI font. A GitHub release is pending. [Download the v0.4.32 xdelta patch](patches/Winning-Post-7-2013-English-v0.4.32-PPSSPP-HD.xdelta)

### Apply

Use your own Japanese v1.02 ISO with SHA-256 `ceb972e02db46b2ddcecfac94061ce637d648502c78ecec5c896cc2f6df0d106`. From the repository root, run the following with `xdelta3` on your PATH. [xdelta3 3.2.2](https://github.com/jmacd/xdelta/releases/tag/v3.2.2)

```powershell
New-Item -ItemType Directory -Force work/output | Out-Null
xdelta3 -d -s 'Winning Post 7 2013 (Japan) (v1.02).iso' 'patches/Winning-Post-7-2013-English-v0.4.32-PPSSPP-HD.xdelta' 'work/output/Winning Post 7 2013 English v0.4.32 PPSSPP HD.iso'
Get-FileHash -Algorithm SHA256 'work/output/Winning Post 7 2013 English v0.4.32 PPSSPP HD.iso'
```

The resulting ISO should hash to `521254dc06f69c93c5b2e12d4de389b2a492f39a3aa86dab038916b40040cfbd`. Open it in PPSSPP with texture replacement disabled. An existing 1984 Week 1 in-game save loaded in PPSSPP 1.17.1 during testing. [Download PPSSPP 1.17.1 for Windows](https://www.ppsspp.org/files/1_17_1/ppsspp_win.zip)

## Check the translation

Compare the installed message banks against the English catalogs with this command. It counts script rows and does not measure graphics or playtest coverage.

```powershell
python tools/coverage.py --messages-only --translated-iso 'work/output/Winning Post 7 2013 English v0.4.32 PPSSPP HD.iso'
```

The scene preview tool renders compatible rows in the game’s New Game dialogue. The debugger guide explains the supported checkpoints and script limitations. [PSP debugger and scene preview](docs/debug_tools.md)

## Translate it

Start with the setup guide and the current handoff. The repository includes the English catalogs, glossary, UI layout maps, native patch tools, and the exact base used to rebuild v0.4.33. The guide walks through extracting source text locally, reviewing an English edit, building a scratch ISO, and checking it in PPSSPP. [Setup on another PC](docs/continue-on-another-pc.md) · [v0.4.33 handoff](docs/handoff-v0.4.33.md)

## What is here

| Path | Contents |
| --- | --- |
| [patches/](patches/) | v0.4.32 playtest delta and the v0.4.24 HD development base delta |
| [tools/](tools/) | Disc, script, UI, font, and emulator tooling |
| [work/translation/en/](work/translation/en/) | English dialogue, names, and UI catalogs |
| [work/glossary/](work/glossary/) | English terminology and name mappings |
| [work/ui/](work/ui/) | UI geometry, artwork manifests, and font measurements |
| [docs/](docs/) | Build notes, text inventory, debugger instructions, and the latest handoff |

## Using these tools

The HD build uses Python 3.11, the pinned Python dependencies, Zig, and Windows Segoe UI. The guide lists tested versions, hashes, and exact commands. [Setup on another PC](docs/continue-on-another-pc.md) · [Python dependencies](tools/requirements.txt) · [Localization notes](docs/localization.md)

## Do not sell this

This is an unofficial fan translation. Do not sell the patch or a patched copy of the game. Supply your own original game image.

## Credits

- **pow** — project lead
- **Koei Tecmo Games** — original game and PSP box art. [PSP cover scan](https://gamesdb.launchbox-app.com/games/images/167289-winning-post-7-2013)
- **Microsoft** — Segoe UI, used from the local Windows installation. [Segoe UI](https://learn.microsoft.com/en-us/typography/font-list/segoe-ui)
- **puzzylpiece** and **yuru7** — Console Sans and Bizin Gothic, used for font comparisons and earlier builds. [Console Sans](https://puzzylpiece.xyz/consolesans/) · [Bizin Gothic](https://github.com/yuru7/bizin-gothic)
- **PPSSPP** and **xdelta** contributors — emulator and patch tooling. [PPSSPP](https://www.ppsspp.org/) · [xdelta](https://github.com/jmacd/xdelta)

## Status

v0.4.32 is the latest gameplay-tested preview. v0.4.33 is work in progress, with dictionary layout, horse biographies, farm screens, and Legends Challenge still open. Physical PSP compatibility is unverified. The HD preview requests expanded memory. [Changelog](CHANGELOG.md) · [v0.4.33 handoff](docs/handoff-v0.4.33.md)
