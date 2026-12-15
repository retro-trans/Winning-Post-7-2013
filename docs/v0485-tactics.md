# 0.4.85 Change Tactics header

The game draws the header from two strips in texture 407. The first is 226 × 18 pixels and the second is 132 × 18. ImageGen redrew the eleven original labels on a [lettering sheet](../work/ui/ftx/tactics-head-en.png). The [layout](../work/ui/ftx/tactics-header.json) positions each label independently so that the descender in Jockey and the slash in S/A fit their cells.

The [texture packer](../tools/pack_tactics.c) samples the lettering into two indexed sprites at twice the original resolution. Only the two matching header regions use the new artwork. The arrows, mood icons, controls and race data are unchanged.

## Verification

I loaded a copy of a May 1987 career in muted PPSSPP and opened Change Tactics for the 18-runner Tenno Sho (Spring) at Kyoto. No career was saved.

- Compared the [previous header](../work/ui/runs/v0485-original.png) with the [new header](../work/ui/runs/v0485-tactics.png) and checked the [tutorial](../work/ui/runs/v0485-tutorial.png). Differences in the runner rows were confined to the animated selection area on row two.
- Pressing R moved Shin Brown's marker [from S to C](../work/ui/runs/v0485-change.png). The headings stayed in place.
- The racing UI checks verified both header entries against the installed texture and checked contrast in all eleven cells. The message page and generated name suites also passed.
- Applying the patch to the Japanese v1.02 ISO reproduced the new ISO byte for byte.

The two 512 × 64 indexed buffers and their shared palette use 65 KiB in the existing 64 MB HD profile. Physical PSP compatibility remains unverified.

| File | SHA-256 |
| --- | --- |
| ISO | `735aa7602f18649c2011cd1bc92124892e39c87e16365e234935b680c05de84d` |
| xdelta | `a83b7ad75b8fb51b996f487036431ac4fb40aaff2df7733b45edfee152b85803` |
