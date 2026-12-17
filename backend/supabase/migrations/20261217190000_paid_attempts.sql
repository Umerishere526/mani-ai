-- ABOUTME: Adds public.paid_attempts, one row for each paid request a person makes: a reply asked of the model, or a
-- ABOUTME: recording transcribed. Whose, which kind and when, no text. The per-minute and per-day limits count them.

-- A row is written before the provider is asked, so the count holds whatever becomes of the request: a message
-- edited or retried replaces the one before it, a reply can be thrown away at the write, and a transcription
-- stores nothing at all.
create table public.paid_attempts (
  id           uuid primary key default gen_random_uuid(),
  user_id      uuid not null references auth.users (id) on delete cascade,
  kind         text not null check (kind in ('chat', 'transcription')),
  attempted_at timestamptz not null default now()
);

create index idx_paid_attempts_user on public.paid_attempts (user_id, kind, attempted_at desc);

alter table public.paid_attempts enable row level security;

create policy paid_attempts_select on public.paid_attempts for select
  using ((select auth.uid()) = user_id);
create policy paid_attempts_insert on public.paid_attempts for insert
  with check ((select auth.uid()) = user_id);
create policy paid_attempts_delete on public.paid_attempts for delete
  using ((select auth.uid()) = user_id);

-- The backend's alone: a person who could delete their own rows could clear their own count.
grant select, insert, delete on public.paid_attempts to mani_service;

-- Account deletion runs as supabase_auth_admin, which RLS applies to (migration 005).
grant delete on public.paid_attempts to supabase_auth_admin;
create policy auth_admin_cascade_delete on public.paid_attempts
  for delete to supabase_auth_admin using (true);
