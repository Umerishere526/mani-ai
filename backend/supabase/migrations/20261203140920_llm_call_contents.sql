-- ABOUTME: Keeps what each model call was sent and what it answered, so a review can read the exact prompt behind a
-- ABOUTME: reply. Written only with AI_DEBUG_MODE on, and gone 14 days later or with the conversation.

-- The Supportive work chat (2026-12-03): the model judged the framework unfit while its own notes held the belief,
-- and nothing stored said what it had been told on that turn. `request` is the messages as sent with the call's
-- settings, and `reply` the model's structured answer; both carry the person's words, which is why they sit apart
-- from admin.llm_calls: a cost row outlives its conversation (thread_id is set null there), and these must not.
create table admin.llm_call_contents (
  llm_call_id  uuid primary key references admin.llm_calls (id) on delete cascade,
  thread_id    uuid not null references public.threads (id) on delete cascade,
  request      jsonb not null,
  reply        jsonb,
  expires_at   timestamptz not null
);

create index idx_llm_call_contents_thread on admin.llm_call_contents (thread_id);
create index idx_llm_call_contents_expires on admin.llm_call_contents (expires_at);

-- The admin schema's default (migration 001): nothing for anon or authenticated, everything for service_role.
revoke all on admin.llm_call_contents from anon, authenticated;
grant all on admin.llm_call_contents to service_role;

-- Lets Supabase Auth complete the cascades above when it deletes a user (migration 005 explains why).
grant delete on admin.llm_call_contents to supabase_auth_admin;
