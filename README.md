# Winning Post 7 2013 — translation project

An English fan translation of the Japanese PSP edition of Winning Post 7 2013, disc ID **NPJH50747**, version **1.02**.

![Winning Post 7 2013 English translation for PSP](docs/media/social-preview.png)

## Contribute

The project needs English editing and playtesting, especially for the racing dictionary, horse biographies, farm screens, and Legends Challenge. For bug reports, include the patch version, scenario, in-game date, and a screenshot if available. [Retro Trans Discord](https://discord.gg/nZBZfTDfCP)

## Play it

[Download v0.8.0](https://github.com/retro-trans/Winning-Post-7-2013/releases/tag/v0.8.0) for **PPSSPP**. This first public release includes English dialogue, menus, race and horse names, a translated farm map, horizontal pedigree names and an embedded 2× Segoe UI font.

### Apply

Use your own Japanese v1.02 ISO with SHA-256 `ceb972e02db46b2ddcecfac94061ce637d648502c78ecec5c896cc2f6df0d106`. In [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest), refresh the catalog, choose **Automatic**, select the ISO, choose **Latest**, and patch to a new file. If you're coming from a development preview, use the original Japanese ISO.

For manual patching, download [the full xdelta](https://github.com/retro-trans/Winning-Post-7-2013/releases/download/v0.8.0/Winning-Post-7-2013-English-v0.8.0-PPSSPP-HD.xdelta) to this folder. Run these commands with [xdelta3](https://github.com/jmacd/xdelta/releases/tag/v3.2.2) on your PATH.

```powershell
New-Item -ItemType Directory -Force work/output | Out-Null
xdelta3 -d -s 'Winning Post 7 2013 (Japan) (v1.02).iso' 'Winning-Post-7-2013-English-v0.8.0-PPSSPP-HD.xdelta' 'work/output/WP7-2013-English-v0.8.0-PPSSPP-HD.iso'
Get-FileHash -Algorithm SHA256 'work/output/WP7-2013-English-v0.8.0-PPSSPP-HD.iso'
```

The English ISO should hash to `6c8b2ab62a6e4c0c7dc5df802b83cd52a521b169166be7cba815e7942545f362`. Open it in PPSSPP with texture replacement disabled. Back up in-game saves before changing builds.

## Check the translation

Compare the installed message banks against the English catalogs with this command. It counts script rows and does not measure graphics or playtest coverage.

```powershell
python tools/coverage.py --messages-only --translated-iso 'work/output/WP7-2013-English-v0.8.0-PPSSPP-HD.iso'
```

The scene preview tool renders compatible rows in the game’s New Game dialogue. The debugger guide explains the supported checkpoints and script limitations. [PSP debugger and scene preview](docs/debug_tools.md)

## Translate it

The historical setup guide explains the original build environment. The repository includes the English catalogs, glossary, UI layout maps, native patch tools, and the exact base used to rebuild v0.4.33. The guide walks through extracting source text locally, reviewing an English edit, building a scratch ISO, and checking it in PPSSPP. [Setup on another PC](docs/continue-on-another-pc.md) · [v0.4.33 handoff](docs/handoff-v0.4.33.md)

## What is here

| Path | Contents |
| --- | --- |
| [patches/](patches/) | v0.4.32 playtest delta and the v0.4.24 HD development base delta |
| [tools/](tools/) | Disc, script, UI, font, and emulator tooling |
| [work/translation/en/](work/translation/en/) | English dialogue, names, and UI catalogs |
| [work/glossary/](work/glossary/) | English terminology and name mappings |
| [work/ui/](work/ui/) | UI geometry, artwork manifests, and font measurements |
| [docs/](docs/) | Build notes, text inventory, debugger instructions, and the earlier handoff |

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

v0.8.0 packages the verified v0.4.88 build. Uncommon events, long names, and later seasons need further playtesting. Some Japanese text and layout issues may remain. The HD build requests 64 MB of memory. Physical PSP compatibility is unverified. [Release notes](docs/releases/v0.8.0.md) · [Changelog](CHANGELOG.md)
