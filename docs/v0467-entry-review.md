# Race Entry, Auto Advance and horse lists in 0.4.67

I tested the local HD build in muted PPSSPP 1.17.1 with a copy of a January 1984 career. I advanced to February and entered Al Chandelier in the Subaru Stakes without saving the career.

| Screen | Observed result |
| --- | --- |
| [Planned races](../work/ui/runs/v0467-020555-167093.png) and [race card](../work/ui/runs/v0467-020638-685654.png) | Both planned races show Minami. The race card lists Al Chandelier, Minami and trainer Udo. |
| [Race Entry](../work/ui/runs/v0467-020707-847427.png) and [Skip](../work/ui/runs/v0467-020656-803008.png) | The row keeps the horse and jockey names when toggled. The active entry shows weight 54 and status In. The skipped entry uses dashes. |
| [Auto Advance](../work/ui/runs/v0467-020432-650693.png) and [Weeks](../work/ui/runs/v0467-020450-503299.png) | The seven dates and events share a baseline with the setting column. The range, week count and unit are in English. The right edge of the panel is intact. |
| [Continue](../work/ui/runs/v0467-020434-555219.png) and [Stop](../work/ui/runs/v0467-020436-189254.png) | Square changes the selected event. The remaining six events stay on Continue. The footer reads Switch Selection. |
| [Foals](../work/ui/runs/v0467-020246-896592.png) | Legend Teio keeps its star in the title and row. Taguchi Farm, the owner, both 153M yen amounts and Northern Taste fit. Unnamed foals show the dam and a separate two-digit year. |
| [Stallions](../work/ui/runs/v0467-020301-727624.png) | All 12 rows show English lines. Northern Dancer and 101.64M yen fit together, as do Grey Sovereign and 85.28M yen. |

## Review and tests

I checked the labels against the source, shortened the three entry states for the narrow status column and proofread the rendered screens. In means confirmed, Draw means subject to a lottery and Out means excluded. I saw In and the skipped state during play. The installed status table also passed a check for Draw and Out. The career had different horses and owners from the supplied screenshots.

The [racing UI check](../tools/check_racing_ui.py) compares the entry calls with the race card, checks both foal widgets and verifies 60 English sire lines. It also checks that the Auto Advance prompt stays separate from Select Trait. The name checks covered 3,135 name pairs, 6,806 roster fields and 36,419 generated prefixes. The message scan found zero Japanese rows among 17,998 scripts and zero Japanese biographies among 1,474. These counts do not cover all graphics, movies or runtime combinations.

The display changes keep the existing save fields. This build uses the existing 64 MB HD memory profile and adds high-resolution textures and executable code to the expanded segment. Physical PSP compatibility is unverified.

The patch decoded against the Japanese v1.02 ISO to the same SHA-256 as the tested build.

| File | SHA-256 |
| --- | --- |
| ISO | `62B3C57C98B7E237A9C3F24A8F7E3F69B994EF6777503553F931C1B47C89FBD8` |
| xdelta | `A078F069CFD9E06F3BA3F2E8058249A563BEA092A6C634C57CF475486D14DDA4` |
