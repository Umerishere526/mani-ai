---
summary: Fonts embedded through app.json's expo-font plugin never reach Expo Go; load them with useFonts too, or headings silently fall back to the system face.
failed:
  - "Tried embedding Libre Baskerville only through the expo-font config plugin; failed because Expo Go is a prebuilt app and embeds none of the app's fonts, so the client saw the wrong heading font on her phone."
---
2026-12-08

The client said on the call that the heading font was wrong. The code was right; the font was simply never loaded in
Expo Go, which is how she tests. `mobile/src/app/_layout.tsx` now also loads it with `useFonts` under the same family
name and holds the splash screen until it has loaded. A build still embeds it through the plugin.

Avenir needs nothing: it is an iOS system font. Its weights are separate faces (Avenir-Book, -Medium, -Heavy, -Black),
so each weight is its own `font-body-*` utility in `global.css`.

Related: [[spirit-must-breathe-visibly-2026-12-08]].
