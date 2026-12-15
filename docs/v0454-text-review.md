# Text review for 0.4.54

[Captures and hashes](../work/ui/v0454-text-review.json) · [Previous review](v0453-text-review.md) · [Local search](../work/source/japanese-review/index.html)

## Names after purchase

In the January 1984 replay the [editor](../work/ui/runs/v0454-125810-208467.png) kept Kyowa Thunder at confirmation. The original-name branch at 0x18A54 and the matching native spellings at 0x210A48 confirm that the input did not become a custom name. The full spelling appeared in [dialogue](../work/ui/runs/v0454-125822-885033.png), [Details](../work/ui/runs/v0454-130013-272716.png), both [regular](../work/ui/runs/v0454-130015-223459.png) and [alternate](../work/ui/runs/v0454-130017-209168.png) Results, [Pedigree](../work/ui/runs/v0454-130023-316541.png), [Graph](../work/ui/runs/v0454-130025-250063.png) and [Stats](../work/ui/runs/v0454-130027-153666.png). The Results rows retain the same type size for upcoming and completed races. The [weekend](../work/ui/runs/v0454-125949-178603.png) and [trainer](../work/ui/runs/v0454-130008-450850.png) cards retained their layout.

The call at 0x56154 now uses the Latin name when it fits alongside the original two-byte origin symbol and a terminator in 31 bytes. A host test checked a missing name and lengths 0–78. Over 28 bytes, the routine falls back to the original lookup. Calls at 0xEE774 and 0x2A54F8 use the Latin lookup without a marker. Other horse names, custom spellings and origin symbols still need in-game samples.

## Checks and remaining work

- The [Week 2 newspaper](../work/ui/runs/v0454-125845-103006.png) retained all 34 pages and 2,367 draws. No kana or kanji were detected in the draws. All 20 earnings conversions, 1,364 adjacent pairs, 2,067 type checks and 39 [card margins](../work/ui/runs/v0454-news-12.png) passed. The [navigation](../work/ui/runs/v0454-news-05.png) inset measured 16–19 pixels at 2×.
- The Graph tab still has three Japanese legend labels, a Japanese training partner and a full-width grade. The course Miho Woodchip renders at 2/2/10 from 0xD7F64 alongside cells at 7/7/10. See the [local trace](../work/source/japanese-review/graph54.json). The pedigree's last column is dense and needs review.
- The search page passed checks for all 12 tabs and grouping of 2,568 referenced offsets into 2,147 candidates. Some are names, symbols or formatting fragments. The 2,059 remaining Japanese message rows include 1,286 biographies. Art, video captions, additional dates and scenario branches still need review.
- Verified 1,338 UI references, eight purchase question variants, 62 tracks, 32 series, 1,824 authenticated cache changes and reconstruction from the original ISO with xdelta. Archive entries, non-executable file layout and all 17,998 message rows match 0.4.53. This replay used muted PPSSPP and did not overwrite a career save. The new name lookup and its memory use are untested on PSP hardware.
