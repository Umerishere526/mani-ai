-- ABOUTME: The profile keeps two onboarding answers: how the person felt when they joined and whether they come to
-- ABOUTME: MANI on their own or through an employer. Onboarding records only; neither reaches the system prompt.

alter table public.profiles
  add column feeling text,
  add column membership_access text,
  add constraint profiles_feeling_known
    check (feeling is null
           or feeling in ('calm', 'hopeful', 'stressed', 'worried', 'overwhelmed', 'frustrated', 'drained', 'unsure')),
  add constraint profiles_membership_access_known
    check (membership_access is null or membership_access in ('individual', 'employer'));

-- The person edits their own answers, as they do the other onboarding fields; user_id stays excluded.
grant update (feeling, membership_access) on public.profiles to authenticated;
