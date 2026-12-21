-- ABOUTME: Keeps a chat restriction and its safety alert when the conversation they began in is deleted, with the link
-- ABOUTME: to that conversation cleared, so having one conversation deleted never ends a restriction.

-- A restriction holds all of a person's conversations and is found by the person (mani/db/pauses.py); it was only
-- stored with the conversation it began in, and went with it. A person may ask for one conversation to be deleted
-- (Manasa, 2026-12-21), and that must not lift a restriction or leave it running with no record of why. Both rows
-- still go with the person's account.
alter table public.chat_pauses
  alter column thread_id drop not null,
  drop constraint chat_pauses_thread_id_fkey,
  add constraint chat_pauses_thread_id_fkey
    foreign key (thread_id) references public.threads (id) on delete set null;

alter table admin.crisis_events
  alter column thread_id drop not null,
  drop constraint crisis_events_thread_id_fkey,
  add constraint crisis_events_thread_id_fkey
    foreign key (thread_id) references public.threads (id) on delete set null;

-- Lets Supabase Auth clear the links when it deletes a person and their conversations go before these rows do
-- (migration 005 explains why it needs the grant, and the policy where RLS is on).
grant update (thread_id) on public.chat_pauses to supabase_auth_admin;
create policy auth_admin_cascade_update on public.chat_pauses
  for update to supabase_auth_admin using (true) with check (true);
grant update (thread_id) on admin.crisis_events to supabase_auth_admin;
