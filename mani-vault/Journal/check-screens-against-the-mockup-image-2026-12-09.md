---
summary: Every onboarding screen is checked side by side with its lookbook mockup image at phone size before it is shared; written notes and a lone screenshot let top-heavy layouts and a wrong ™ through
failed:
  - "Tried checking screens against the lookbook's written notes and a desktop-browser screenshot on their own; failed because the composition (where content sits on the screen, how much is left empty) is only in the images, and Manasa found nearly every screen top-heavy"
  - "Tried a shared onboarding frame that pinned Continue to the bottom edge and stacked content from the top; failed because the mockups put each screen's action right after its content, so every screen came out top-heavy with Continue disconnected"
---

2026-12-09

Manasa reviewed the onboarding in Expo Go and found the same faults on nearly every screen: top-heavy layouts, Continue
at the very bottom, the logo under the progress bar, a full-size ™, glowing outlines. See
[[../../docs/client/messages/2026-12-09-onboarding-review-in-expo-go]].

Two causes:

- **The check.** Screens were compared with the lookbook's text and looked at alone in a browser. The mockup images
  were never put beside the build, so nothing showed how far the composition had drifted. The check that works: crop
  the mockup from the lookbook PDF (`pdftoppm -r 150`), screenshot the screen at 393×759 (an iPhone 15 without its
  status bar and home indicator, since the browser has no safe areas), and put them side by side before anything is
  published.
- **The frame.** `OnboardingShell` had a `footer` slot pinned to the bottom edge. Every screen used it, so every
  screen got the same top-heavy shape. The shell now gives each screen the whole space under the top bar, and the
  screen places its own Continue.

What she said she wants from us: raise technical limits at once (Roca 2 is one: no font file), and review each screen
in Expo Go beside its mockup before a deployment is shared.

Related: [[expo-go-fixed-link-latest-update-2026-12-08]].
