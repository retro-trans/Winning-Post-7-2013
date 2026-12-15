# Finish screen in 0.4.80

The previous fitter could squeeze “1/2 L” and “3/4 L” more than “1 3/4 L”. The new layout measures the printed letters and keeps fractional advances between them. All 21 margin and status labels fit the 45-pixel text area at size 14. The Finish screen abbreviates “Distanced” to “Dist.” and “Did Not Finish” to “DNF”. Other screens keep the full labels.

The table uses the same spacing method for horses, riders, sex and age, weight, winning times and margins. The winner, stable, owner and parents use it too. Long names still narrow as needed to stay in their columns.

## Checks

- In the muted PPSSPP test profile, the [first six finishers](../work/ui/runs/v0480-finish.png) and [later results](../work/ui/runs/v0480-margins.png) show the Tenno Sho (Spring) in the May 1987 test save. Fleet Hope finished three quarters of a length behind the previous horse. Shin Brown retained the red highlight.
- I cycled through all 21 display labels by temporarily substituting the margin lookup index in the emulator. The [side-by-side comparison](../work/ui/runs/v0480-spacing-test.png) shows test values for the fractions and statuses. This did not change the stored results or save.
- The racing UI, message page and generated name checks passed. Decoding the xdelta against the Japanese v1.02 image reproduced the ISO byte for byte.

The new display code uses the existing glyph textures and the 64 MB HD profile. The ISO size is unchanged from 0.4.79. Renderer compatibility and memory use on physical PSP hardware remain unverified.

| File | SHA-256 |
| --- | --- |
| ISO | `066c9bde05e38b5b31c0d5700d523e0b2127e36e7a4df2769e56d9326bae7e1b` |
| xdelta | `2496395fade3179f6da27c4ab52ec2964568df242017a49d903ae9b388b01d6a` |
