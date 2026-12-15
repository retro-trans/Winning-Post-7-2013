# 0.4.87 Race results

The post-race selection menu placed the horse at byte 14 and the result at byte 34, padding both names with two-byte spaces. This could overwrite a long jockey name or split a space after a Latin name. The rank used a separate padded, two-digit Japanese format. The visible “3着” means third place. The extra characters before the number have no racing meaning.

The display callback now builds one bounded row, separating the names and rank with slashes. It uses the Latin runner lookup and the roster's ordinal formatter. The game still chooses the finishing position and handles a non-finisher separately.

The Payouts screen stores amounts in tens of yen. The new formatter adds the units digit and groups the exact amount in thousands. It leaves the payout calculations and betting records unchanged.

## Verification

The racing UI, message page and generated name checks passed. The host tests exercise all 18 positions, all the payout amounts from the report and a 32-bit boundary case. The HD build uses the existing 64 MB profile and a 96-byte temporary row. Physical PSP compatibility remains unverified.

In a muted PPSSPP profile with a copy of the May 1987 save, the [previous menu](../work/ui/runs/v0487-finishold.png) cut off the rider's name. For the [third-place preview](../work/ui/runs/v0487-third-preview.png) I temporarily supplied Shinji Iwagami, Noooo and rank 3 to the display callback. The preview was taken before the final top-strip spacing adjustment. No career was saved.

On the final build I selected Cloudy in the display lookup to test the [finish header](../work/ui/runs/v0487-final-results.png) and [payouts](../work/ui/runs/v0487-payouts.png). The [post-race menu](../work/ui/runs/v0487-interview.png) used the career's own names and position. Youichi Kawauchi and Shin Brown both fit in full alongside 16th.

Decoding the patch against the Japanese v1.02 disc reproduced the local build byte for byte.

| File | SHA-256 |
| --- | --- |
| ISO | `68848b9157987c6227c239bbfec78be66918f5427846b57dd8266287e35c002d` |
| xdelta | `48d67665f4973de4d87625663dc7454c3b8171dffec4edffc37dcb17c63bc3d1` |
