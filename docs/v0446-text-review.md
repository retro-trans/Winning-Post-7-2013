# Text review for 0.4.46

[Local search](../work/source/japanese-review/index.html) · [Screen captures and hashes](../work/ui/v0446-text-review.json) · [Earlier measurements](v0445-text-review.md)

The local search covers 17,998 message rows. The 2,059 rows with Japanese text still match the original game byte for byte. They contain 35,365 Japanese spans, including 1,286 biographies counted by row. The executable has 7,550 candidates. The 2,849 referenced offsets form 2,390 groups including 99 full-width Latin or number groups, 104 format groups and 593 name matches. The tags overlap. References can point to internal data. All eleven search tabs, paging, ID search and exact offset grouping passed.

## Career replay in muted PPSSPP

- The renderer now accounts for fractional pixels when advancing. Of 178 ASCII glyphs sampled from the horse selection screen, 155 adjacent pairs on the same baseline advanced by the exact glyph width, one included five extra pixels between fields and the rest crossed lines or larger gaps. The weekly results show separate columns for track, race, grade and winner.
- The owner surname in B22.068 and horse in B22.096 now display as Soma and Kyowa Thunder. The three affix choices and the Horse heading are in English. The keyboard still shows Kyowa Thunde. The old save slot still contains Japanese metadata. No career slot was overwritten.
- All four weather rows use 12/7/12, with a clear gap after Nakayama. The translated newspaper masthead and the three centered captions appear in game. A debut headline suffix and two trainer surnames remain Japanese. Article lines break inside words. The Pick column and one jockey label shrink. Club aliases need confirmation.
- The date and horse name input alphabets, voiced names and save fields retain their original limits. The changes to the shared renderer and extended load segment have only been exercised in PPSSPP. Physical PSP memory and code placement remain unverified.

## Disc checks

The installed-text check validated 975 references to 654 labels across four catalogs, including the profile's separate long record label and 242 relocated strings. The 62 track and 32 series names still fit their measured limits. Message data and non-executable file positions match 0.4.45. The sole changed indexed page, 201-01, matched the preview. All 1,824 changed install-cache blocks authenticated. Decoding the xdelta against the original v1.02 ISO reproduced the SHA-256.
