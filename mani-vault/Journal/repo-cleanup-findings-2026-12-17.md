---
type: journal
date: 2026-12-17
apps: [web, mobile, backend, chat-tester]
tags: [journal, cleanup, tooling, docs-drift]
summary: "Repo-wide cleanup of 2026-12-17: what the scanners flagged that is in use, two unrelated problems found on the way (mobile typed routes are stale, the docs name Expo SDK 57 while 58 is installed), and a web build failure that was this session's own doing."
failed:
  - "Tried reporting that `npm run build` in web/ was broken; wrong: the first build ran in a shell with no network, next/font/google could not download the fonts, and Turbopack kept that failure in web/.next, so every later build failed until the folder was deleted. Clear web/.next and rebuild with network before calling the web build broken."
---

# Repo cleanup, 2026-12-17

2026-12-17. Adds to [[knip-false-positives]].

## Flagged and in use

- **Backend, by name matching:** route handlers, Pydantic validators, enum members used by value
  (`LibrarySection`, `SupportStyle`), the LangChain callback `on_llm_new_token`, and reply-schema fields the
  model fills and code never reads (`Safety.why`, `Question.answer_changes`, `Understood.*`, `Person.*`,
  `Event.*`). The last group is kept by decision: they are shown in the trace.
- **Backend, comments naming `threads.pending_follow_up` and `admin.<table>`:** these are table and column
  names, not Python attributes.
- **PORT-STATUS test names that look missing** are often only wrapped across two lines. Join the lines before
  checking.
- **knip in `mobile/`:** about 140 "unused exports" are barrel re-exports of components and prop types that are
  imported directly from their own file. `babel-preset-expo` is used by Expo with no config file.

## What was dead

- Backend: `taps.typed_label`, `Call.model`, `Registry.__len__`, an unread parameter of `_pause_writes`, a test
  fixture for the retired body route. Names used only by a test hid behind a live name until each name was
  resolved to its own module.
- Mobile: `CrisisButton`, the `radii` token, `withLength` and `formatLength` with three dictionary keys.
- Tracked by mistake: `chat-tester/supabase/.temp/` (the Supabase CLI's link state).

## Unrelated problems found, not fixed

- **`npx tsc --noEmit` in `mobile/` reports three errors** in `src/components/chat/drawer-links.tsx`: `/faq`,
  `/privacy` and `/feedback` are not in `.expo/types/router.d.ts`, which was generated on 2026-12-12 before those
  routes existed. The routes are there; the generated file is stale.
- **`CLAUDE.md` and `.claude/MOBILE.md` name Expo SDK 57 and React Native 0.86**; `mobile/node_modules` holds
  Expo 58.1.1 and React Native 0.88.1, and `CLAUDE.md` pins the Context7 docs ID to v57.
- **`.claude/BACKEND.md` says there is no CI and no `.github/`**; `.github/workflows/backend-unit.yml` exists. It
  also lists `mani/background.py`, which does not.

## The web build was not broken

I reported that `npm run build` in `web/` failed with Turbopack errors on `next/font/google` ("next/font/google
queries have exactly one entry"), with and without the cleanup. The repo was fine. The first build ran in a
shell with no network, so the fonts could not be downloaded, and Turbopack kept that failed lookup in
`web/.next`. Every later build reused it and failed the same way, with network allowed and with the cleanup
stashed. Checked in order: a clean `.next` with no network fails; the same `.next` with network still fails;
`rm -rf .next` with network compiles and prerenders all 13 pages.

Two things to carry forward:

- A web build needs network for the Google fonts, and a failed one poisons `web/.next`. Delete the folder before
  the next build.
- `npx tsc --noEmit` in `web/` reports `PageProps` and `LayoutProps` as missing until `npx next typegen`, a dev
  server or a build has generated `.next/types`.
