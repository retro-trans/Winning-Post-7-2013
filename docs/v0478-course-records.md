# Course records in 0.4.78

The May 1987 save reproduced all nine Japanese names on the [original Chukyo page](../work/ui/runs/v0478-before.png). The [updated page](../work/ui/runs/v0478-tracks-chukyo.png) shows the same times, distances and empty slots with English names for five turf and four dirt records.

## Handling records set during play

Course records keep up to 14 packed name cells and no horse ID. The old lookup covered the starting records. The two Course Records display calls now retain known translations and ASCII spellings, then search the game's sorted HR_HN table for other names. A complete match takes priority. For compound names the longest matching first part with an exact second part wins. The game joins the two English parts using its usual spacing rules.

This rule can produce a different spelling for ambiguous names. Custom names without a match use the existing phonetic conversion. Only the displayed text changes. There are no writes to the record table or save data.

## Verification

Reviewed the eleven tabs in an isolated, muted PPSSPP profile. In this save every populated row had an English name that fit its column.

| Screens | | |
| --- | --- | --- |
| [Japan](../work/ui/runs/v0478-tracks-japan.png) | [Tokyo](../work/ui/runs/v0478-tracks-tokyo.png) | [Nakayama](../work/ui/runs/v0478-tracks-nakayama.png) |
| [Kyoto](../work/ui/runs/v0478-tracks-kyoto.png) | [Hanshin](../work/ui/runs/v0478-tracks-hanshin.png) | [Sapporo](../work/ui/runs/v0478-tracks-sapporo.png) |
| [Hakodate](../work/ui/runs/v0478-tracks-hakodate.png) | [Niigata](../work/ui/runs/v0478-tracks-niigata.png) | [Fukushima](../work/ui/runs/v0478-tracks-fukushima.png) |
| [Chukyo](../work/ui/runs/v0478-tracks-chukyo.png) | [Kokura](../work/ui/runs/v0478-tracks-kokura.png) | |

The racing UI, message page and generated name checks passed. The host C test verified all 15,846 packed components, the nine compound names from Chukyo and fallback handling for empty and unknown keys. The ISO size is unchanged from 0.4.77. The lookup uses the v1.02 game pointers and the existing 64 MB HD profile. Physical PSP behavior remains untested.

Decoding the xdelta against the Japanese v1.02 ISO reproduced the test image byte for byte.

| File | SHA-256 |
| --- | --- |
| ISO | `32bad558eafa4a2d1d219b916242a8e2db5e4600171caf3600bf2b658224ff3a` |
| xdelta | `e43f92337e8abb638b8a1638e4d232d92ae9ecc47e5789eea5eedd403caa0420` |
