---
type: journal
date: 2026-12-08
tags: [journal, mobile, spirit, client, design]
summary: "Manasa rejected a ±4% pulse as 'almost static', then rejected a bright orb with specks as 'unsettling'; what she wants is Friday's idea: a smooth dark centre that visibly breathes (8 s) inside a soft layered halo, brand greens only, no dots, no texture, nothing that reads as a loader."
failed:
  - "Tried a ±4 % pulse with drifting coloured blobs and outward ripple rings (the 2026-12-04 demo); failed because the client read it as static and the rings as a loading animation, and the colours were not the MANI green"
  - "Tried tinting the spirit with each Library topic's colour; failed because the client asked for the correct MANI green code only"
  - "Tried a light moss orb with drifting lights and pearl specks (2026-12-08 morning); failed because Manasa read it as an orb with 'tiny dots and crater-like texture' that felt unsettling, and asked for the earlier dark centre and layered halo back"
---
2026-12-08

# The spirit has to breathe where you can see it

Manasa's email of 2026-12-07 (`docs/client/messages/2026-12-07-spirit-and-phase2-onboarding-designs.md`) set the
spirit's rules: the inner circle visibly expands and contracts in a continuous gentle rhythm; as it grows, the
faded area around it gets more diffuse; it must feel present but never like a loading animation; the correct MANI
green. The lookbook adds the greens: background `#0E2E1E`, ring/spirit `#47664E`.

Second round, the same day: she rejected the light orb and asked for Friday's dark centre with the halo. What stands
now: a dark disc (`#1f4733` heart to `#12301f` rim, feathered) at `full × (0.78 + 0.22 × breath)`, three halo layers of
`#47664E` that are strongest at the disc's edge (strength .55/.26/.14) and reach 1.35/1.8/2.4 radii, breathing with it;
nothing inside the disc. Lesson: her "halo" is the glow *around* a dark centre; a lit centre is an orb to her.

First answer (superseded the same day): radius `full × (0.72 + 0.28 × breath)` with `breath = (1 − cos(2πt/8))/2`; a halo from `0.7r`
to `(1.55 + 0.55 × breath) r` whose strength falls as it widens; a feathered rim rather than a drawn edge; three
slow lights and sixty pearl specks inside; no rings, no rotation. The voice level during a recording adds at most
~6 % size and some brightness so breathing stays the dominant motion. The reference is the web demo
(`scratchpad` → deployed at spirit-mani.vercel.app) and the Skia port in `mobile/src/lib/spirit.ts`, kept in step
by hand.

Lesson: when a client says "too subtle", double the amplitude you think is tasteful and slow it down; subtlety on a
designer's monitor is invisible on a phone. See [[skia-canvas-rebuilds-on-every-react-render-2026-12-07]].
