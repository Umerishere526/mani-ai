---
type: journal
date: 2026-12-07
tags: [journal, mobile, skia, reanimated, animation]
summary: "A Skia Canvas inside a component that re-renders (audio status every 500 ms) rebuilt its picture recorder on each render and jolted the animation; memo the canvas so only shared values drive it."
failed:
  - "Tried blaming dropped frames (measured ~2 ms per draw, 16.6 ms between frames); failed because frames were not being dropped, the picture was being rebuilt"
---
2026-12-07

# A Skia canvas redraws from scratch on every React re-render

The exercise player's spirit (`mobile/src/components/exercises/spirit-canvas.tsx`) stuttered: the motes moved
"tic tic", not smoothly. Timing showed a draw cost ~2 ms and frames arrived every 16.6 ms, so frames were not the
problem. A render log showed the canvas component re-rendering every 500 ms: expo-audio's `playbackStatusUpdate`
re-rendered the player screen, and the `Canvas` with `createPicture` inside `useDerivedValue` rebuilt its recorder
each time, restarting the animation's state.

Fix: export the canvas as `memo(SpiritCanvas)` and give it only stable props (a `SharedValue` for the voice level,
numbers for size). Everything that moves is driven by `useClock` and shared values on the UI thread; React renders
the canvas once.

Rule of thumb for Skia on native: if a Canvas sits under anything that re-renders on a timer, memo it and pass
shared values, never fresh objects, through its props. Related: [[mani-mobile-ui-port]].
