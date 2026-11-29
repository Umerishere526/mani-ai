-- ABOUTME: A tester's 👍 or 👎 on one of Mani's replies, with an optional note, one per person per reply, so a bad reply
-- ABOUTME: can be found and turned into an eval case. Read by its owner and by admins; written only by the backend.

create table public.reply_feedback (
  user_id     uuid not null references auth.users (id) on delete cascade,
  -- An edit or a rewind removes the reply, and its rating with it.
  message_id  uuid not null references public.messages (id) on delete cascade,
  rating      text not null,
  reason      text,
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now(),
  primary key (user_id, message_id),
  constraint reply_feedback_rating check (rating in ('up', 'down')),
  -- The API cleans and bounds the note first; this is the backstop. An empty note is stored as null.
  constraint reply_feedback_reason_length check (reason is null or char_length(reason) between 1 and 1000)
);

-- The primary key covers user_id; the message side of the foreign key needs its own.
create index idx_reply_feedback_message on public.reply_feedback (message_id);

alter table public.reply_feedback enable row level security;

create policy reply_feedback_select on public.reply_feedback for select
  using ((select auth.uid()) = user_id);
create policy reply_feedback_insert on public.reply_feedback for insert
  with check ((select auth.uid()) = user_id);
create policy reply_feedback_update on public.reply_feedback for update
  using ((select auth.uid()) = user_id)
  with check ((select auth.uid()) = user_id);
create policy reply_feedback_delete on public.reply_feedback for delete
  using ((select auth.uid()) = user_id);

-- The person reads their own ratings; writes go through the backend, which cleans and bounds the note and refuses a
-- message that is not one of Mani's replies in their own conversation, so they belong to mani_service alone.
grant select on public.reply_feedback to authenticated;
grant insert, update, delete on public.reply_feedback to mani_service;

-- Lets Supabase Auth complete the cascade when it deletes a user (migration 005 explains why).
grant delete on public.reply_feedback to supabase_auth_admin;
create policy auth_admin_cascade_delete on public.reply_feedback
  for delete to supabase_auth_admin using (true);
