---
summary: A restriction and its alert now outlive the conversation they began in, and the extra copy of model calls is kept per account (test review) in place of the AI_DEBUG_MODE switch; what got in the way locally
failed:
  - Tried `supabase migration up` for the new migration; refused with MigrationMissingLocalError because the local history holds 20261130190242, which is in no migration file on this branch, and its newest entry was 20261215150000. Applied the file by hand in one transaction and added its row to supabase_migrations.schema_migrations; did not repair the history.
  - Tried checking scripts/grant_test_review.py on a `scripts/load_users.py` user; GoTrue answered 404, because those users are rows inserted into auth.users and GoTrue does not find them. Create the account through the Auth Admin API (POST /auth/v1/admin/users) to test anything that goes through GoTrue.
---

2026-12-21

Asked for by Manasa in her reply about the Privacy Policy, and by muhammad the same day.

- `public.chat_pauses.thread_id` and `admin.crisis_events.thread_id` are nullable and `on delete set null` (migration 20261221180000). A restriction was always found by the person (`pauses.active`), so nothing in the code read its conversation; only the storage tied them. `supabase_auth_admin` gets UPDATE on both columns and an update policy on `chat_pauses`, for the reason migration 005 gives, and the account-lifecycle test deletes a paused account with an alert through real GoTrue.
- Open with Manasa: whether an alert whose conversation is gone should go once it is resolved. Today it stays until the account is deleted.
- Test review: `app_metadata.test_review` on the account, read as `Claims.under_test_review`, set by `scripts/grant_test_review.py`. It decides the three things `AI_DEBUG_MODE` decided: `admin.llm_call_contents` (through `client.complete(keep_contents=…)`), the notes, question fields, record and raw reply kept with the turn, and `understanding` and `trace` on `TurnOut`. The setting is removed. Work the schedule runs has no token, so `waiting_follow_ups` and `due_for_summary` read the mark from `auth.users.raw_app_meta_data`.
- After deploying, nobody is under test review until their account is marked on the hosted project, and the mark reaches a token at its next refresh. The chat-tester's "What Mani knows" and trace are empty for an unmarked account.
- An admin still opens every conversation (muhammad, 2026-12-21: keep it as it is). The trace of decisions, which holds no words, is still stored for every account.
- Not done: [[azure-fallback-blocks-suicide-messages-2026-12-21]] waits on muhammad's choice.
