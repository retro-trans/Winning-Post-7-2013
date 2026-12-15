# Text and name review for 0.4.62

[Previous review](v0461-text-review.md) · [Local search page](../work/source/japanese-review/index.html)

## Message archive

Reviewed all 408 entries of B59 in sequence, including the surrounding variants and redirects. The five 80-row groups and final eight rows each received a full pass. The [English catalog](../work/translation/en/breeding-events.en.json) has 385 new translations and the seven previously localized entries. Sixteen rows consist entirely of controls. The builder applies the English to the original byte offsets so that the earlier translations cannot shift the subsequent controls.

- Checked the direction of breeding requests, the rebreeding option in June, foaling stories, rival congratulations, a journalist's stay at the farm, the jockey's request for a ride, the discounted sale and the closing messages. Matched the breeding theory names to the dictionary.
- Kept Noel and Ena's references to themselves by name, the farm staff's casual and formal alternatives and Otori's boasting. Checked the neighboring lines to distinguish the two generations of owners. Preserved interrupted lines and the wrong-number pauses.
- Checked quotation marks, punctuation, spacing around inserted names, and the nested singular and plural white-horse lines. The currency substitution provides its own yen unit. The longest individual English branch in this bank before substitution is 245 bytes. Line breaks, control calls and split-width text are preserved.
- [Archive verification](../tools/check_message_pages.py) matched all 408 installed rows to the original controls and expected English, including all 58 calls. B59 occupies 53,760 bytes of the 65,536-byte cache slot. The 17,998 logical rows map to 101 pages. The new scan found zero Japanese literal spans, zero unparsed runs and zero Japanese biographies across the 1,474 links. The 132 fullwidth-only rows are a separate category.

## Name sources

The [name checker](../tools/check_generated_names.py) reads the installed executable's 3,135 sorted name pairs and verifies the pointers and Latin spellings. It checks 6,806 populated fields across both copies of nine roster tables. The owner pool contains 2,173 records per scenario. The 859 jockey and trainer entries in each scenario include foreign names that occupy both name cells. Corrected 160 spellings, including Robert, Beacon and Franken. The two historical owner labels use the matching roster spellings.

The [owner catalog](../work/translation/en/owner-pool.en.json) uses the game's pronunciation keys for Japanese names. Family and given names were separated using their written forms and readings. Company names, farms and foreign aliases needed separate handling. The game does not provide authoritative Latin spellings for every owner. Some readings and foreign transcriptions remain provisional.

Verified 15,846 paired spellings, one voice metadata record per entry and 467 preset names. The game can insert a space before an uppercase second component. Grouping by character count, byte length and the two joining rules checks the size bound for 251,095,716 ordered pairs, including combinations the game never selects. The maximum is 35 bytes in a 38-byte buffer, or 27 bytes for pairs within nine input cells. A host build of the display converter returned printable Latin text for all 36,419 distinct nonempty prefixes of stock components. It also passed explicit tests for mixed input, short kana, duplicate spaces and numeric markers.

## In-game checks

Used copied saves in a muted PPSSPP 1.17.1 profile. The naming captures are from the build before the final whitespace correction. The roster captures are from the final ISO.

| Check | Observation |
| --- | --- |
| [Initial foal label](../work/ui/runs/v0462-230230-311841.png) | Night Lady '82 and Hayasawa Farm were readable before naming. |
| [Auto](../work/ui/runs/v0462-230249-431706.png) | The next choice changed Round Strong to [Side Beauty](../work/ui/runs/v0462-230251-266598.png). |
| [Delete](../work/ui/runs/v0462-230253-102525.png) | Once the voice pair no longer matches, the editor gives a phonetic rendering of the remaining cells. The next Auto selection produced [Gentle Signal](../work/ui/runs/v0462-230255-037115.png). |
| [Voice search](../work/ui/runs/v0462-230328-519512.png) | Latin words appear in the original pronunciation groups. The second horse's [Auto choice](../work/ui/runs/v0462-230337-095457.png) was Precious Dome. |
| [Trainer dialogue](../work/ui/runs/v0462-230357-225303.png) | Confirmed Gentle Signal and Nohara in the handoff conversation. |
| [Owner roster](../work/ui/runs/v0462-230544-718190.png) | Hidaka Co., its representative Hiroshi Arai, Hidaka Diamond and the farm column all display in Latin letters. |
| [Trainer roster](../work/ui/runs/v0462-230558-431046.png) | Verified the trainer and both regular jockeys in the same panel. |

These checks cover the stock data and representative live paths. They do not replay every event, user-created prefix, imported save or future season. Removing a cell edits the underlying pronunciation, so the phonetic preview can differ from the original English name. Japanese embedded in executable text, art or movies remains a separate review area. The HD build uses the 64 MB PPSSPP configuration. It keeps the original save structure and voice IDs. Physical PSP operation is unverified.

## Patch verification

The 12,390,648-byte xdelta applied to the original Japanese v1.02 ISO reproduced the 1,388,636,160-byte testing ISO byte for byte.

| File | SHA-256 |
| --- | --- |
| ISO | `29CCACA83969B4A48BBFE16B725639441493BF8EF15AE379541FDA40317DE2BC` |
| xdelta | `CE744C0686DDE36ABAEB2EB41AAB485E2A82AA51606E8D99D55AB8FDCFED1118` |
