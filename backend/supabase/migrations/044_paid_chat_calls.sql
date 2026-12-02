-- ABOUTME: How many paid chat calls the caller has made since a moment, for the per-minute and per-day limits. Read
-- ABOUTME: from the call log, which an edit cannot take back the way it takes back the message it replaces.

-- The limits counted the person's messages, and an edit deletes the exchange it replaces before the count, so editing
-- one message over and over bought unlimited paid replies. The call log keeps every call. A call whose reply did not
-- parse was billed too; a timeout or a provider error was not.
-- security definer because admin.llm_calls is the backend's log and mani_service holds no grant on it; the caller is
-- auth.uid(), never an argument, so it counts only the caller's own calls.
create function public.paid_chat_calls_since(since timestamptz)
returns integer
language sql
stable
security definer
set search_path = ''
as $$
  select count(*)::integer from admin.llm_calls
  where user_id = (select auth.uid()) and purpose = 'chat' and outcome in ('ok', 'schema_invalid')
    and created_at >= since;
$$;

revoke all on function public.paid_chat_calls_since(timestamptz) from public, anon, authenticated, service_role;
grant execute on function public.paid_chat_calls_since(timestamptz) to mani_service;
