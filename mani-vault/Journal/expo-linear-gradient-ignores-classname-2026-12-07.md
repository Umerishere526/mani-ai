---
type: journal
date: 2026-12-07
tags: [journal, mobile, nativewind, expo-linear-gradient]
summary: "expo-linear-gradient's LinearGradient drops className under NativeWind v5, so a gradient styled only by class renders with no size and the view behind shows through (the transparent Safety Support drawer)."
failed:
  - "Tried className=\"absolute inset-0\" on LinearGradient; failed because the component is not wrapped by NativeWind and got no style at all"
---
2026-12-07

# LinearGradient ignores className

The crisis drawer (`mobile/src/components/crisis/crisis-drawer.tsx`) looked transparent, with the chat text showing
through its copy. Its background was a `LinearGradient` styled with `className="absolute inset-0"`. NativeWind v5
only maps `className` on components it wraps (the core React Native set); `LinearGradient` from expo-linear-gradient
is not one of them, so the class produced no style and the gradient had zero size.

Fix: `style={StyleSheet.absoluteFill}` on the gradient. `ScreenBackground` already did this; the drawer and the
chat drawer's profile footer (`chat-drawer-profile-footer.tsx`, still open) did not.

Rule: on any third-party component, check that NativeWind wraps it before relying on `className`; otherwise use
`style`. See [[nativewind-v5-active-state-on-nested-view]] for another NativeWind v5 edge.
