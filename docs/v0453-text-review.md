# Text review for 0.4.53

[Evidence and hashes](../work/ui/v0453-text-review.json) · [Previous review](v0452-text-review.md) · [Local search](../work/source/japanese-review/index.html)

Confirmation now compares the complete name at editor offset 0x308 with the stock Latin name. The preview logic remains separate. A host test of the comparison covered exact and edited spellings of lengths 1–18, a shorter reference, empty input, a non-Latin name, a missing spelling and an invalid ID.

The January 1984 replay took the original-name branch at 0x18A54. The comparison at 0x210A48 then had identical native spellings. [Post-purchase dialogue](../work/ui/runs/v0453-124747-940965.png) retained Kyowa Thunder. The [week 3 profile](../work/ui/runs/v0453-125023-035750.png) still showed Japanese through the separate origin symbol routine. It calls 0x56308 at 0x56154 after writing the origin marker. Each output buffer has 31 bytes.

The [regular](../work/ui/runs/v0453-125025-023991.png) and [alternate](../work/ui/runs/v0453-125027-007839.png) results rows use the same size. The upcoming race matches the completed runs. All 34 newspaper pages retained the spacing, type and navigation results from 0.4.51. The trainer card was clear of overlap. This replay loaded the original Week 1 career and did not overwrite a save.

Verified 1,338 UI references, eight purchase question variants, 62 tracks, 32 series and the reconstructed patch. Archive entries, non-executable disc layout and all 17,998 message rows match 0.4.52. Muted PPSSPP only. The confirmation hook remains untested on hardware.
