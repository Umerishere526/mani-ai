-- ABOUTME: Adds public.document_acceptances: which version of the Terms & Conditions and of the Privacy Policy a
-- ABOUTME: person accepted and when, one row for each document and version, kept as a record.

-- Each document is accepted and recorded on its own, and an earlier version's row stays when a later one is
-- accepted, so what a person agreed to at any time can be shown (Manasa, 2026-12-21).
create table public.document_acceptances (
  id          uuid primary key default gen_random_uuid(),
  user_id     uuid not null references auth.users (id) on delete cascade,
  document    text not null check (document in ('terms', 'privacy')),
  version     text not null check (char_length(version) between 1 and 40),
  accepted_at timestamptz not null default now(),
  unique (user_id, document, version)
);

alter table public.document_acceptances enable row level security;

create policy document_acceptances_select on public.document_acceptances for select
  using ((select auth.uid()) = user_id);
create policy document_acceptances_insert on public.document_acceptances for insert
  with check ((select auth.uid()) = user_id);

-- The backend's alone, and never changed or removed by it: it is a record. A person's own token could
-- otherwise write an acceptance of a version that was never shown.
grant select, insert on public.document_acceptances to mani_service;

-- Account deletion runs as supabase_auth_admin, which RLS applies to (migration 005).
grant delete on public.document_acceptances to supabase_auth_admin;
create policy auth_admin_cascade_delete on public.document_acceptances
  for delete to supabase_auth_admin using (true);
