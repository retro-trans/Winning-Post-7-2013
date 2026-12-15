# Farm, club and breeding screens in 0.4.70

I tested the local HD ISO in muted PPSSPP 1.17.1 using a separate copy of the May 1987, week 1 save. The original career was left untouched.

| Screen | What I verified |
| --- | --- |
| [Hot Springs](../work/ui/runs/panels470-111927-868026.png) | Build cost is 300M yen, build time is 8 wk and monthly upkeep is 1M yen. Both lines of the effect fit. |
| [Club](../work/ui/runs/panels470-111956-545380.png) | Gaisen Takamatsu, 495M yen and four horse counts have a separate value column. |
| [Pedigree](../work/ui/runs/panels470-112038-258804.png) | Katuragi Ace has a 7.5M yen stud fee. Koei Hope has a value of 31M yen. Age and coat are separate. The two growth fields read Late and Very Late. |
| [Factors enabled](../work/ui/runs/panels470-112050-097481.png) | All 15 legend labels are in English. The colored marks and horse icons remain in their original order. |
| [Rating](../work/ui/runs/panels470-112039-721709.png) | The grade and risk icons clear their headings. The manager's assessment starts after its label. |

I also opened [Base](../work/ui/runs/v0470-facility-0.png), [Pasture](../work/ui/runs/v0470-facility-1.png), [Hill Track](../work/ui/runs/v0470-facility-2.png), [Training Track](../work/ui/runs/v0470-facility-3.png), [Youngstock](../work/ui/runs/v0470-facility-4.png), [Stallion Barn](../work/ui/runs/v0470-facility-5.png), [Rest Barn](../work/ui/runs/v0470-facility-6.png), [Tourism](../work/ui/runs/v0470-facility-7.png) and [Vet Clinic](../work/ui/runs/v0470-facility-8.png).

## Translation review

I compared all 37 facility rows from B01.142 through B01.178 against the source. Hill Track exercises two-year-olds before they enter training. Training Track does the same for yearlings. Both also exercise resting horses. The clinic looks after mares after foaling and injured horses.

I edited B01.149–154 to put resting horses first and keep the training condition with each age group. B01.172 keeps the greater-effect note together. These seven rows now preserve the source line breaks. The comparison uses Very Late for the existing Late Maturing caption to distinguish it from Late in the narrow Growth field. Extras refers to extra shares.

I proofread the rendered screens and checked the installed message controls and line breaks for all 42 facility variants. The widest line uses 142 of 149 pixels. The save covered one upgrade state per facility and a positive club balance. Other upgrade states and negative balances were not exercised in play.

## Build checks

The racing UI and message page checks passed. The xdelta decoded against the original Japanese v1.02 ISO and matched the tested image byte for byte.

| File | SHA-256 |
| --- | --- |
| ISO | `7dc6487ec0998aeab656fd802ac0571fc4c8d80489cd715363e1965571434b01` |
| xdelta | `67a4b741a4e818c7b089009f0e32ad84d2c181608a9bc720956b4f40a17d5cd7` |

This build adds panel textures and drawing routines to the existing 64 MB HD profile. The extra texture memory and executable hooks remain unverified on physical PSP hardware.
