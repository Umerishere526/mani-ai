---
summary: A route file the root guard does not name is open to a signed-out person; two Library screens were left out, so after Log Out "Sign up" showed the exercise player. Fixed 2026-12-21, held by root-stack.test.ts
failed:
  - "Tried blaming goToAccount in mobile/src/app/sign-in.tsx (router.back() when canGoBack()) from reading the code; logging the root navigation state showed the stack after log out was [exercises/[category], exercises/player/[id], sign-in], because those two routes were not named in the guard. Log the navigation state before naming a navigation cause."
---

2026-12-21

Found while testing the app end to end in the iPhone 17 Pro simulator (Expo Go, local backend).

**Symptom.** Signed in, open Library, a topic, an exercise (the player). Go to Home, menu, Log Out. Welcome back shows.
Tap "Sign up": the exercise player appears, tab bar and all, while signed out. From a cold start "Sign up" was fine.

**Cause.** `mobile/src/components/navigation/root-stack.tsx` guards screens with `Stack.Protected`, and only the
screens named inside a group are guarded. `src/app/exercises/` has no `_layout.tsx`, so its three files are three
screens of the root stack: `exercises` (the index), `exercises/[category]` and `exercises/player/[id]`. The guard named
only `exercises`. On log out expo-router removed the guarded screens and left the other two in the stack beneath
Welcome back, where `router.back()` reached them. They were also reachable signed out by a link.

**Fix.** The two screens are named in the signed-in group. `root-stack.test.ts` compares the guard's screen names with
the route files under `src/app/`, so a route added without a guard fails the test.

**Verified.** Same steps in the simulator after the fix: "Sign up" opens onboarding's first screen. Not checked on
Android.

**For later.** A `_layout.tsx` in `src/app/exercises/` would make the folder one screen of the root stack and remove
this class of mistake for that folder; not done, the test covers it.

Testing notes from the same run: `CI=1 npx expo start` turns reloads off, so an edit needs the app reopened; AppleScript
keystrokes into the simulator drop the end of a long string, so type an email in two parts.

Related: [[admin-access-by-purpose-retention-and-acceptance-2026-12-21]] (the session it was found in).
