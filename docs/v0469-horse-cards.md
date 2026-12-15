# Horse cards and race tactics in 0.4.69

I used muted PPSSPP 1.17.1 and a copy of a January 1984 career. The screenshots below come from the local English ISO. The horses and ages in this career differ from some of the supplied examples.

| Screen | Result |
| --- | --- |
| [Active Siblings](../work/ui/runs/v0469-090702-378420.png) | Sakura Toko, Admire Way and Admire Meteor appear in Latin letters. The averages read 20.11M yen and 0.6. |
| [Overseas Cards](../work/ui/runs/v0469-090712-891117.png) | Bering costs 4 gold charms. The cost label and amount have separate space. Sex, Status and Born line up with their columns. The test year has yearlings on this page. |
| [Stallion details](../work/ui/runs/v0469-090719-491761.png) | Northern Taste shows a 13M yen stud fee, Yoshino Hayakita Farm, Sire Rank 2 and 101.64M yen in progeny earnings. Chestnut clears the R prompt. |
| [Stallion progeny](../work/ui/runs/v0469-090721-247450.png) | Shadai Sophia's Oka Sho fits beside the chart. The distance labels leave the bars and totals clear. |
| [Pedigree](../work/ui/runs/v0469-090723-679234.png) | Northern Dancer fits before the first factor. The banner still shows Northern Dancer Line. |
| [Farm](../work/ui/runs/v0469-090739-880025.png) | Orimo Farm has separate Rapport and value fields. Rank labels are plain numbers and the year labels no longer touch. |
| [Broodmare progeny](../work/ui/runs/v0469-090731-254597.png) | Admire Success and Agnes Lady '83 share a baseline with the age, sire and class fields. The unnamed foal uses the dam's name and year. |
| [Race tactics](../work/ui/runs/v0469-091032-138565.png) | All 16 horses and jockeys appear in Latin letters. Al Chandelier and Minami match the [planned race](../work/ui/runs/v0469-090848-452821.png). [Changing tactics](../work/ui/runs/v0469-091041-500297.png) kept the surname visible. I switched back and [confirmed](../work/ui/runs/v0469-091045-735889.png). |

## Where the names came from

The sibling and broodmare rows asked the game for the kana field. Tactics used a Japanese copy in each race entry and copied just six bytes for the jockey. These routes explain the discrepancy even for a horse with an existing Latin spelling. The display now uses the horse ID and the Race Entry surname lookup. The patch leaves the stored names, race cache and generation rules alone. A screenshot cannot establish whether each individual horse was generated in a particular save.

## Checks

I checked the translations against the source, shortened labels for the available columns and proofread the rendered screens. The installed-code checks compare the name, currency and race title calls across screens and verify the jump past the old surname copy. The tests covered 2,038 race captions, 3,135 name pairs, 6,806 roster fields and 36,419 name prefixes. The message scan found no Japanese rows among 17,998 scripts or 1,474 bios. It does not cover all graphics or every possible saved name.

This HD build uses the existing 64 MB memory profile, additional textures and executable hooks. Physical PSP compatibility remains unverified. The xdelta decoded against the Japanese v1.02 disc image to the same SHA-256 as the tested ISO.

| File | SHA-256 |
| --- | --- |
| ISO | `8344ACE245FAE3228358E059B84D93B5CD098D81F9D3B1E989E121F7A43A7EE6` |
| xdelta | `E12CD1949D417CDE068918380959A3A371A19216B9FD161179989DE79418D074` |
