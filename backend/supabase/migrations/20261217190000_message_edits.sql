-- ABOUTME: Adds public.message_edits, one row for each time a person edits their last message: whose and when, no text.
-- ABOUTME: An edit replaces the message it changes, so the message limits count these rows beside the messages.

create table public.message_edits (
  id        uuid primary key default gen_random_uuid(),
  user_id   uuid not null references auth.users (id) on delete cascade,
  edited_at timestamptz not null default now()
);

create index idx_message_edits_user on public.message_edits (user_id, edited_at desc);

alter table public.message_edits enable row level security;

create policy message_edits_select on public.message_edits for select
  using ((select auth.uid()) = user_id);
create policy message_edits_insert on public.message_edits for insert
  with check ((select auth.uid()) = user_id);
create policy message_edits_delete on public.message_edits for delete
  using ((select auth.uid()) = user_id);

-- The backend's alone: a person who could delete their own rows could clear their own count.
grant select, insert, delete on public.message_edits to mani_service;

-- Account deletion runs as supabase_auth_admin, which RLS applies to (migration 005).
grant delete on public.message_edits to supabase_auth_admin;
create policy auth_admin_cascade_delete on public.message_edits
  for delete to supabase_auth_admin using (true);
