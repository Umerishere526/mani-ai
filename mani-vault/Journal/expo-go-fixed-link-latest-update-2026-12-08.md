---
summary: Share Expo Go previews through the fixed channel link (runtime-version 1.0.0, channel preview), not per-update group links, so the QR never changes
failed:
  - "Tried sharing exp://u.expo.dev/<project>/group/<id> links; failed because each points at one update forever, so every publish needed a new QR and testers kept opening stale builds"
---

2026-12-08

Every `eas update` to the `preview` branch makes a new update group. A group link
(`exp://u.expo.dev/f44e15bc-a664-4a0d-9bff-2f4220d050b4/group/<id>`) always opens that one update, so it goes stale
on the next publish.

The fixed link that always serves the newest update on the `preview` channel:

`exp://u.expo.dev/f44e15bc-a664-4a0d-9bff-2f4220d050b4?runtime-version=1.0.0&channel-name=preview`

The `runtime-version=1.0.0` part is required. Asked with Expo Go's own runtime (`exposdk:58.0.0`) the server returns
an old update that was published under that runtime, not the latest. Checked against the update server with curl:
with `runtime-version=1.0.0` it returned the newest group (`0df5d37a…`, app name "mani™").

mobile/app.json sets `runtimeVersion` by the `appVersion` policy, so the runtime is the app's `version` (1.0.0). Bumping
that version changes the runtime, and the link's `runtime-version` must change with it.

QR: `~/Downloads/MANI Expo Go QR - always latest.png`. Expo Go may keep showing the last loaded version until it is
swiped closed and reopened.
