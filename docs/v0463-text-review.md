# Custom jockey editor review for 0.4.63

## Text and layout

Checked the captions against the actions. Gender, Face, Name, Abilities and Traits are common to both custom menus. Auto Stats is the extra action in the longer menu. The shared sprite sheet also contains Tactics. The built-in jockey editor keeps its original reading command. The shared name prompts omit the length because the two editors have different capacities.

The labels Lead/Stalk, Stalk/Close and Close/Deep match the header. Each uses the same baseline and 44-texel text area starting at x = 8 in the 200 × 65 panel. The highlight arrow begins at x = 53. The original background is cleared across the full caption area. Square selects a trait, Circle confirms and Cross cancels.

## Name storage

The ten custom slots have 40-byte records. Surname and given name occupy seven bytes each at offsets 4 and 11. Each fits six Latin letters and a terminator. Two-byte characters consume two bytes. The editor unpacks saved letters for the native keyboard and packs them again only on acceptance. The space in Thomas Barker is for display only.

Each successful name change sends the two components in family-first order through the native sort encoder. The 13-byte field at offset 18 holds up to twelve encoded letters and a terminator. The original registration check still runs. This key supports sorting and carries no pronunciation guarantee.

## Verification

Used the isolated, muted PPSSPP 1.17.1 profile. Entered Barker and Thomas, attempted a seventh surname letter, changed all three ratings and selected Start and Long Reins. Registered the jockey, saved edit data and restarted PPSSPP. Both names, the encoded key, all three ratings and both traits matched after loading. Checked the longer menu's dispatch table in the installed executable. The emulator test used the shorter menu.

The [name checker](../tools/check_generated_names.py) verifies both command tables, the original validation branch, the six name hooks and the Square caption. Host checks include punctuation, spaces and exact-length names. The local HD build uses the existing 64 MB profile. Physical PSP operation has not been verified.

After restarting, opened the saved [command menu](../work/ui/runs/v0463-235132-963419.png). Both the [surname](../work/ui/runs/v0463-235137-300488.png) and [given name](../work/ui/runs/v0463-235156-403865.png) appeared in the keyboard. Checked the [rating selector](../work/ui/runs/v0463-235207-716113.png) and [trait picker](../work/ui/runs/v0463-235210-968644.png) again.

The final scan found no Japanese literals across 17,998 script rows or 1,474 linked biographies. The 132 fullwidth-only rows are tracked separately. These checks exclude text embedded in artwork and movies.

## Local files

Decoded the xdelta against the Japanese v1.02 ISO. Its output matched the tested ISO byte for byte by SHA-256.

| File | SHA-256 |
| --- | --- |
| ISO | `492D4264DAEC960DD881B8B9C8C4B39BE40FC750D4FE53A475F826A5A5554535` |
| xdelta | `890007285A811F99F99D731AB02E4F2335D8732FD34FF39877CADC5ADECDF28B` |
