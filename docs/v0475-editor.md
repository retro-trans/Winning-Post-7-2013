# Horse and people editors in 0.4.75

Checked with a muted, isolated PPSSPP profile. Test input stayed in that profile.

| Screen | What to check |
| --- | --- |
| [I Am Actress](../work/ui/runs/v0475-abilities.png) | The labels clear the first grade and the selector arrows. The distance reads 1400-1800m. |
| [Starting stallion](../work/ui/runs/v0475-stallion.png) | The Style row has eight choices. The last one fits before the right arrow. |
| [Missing surname](../work/ui/runs/v0475-surname.png) and [missing given name](../work/ui/runs/v0475-given.png) | Leaving the custom jockey editor with either name field empty gives the corresponding English prompt. |
| [Trainer](../work/ui/runs/v0475-trainer.png) | Tadakazu Akikawa's five grades and all four rows of traits fit above the list. |
| [Owner](../work/ui/runs/v0475-owner.png) | Alphan appears above manager Shigeo Okazaki. The entire jacket is visible. |
| [Farm](../work/ui/runs/v0475-farm.png) | The title and selected row both read Land Farm. The manager and grades move up one row. |

## Short labels

The game allows 36 pixels per choice at native resolution. V. Early means precocious, V. Late means late maturing and X. Late means very late maturing. VE x2 and Early x2 indicate a second peak for precocious and early horses respectively. Flex F and Flex C are versatile runners who favor a forward position or closing from behind. Deep means a deep closer.

## Compatibility

The editor keeps its existing choice order, IDs and save format. The people cards hide the phonetic fields while preserving the underlying readings. Display names use the project's club and farm catalogs. A custom name outside those catalogs keeps its original spelling.

The HD build uses the existing 64 MB profile. The additional textures and code increase the ISO size by about 1.25 MiB over 0.4.74. Memory use and compatibility on physical PSP hardware remain unverified.

## Verification

The UI, generated name and message page checks passed. Decoding the xdelta with the original Japanese v1.02 ISO reproduced the local test image byte for byte.

| File | SHA-256 |
| --- | --- |
| ISO | `8452510438397aed8b29e2b52718fb0dcdf2fecdaa97a439faa2a56d52f8401a` |
| xdelta | `0d6077e3f707eaacae1e1495aab635158b9397887f03244574e8937805e00f44` |
