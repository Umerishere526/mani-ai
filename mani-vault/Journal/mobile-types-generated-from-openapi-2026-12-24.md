---
type: journal
date: 2026-12-24
tags: [journal, mobile, api-contract, ci, safety, lessons]
summary: "Mobile's wire types are generated from the backend's OpenAPI schema and gated in CI; the first run showed mobile still reading `paused_for`, which the backend replaced with `safety_lead` on 2026-12-04."
failed:
  - "Tried installing openapi-typescript 7.13.0 as a mobile dev dependency; npm refused (ERESOLVE) because it peers on typescript ^5 and mobile is on ~6.0.3. It runs through a pinned `npx` instead, with its own TypeScript."
  - "Tried proving the schema script needs no settings by running it with an empty environment from another folder; it passed because Settings reads backend/.env by path, and the first CI run failed on three missing settings. The workflow gives placeholders. To test 'no settings', move .env aside."
  - "Tried passing the schema to openapi-typescript as `/dev/stdin`; it failed to read the path. Pipe into it with no input argument and `-o`."
---

2026-12-24

**What was built.** `backend/scripts/openapi_schema.py` prints the schema (it connects to nothing, but the app's settings must load).
`npm run types:api` in `mobile/` pipes it into `openapi-typescript@7.13.0` and writes `mobile/src/types/backend.d.ts`.
`mobile/src/types/api.ts` and `chat-api.ts` keep their exported names and are now aliases of the generated schemas, so
no import changed. `.github/workflows/mobile-api-types.yml` regenerates, fails on a diff, then runs `tsc --noEmit`.
`web/` was left out by muhammad's choice.

**What it found on the first run.**

- Mobile read `paused_for` and `chat_paused_for` to decide which help line leads the crisis screen
  (`mobile/src/lib/chat/pause.ts`). The backend stopped sending them on 2026-12-04 (commit 7df50b90) and sends
  `safety_lead` / `chat_paused_lead` ("911" or "988") and `safety_screen`. Since then the mobile crisis screen has led
  with 988 in every case. Mobile's own test passed because its fixture carried the field the backend no longer sends.
- `pause.ts` declares its own loose `PauseStamps` interface, every field optional, so the type check alone would not
  have flagged it; only the test's `Partial<TurnOut>` did. A loose interface declared beside a wire type hides drift.
- Response fields with a default are optional in the schema (`subtitle?: string | null`), where the hand-written
  types said required. Call sites take `?? null`.

**The stray `judge` prompt row.** `content/prompts/judge.md` existed on main for one day (ece3790c, 2026-12-08, removed
by 3e40d9d1 on 2026-12-09). The seed switches off only the prompts named in `RETIRED_PROMPTS`, and `judge` was not
named, so the row stayed active wherever the seed ran on those two days. It is named now.

**The fix (muhammad, 2026-12-24).** Mobile reads `safety_lead` / `chat_paused_lead`. When it is "911" the emergency
block comes first under "Call 911 now."; otherwise 988 leads and the 911 block keeps "If you are in immediate danger,
call 911." Mobile no longer tells an overdose from another emergency, because the backend sends only the number.

**The screen follows `safety_screen` (2026-12-24).** Mobile opened the screen by its own rule (a pause, or the first
reply of a thread with `crisis_detected`) and took the lead from the pause only. A danger from outside the person
(`crisis_until_resolved`: medical, from_someone, to_someone, physical) restricts with no fixed period, so its reply has
`safety_screen: "support"`, `safety_lead: "911"` and no pause stamps, and mobile led it with 988. Mobile now opens when
`safety_screen` is set or a pause is carried, and leads with the `safety_lead` of the reply or pause that opened it.
Checked in the app's web build with Playwright, the reply stubbed to each of four shapes; not on an iOS or Android
simulator (no native project in the repo, and no tool installed to drive one). The web build needs the backend started
with `CORS_ORIGINS` naming its port.

**On the iPhone simulator (2026-12-24).** Ran in Expo Go on an iPhone 17 Pro simulator, driven with Maestro, against
the local backend and the real model. A medical emergency opened the screen under "Call 911 now." with no pause; a
suicide plan sent afterwards in another conversation paused chat and also led with 911, because the backend sent her
words for someone returning in danger. "Text 988" opened Messages; "Call 911" does nothing on a simulator, which cannot
call. A reply that leads with 988 was seen only in the web build with a stubbed reply. Driving notes: turn off the
simulator's hardware keyboard or Maestro's typing drops characters; Expo Go's floating gear sits on top of the
"New conversation" icon, so start a chat from the side menu; the style buttons have no accessible name and are tapped
by position.
