# Text review for 0.4.59

[Previous review](v0458-text-review.md) · [Auction catalog](../work/translation/en/auction-dialogue.en.json)

## Auction dialogue

Checked B10.000–346 in five groups of 80, 80, 80, 80 and 27 rows. The catalog supplies English for 244 rows. The build changes 231 rows, including 226 that still contained Japanese in 0.4.58. The other five edits were B10.026, B10.125, B10.126, B10.128 and B10.135.

Checked the wording against auction events and the two secretary voices, then reviewed clarity, bidding and sale terminology and proofread punctuation and substitutions. All 257 original script calls remain in order. The report check exercises 48 training-sale assessments. The 531 sampled branches fit within four estimated lines. Variable names and bids can produce different widths in play.

The muted January 1984 test reached the [opening](../work/ui/runs/v0459-150901-377725.png), [filly and breeder](../work/ui/runs/v0459-150929-425327.png) and [29 million yen offer](../work/ui/runs/v0459-150934-660092.png). Ten marked foals still used the Japanese name field on the selection list. The display call sites are addressed in the next build.

## Build check

The B10 page occupies 52,032 bytes. The relocated message archive starts at sector 665160 and occupies 3,632,000 bytes. Both directories checked out for 17,998 unique rows, 91 pages and 1,113 remapped rows. The UI and cache checks covered 1,338 references and 1,817 updated blocks. Scanning the installed archive found 1,671 rows containing Japanese.

The reconstructed 1,385,922,560-byte ISO matched SHA-256 `C444B99FD7B2605840C5303313D91C1F00D1021189200AE1784490C7AB68AAC8`. The 11,824,061-byte patch has SHA-256 `3FFDD327CCB9389E3E64670B9ED805122FA6FBC3D24862D1E5C84250E5D54D75`. The HD executable requests 64 MB. Physical PSP compatibility remains untested.
