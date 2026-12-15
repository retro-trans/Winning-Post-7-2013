# Racing UI checks for 0.4.72

The test profile uses muted PPSSPP and a separate copy of the May 1987, week 1 save.

| Screen | Check |
| --- | --- |
| [G1 Wins](../work/ui/runs/v0472-wins.png) | Shinji Awata's title, age and sex are separate. All 32 race and venue pairs fit the two halves of the board. |
| [Sire Lines](../work/ui/runs/v0472-line.png) | Eclipse shows four larger labels with the original green, blue, red and orange keys. |
| [Horse](../work/ui/runs/v0472-horse.png) | Older, Classics and Next Starts clear the dropdown arrows. |
| [Leading](../work/ui/runs/v0472-leading.png) | Eight tabs fit on the page. [Jockeys](../work/ui/runs/v0472-jockeys.png) also fits when selected. |
| [New Sires to Watch](../work/ui/runs/v0472-sires.png) | The ten rows from Symboli Rudolf through Sun Oi have Latin names. The labels for Satsuki Sho, San Juan Capistrano and Tenno Sho (Autumn) fit the last column. |
| [Koei Hope](../work/ui/runs/v0472-mare.png) | The number beside Foals Born is 8. The maturity field reads Very Late. |

## Translation and layout

The Sire Lines tutorial identifies the two ownership colors. The short labels use “My” to keep that distinction visible. The G1 board abbreviates Kinen to K. for Takamatsunomiya and sets the long Prix de l'Arc de Triomphe caption one pixel smaller. The race names and venue names use separate columns.

The sire list selects the game's Latin spelling by horse ID. The [accompanying article](../work/ui/runs/v0472-article.png) has already expanded its names to text. It checks whole names against the same catalog used by the sire tree and leaves unknown names intact. Partholon, Mill George and Maruzensky come from that catalog. Sweet Luna uses the game's Sweet and Luna name entries. The sire table converts 1,400 units of 10,000 yen to 14M yen.

## Build verification

Both `tools/check_racing_ui.py` and `tools/check_message_pages.py` passed. The xdelta decoded against the original Japanese v1.02 ISO and matched the tested image byte for byte. The May save covered the ten-row list and the accompanying article. Other weeks can contain names outside the catalog.

| File | SHA-256 |
| --- | --- |
| ISO | `1c6b5e9b879ebce0868e0eac2221c48d969ec4266728aa757410e2adbebddb99` |
| xdelta | `90a69153ec83481c3b08c26afdacbf219445d3e71ee4a5dbd77c2cb1559dd89a` |

The HD renderer uses the existing 64 MB memory profile. The new panel texture, palette and drawing calls have not been tested on a physical PSP.
