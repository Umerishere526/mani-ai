---
summary: An admin opens a conversation only for test review, a safety alert or a noted support request; resolved safety records can expire; document acceptance is recorded per version
failed:
  - "Tried adding a public GET /v1/documents without touching the guard; test_no_versioned_endpoint_answers_without_a_token failed, because every /v1 route was required to refuse a missing token. The route is now named in OPEN_TO_ANYONE in tests/unit/test_endpoint_auth.py; add nothing there that returns a person's data."
---

2026-12-21

Manasa's email of 2026-12-21 (the fourth that day) asked for three things. muhammad said to start on them; the choices marked "mine" below were not confirmed by him or her.

**Admin access.** She wants no routine reading of investor or public conversations, enforced in the backend. This replaces muhammad's instruction of the same morning to leave admins reading everything.

- `admin_threads.read_transcript` takes a `ReadPurpose` and raises `NotOpen` unless it holds: the account is marked for test review ([[restriction-outlives-conversation-and-test-review-per-account-2026-12-21]]), the conversation has a safety alert, or it is a support request with a note. Purpose and note go into `admin.thread_reads`.
- A support request cannot be checked against data: the note is the record, not proof (mine; a real in-app consent is the proper version).
- An alert opens the conversation whether or not it is resolved (mine).
- The list hides a title unless the conversation is open for a purpose: a title is taken from their words.
- Anyone with the database password is outside all of this. She has not been given those names.

**Retention.** `SAFETY_RECORD_RETENTION_DAYS`, default 0 = keep. Past it, `catch_up.expired_safety_records` removes an alert resolved that long ago whose restriction also ended that long ago, then ended restrictions no alert refers to (never one still owed its reassessment). The number is hers; 90 was offered. `threads.crisis_detected` and `crisis_at` stay on the conversation.

**Acceptance.** `public.document_acceptances`, one row per person, document and version, never updated. Versions and addresses are settings (`TERMS_VERSION`, `TERMS_URL`, `PRIVACY_VERSION`, `PRIVACY_URL`); an empty version means not published and nothing is asked. The app stores the versions in force when I Accept is pressed and posts them once the account exists.

- Not built: the screen that asks an existing account to accept a changed version. The backend already answers who is pending (`GET /v1/account/acceptances`).
- If the documents have not loaded when I Accept is pressed, nothing is recorded for that person.

Tooling: `supabase migration up` still refuses locally, so both migrations were applied by hand with their history rows, as before.
