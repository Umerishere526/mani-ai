---
summary: NativeWind's rem is 14 on the phone and 16 in the web preview, so class spacing measured on web is about an eighth larger than on the device.
failed:
  - "Tried aligning Home's greeting with the theme chip's straight edge from the chip's min-h-11 measured on web (44pt, radius 22); failed because on the phone min-h-11 is 38.5pt (radius about 19), leaving the greeting about 3pt off."
---

2026-12-16

Manasa asked for Home's greeting to start where the first theme chip's rounded end turns straight. The offset was
computed from `min-h-11`, which the web preview renders as 44px. On an iPhone the chip measured about 38pt tall, because
NativeWind's rem is 14 on native and 16 on web, so every rem-based class (spacing, sizes) is 12.5% smaller on the phone.

What holds:

- When two things must line up exactly, give both their size in points through `style` (or arbitrary `[22px]`
  classes), not one rem class and one number. `theme-chip.tsx` now sets its height in points for this reason.
- The web preview is good for layout and wrapping, not for exact point measurements. Check exact alignment on a phone
  screenshot: 1320px wide is an iPhone at 3x, so divide by 3 for points.

See [[expo-go-preview-testing]] for how the web preview is driven.
