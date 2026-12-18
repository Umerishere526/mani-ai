# Release checklist: chore/repo-cleanup-and-sdk-58-docs (2026-12-17)

For muhammad, who runs every step on hosted. Nothing here has been run against hosted. It covers only what this
branch changed: if hosted was already behind `main` before the branch was cut, that work comes first.

The branch holds the repo cleanup and the fixes for the security audit of 2026-12-17 (findings 1 to 36).

## Order of the release

The order matters in both directions. The new backend reads a table and a column that exist only after two of the
migrations, and the drop migration removes tables and columns the code now on hosted still reads.

### 1. Before the backend deploys: the database

Run these five migrations in this order. Each is safe while the code now on hosted is live.

| Migration | What it does | Data it changes |
| --- | --- | --- |
| `20261217190000_paid_attempts.sql` | Adds `public.paid_attempts`, which the message and voice limits count | None |
| `20261217200000_thread_reads_outlive_the_admin.sql` | The log of transcript reads keeps the admin's email and outlives the admin's account | Fills `admin_email` on existing rows |
| `20261217210000_thread_title_limit.sql` | A thread title is at most 100 characters | Shortens any longer title to its first 100 characters |
| `20261217220000_profile_age_bracket_known.sql` | A profile's age is one of the seven ages onboarding offers | Clears any other value |
| `20261218172615_threads_updated_by_the_backend_alone.sql` | A person's own token updates no column of a thread; the backend's role gets the three it writes | None |

- The new backend fails without the first two.
- **Do not run `supabase db push` at this step.** It applies every migration hosted lacks, and that includes
  `20261217185300_drop_unused_tables_and_columns.sql`, which must wait for step 4. Run the five files one at a time
  (the SQL editor or `psql`), then record them in the migration history, for example with
  `supabase migration repair --status applied <timestamp>` for each. Check that command against the CLI's help before
  using it.
- Before the last two, count what they would change, so nothing is altered unseen:

  ```sql
  select count(*) from public.threads where char_length(title) > 100;
  select age_bracket, count(*) from public.profiles
   where age_bracket not in ('under18', '18-24', '25-34', '35-44', '45-54', '55-64', '65+')
   group by 1;
  ```

### 2. Before the web admin deploys: Supabase Auth and Vercel

1. In Supabase, create a secret key (it starts with `sb_secret_`).
2. In Supabase, turn on **Enable IP address forwarding** under Authentication > Rate Limits. Without it every visitor
   to the admin portal shares the web server's one sign-in limit, as before.
3. On the web admin's Vercel project, add `SUPABASE_SECRET_KEY` with that key. Without it admin sign-in fails with the
   "unavailable" message.
4. In Supabase Auth, check that **Confirm email** is on. `scripts/grant_admin.py` refuses an account whose email is
   not confirmed, and with confirmation off every account counts as confirmed.

### 3. Deploy

Deploy the backend and the web admin.

### 4. After the deploy

1. Run `20261217185300_drop_unused_tables_and_columns.sql` (`supabase db push` now applies only this one, if the five
   from step 1 were recorded in the history).
2. Run `scripts/seed.py` against hosted. The `mani` prompt gained the seek-medical-care line (R553), and prompts live
   in the database.
3. Do not run `scripts/seed_exercises.py`. Nothing in the library changed, and it would replace production's audio.
4. Remove `SUPABASE_ANON_KEY` from the web admin's Vercel project. The web admin no longer reads it.

### 5. Checks once it is live

- Sign in to the web admin. This shows the secret key works, and that the backend's database role can read
  `auth.sessions` and `auth.users`, which the admin check now reads on every request.
- In Supabase's Auth logs, that sign-in shows your own address, not Vercel's.
- Open one transcript as an admin: the read is logged, and the transcript opens only if it was.
- Send one chat message and one voice recording: the new count of paid requests does not block ordinary use.
- Sign out of the web admin and of the chat-tester, then try the old session: it is refused.

## Mobile

There is no standalone build yet (`eas build:list` is empty): the app is used in Expo Go, through the link pinned to
runtime version `1.0.0`. Expo Go has `expo-secure-store` inside it, so this branch reaches that link as an ordinary
update, and `version` in `mobile/app.json` stays `1.0.0` so the link goes on receiving updates. Android backup is a
build setting and does nothing in Expo Go. None of the mobile changes on this branch has run on a device.

**Before the first standalone build, raise `version` in `mobile/app.json`.** `runtimeVersion` follows it, and a
build keeps only the native modules it was made with: an update that needs a module a build lacks fails as the app
starts, so each build that adds one needs its own runtime version.

**Before the first standalone build, remove `FIRST_ACCOUNT` from `mobile/src/lib/onboarding/answers-owner.ts`** and
what reads it (`withOwner`, the `update({})` in `onboarding-provider.tsx`). It gives onboarding answers stored with no
owner to the first account that signs in, which on a shared device can be another person's (the audit of 2026-12-18,
F-94f670d417). Only devices that ran the earlier code in Expo Go hold such answers; a standalone build never does.

Check in Expo Go after the update:

- Sign in, close the app and reopen it: still signed in.
- Take the update while signed in: still signed in (the session moves to the protected store), and Favorites,
  Recently Used and where each exercise was left are still there.
- Take the update part-way through sign-up (answers given, email not yet confirmed), then sign in: the answers
  reach the profile and onboarding is not asked again.
- On iPhone, delete the app and reinstall it: signed out.
- A link in a reply opens only when it is an `https://` link, and a labelled link shows its address in brackets
  after the label, with only the address tappable. Check how a long address reads in the chat bubble.
- Sign in as a second account on the same device: the first account's favourites, recent exercises, exercise
  positions and conversation list are not shown.

## Chat-tester

- If `CHAT_TESTER_SESSION_DIR` points at a mounted volume, the directory must belong to the user the tester runs as.
  Otherwise nothing is stored there and people sign in again after every reload.

## Not part of this release

- Two-step sign-in for admins, the only real defence against patient guessing of a weak admin password.
- The audit's variant search, second cross-unit round, history lens and dependency-parser step were not run.
