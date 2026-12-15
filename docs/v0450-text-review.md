# Text review for 0.4.50

[Evidence and hashes](../work/ui/v0450-text-review.json) · [Previous review](v0449-text-review.md) · [Local search](../work/source/japanese-review/index.html)

## Newspaper replay

The January 1984 week 2 issue has 34 pages and 2,367 text draws. All page counts and 20 earnings conversions match the earlier replay. No kana or kanji appeared in these draws. The tracker checked 1,364 adjacent pairs with a printable ASCII left neighbor and found no collisions.

| Check | 0.4.49 | 0.4.50 |
| --- | ---: | ---: |
| Font or full-width alphanumeric warnings in 2,067 draws | 184 | 0 |
| Mismatched date and title margins on 39 cards | 39 | 0 |
| Right inset of navigation text at 2× resolution | −10 to 12 px | 16 to 19 px |

The [navigation outline](../work/ui/runs/v0450-news-05.png) uses the measured glyph advances. The inset estimate compares the rightmost dark letter pixel against the blue end cap on 960 × 544 captures. The [race card](../work/ui/runs/v0450-news-12.png) date and title use the same 12-unit inset. The [grade list](../work/ui/runs/v0450-news-07.png), [owner column](../work/ui/runs/v0450-news-17.png), [jockey standings](../work/ui/runs/v0450-news-26.png) and [payout headings](../work/ui/runs/v0450-news-33.png) now use the 12/6/12 table face. Article text, navigation labels and compact share charts use 10/6/10. Page numbers retain 12/7/12. The type check excludes standalone icons, symbols, blanks and punctuation.

## Coverage outside this issue

The [weekend results](../work/ui/runs/v0450-121439-711790.png) still resize individual winners. The [week 3 trainer panel](../work/ui/runs/v0450-121507-644328.png) displays Japanese age and rank suffixes and a Japanese horse name over the English caption. Existing save metadata is unchanged. The ISO contains English date and owner formats for new saves at 0x460F60 and 0x460F74.

The 17,998 message rows match 0.4.49. All 1,033 UI references, 62 tracks, 32 series, 1,824 authenticated cache changes and the decoded patch passed. Tested with muted PPSSPP. The new display hooks and text measurements have no hardware verification.
