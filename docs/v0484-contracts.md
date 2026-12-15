# 0.4.84 Farm contracts and horse owners

The contract screen draws the headings on a background texture and the manager data separately. The previous English captions extended underneath the training badge and skill grades. The [panel layout](../work/ui/ftx/farm-panels.json) now reserves space for both. The four grades move together, and the name renderer fits each manager into the space before the fee column. The dashes on the initial contract use the Latin font. Paid contracts use the existing yen formatter without changing fee calculations.

The racehorse details screen called the stock owner lookup directly. The active, retired and foal cards and their list views now share one display helper. It uses the existing [club spellings](../work/translation/en/owner-clubs.en.json) and preserves the separate player-name path. The change affects display only.

## Testing

I used a muted, isolated PPSSPP profile with a copy of a May 1987 career. No career was saved.

- For [Thunder R](../work/ui/runs/v0484-details.png) I supplied club ID 16 to the owner lookup on the Countess Up card. I repeated this with all seven club IDs and checked the returned text. Reopening the card normally restored [Michio Sahara](../work/ui/runs/v0484-original-owner.png). The preview changes only the display argument. It does not assign a new owner to Countess Up.
- For the [new contract preview](../work/ui/runs/v0484-managers.png) I invoked the 2014 candidate list from the horse menu and hid the previous menu's background in the test session. The farm panel itself, the four candidate records and the focus badges come from the game. I also exercised the [paid-contract branch](../work/ui/runs/v0484-paid.png) in the debugger. “Replace” measured 37 pixels in a 35-pixel column. “Swap” measures 25.

The racing UI, message page and generated name checks passed. Decoding the xdelta against the Japanese v1.02 ISO reproduced the local build byte for byte.

The HD build uses the existing 64 MB profile. The new two-tile background uses 512 KiB of texture data in the executable. Physical PSP memory use and compatibility remain unverified.

| File | SHA-256 |
| --- | --- |
| ISO | `a9427b48f00d44419263158ed9450e895b59834217062dfc345825769a95fa17` |
| xdelta | `ac4ef8e035800533386a8c039878c834c2cebe95af9d42e3137a400ad231ab85` |
