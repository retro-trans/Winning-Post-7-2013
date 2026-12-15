# Race-day Paper crash in 0.4.71

Selecting Paper from the race-day menu crashed PPSSPP 1.20.4 with "Bad Execution Address" at 00000337. PPSSPP 1.17.1 ignores the bad accesses and hangs on the same screen. I reproduced the fault in 0.4.60, 0.4.68 and 0.4.69 with a copy of the May 1987, week 1 save. The Tenno Sho (Spring) race day follows the first Next. The career was not saved.

## Cause

The Paper's reporter panel formats each comment into a heap block with `sprintf`. The executable requests 0x95 bytes at 0x08BD53AC. The six panel lines hold 22, 22, 22, 22, 30 and 30 bytes, 148 in total. English comments join up to five script rows from B15. The third reporter's comment in this save is 248 bytes.

The overflow overwrote the next heap block header with text ("e's ", "reas"). The allocator then placed a glyph texture on top of a live sprite. The texture's raster pointer became the sprite's draw-list link. The sprite walk at 0x0882D49C then called through a vtable inside glyph pixels, which held 0x337.

With PPSSPP's `IgnoreBadMemAccess = False`, emulation stops at the first bad read in the allocator at 0x08C31190. The project launcher leaves the default setting. I used a separate launcher copy for this check.

## Fix

- The comment buffer is now 0x400 bytes. I estimate the longest B15 combinations at about 330 bytes from the row lengths.
- `hd_paper_line` replaces the stock byte-count split at 0x08BD5514. It wraps whole words by measured width in the stock 11- and 15-cell line widths. It also adds the missing space between joined sentences and converts full-width digits.
- A comment that does not fit at the stock 12/6 type uses one narrower step. Thin letters disappear at the step after that. If the comment still does not fit, the sixth line ends with an ellipsis. `hd_paper_done` restores the panel type after the sixth line at 0x08BD56A8.

None of the three patched instructions carries a loader relocation.

## Verification

Tested in muted PPSSPP 1.17.1 with bad memory accesses treated as errors. The log recorded zero memory faults.

| Screen | Result |
| --- | --- |
| [Before, with only the buffer enlarged](../work/ui/runs/v0471-paper-before.png) | Words split at 22 and 30 bytes, sentences ran together and the text stopped at "the Grad". |
| [First two reporters](../work/ui/runs/v0471-paper-comments.png) | Full comments at the stock size. "4 other marked runners" uses a Latin digit. |
| [The 248-byte comment](../work/ui/runs/v0471-paper-long-comment.png) | All five sentences fit in six lines at the stock size. |
| [Injected 365-byte comment](../work/ui/runs/v0471-paper-overflow-test.png) | Uses the narrower step and ends with "Nishino...". The next reporter returns to the stock size. |
| [Odds after Paper](../work/ui/runs/v0471-paper-then-odds.png) | Paper closed and reopened, then Odds opened and closed normally. |

In the 365-byte test, about 260 bytes fit before the ellipsis. Shorter B15 wording would keep the longest combinations whole. The racing form columns and horse names are still in Japanese. The guest columnist's line below the reporters is clipped at the left edge of the panel. That is a separate draw path. Physical PSP testing is still pending. The fix only enlarges a heap request and changes display code.

| File | SHA-256 |
| --- | --- |
| ISO | `C4319C8F26CAA50620C87984B1C47F26F077B894282978EA1745054E9EE66C99` |
| xdelta | `37F4E58AF46537A120E2367F5B2C4B5CB6CC19D067529A0949FB643EFA74E72F` |
