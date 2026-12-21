-- ABOUTME: Asserts the privilege model itself, so a later migration cannot quietly widen it.
-- ABOUTME: Uses has_*_privilege, which accounts for inheritance and PUBLIC grants.

\set ON_ERROR_STOP on

-- ---------------------------------------------------------------------------
-- Helper: one assertion, one message
-- ---------------------------------------------------------------------------

create or replace function pg_temp.want(claim text, actual boolean, expected boolean)
returns void
language plpgsql
as $$
begin
  if actual is distinct from expected then
    raise exception 'FAIL: % - expected %, got %', claim, expected, actual;
  end if;
  raise notice 'PASS: %', claim;
end;
$$;

-- Assertions are raised as notices on stderr; the function's own empty result rows
-- are not interesting, so send query output to nowhere.
\o /dev/null

-- ---------------------------------------------------------------------------
-- anon holds nothing at all in public
-- ---------------------------------------------------------------------------

do $$
declare
  t text;
  p text;
begin
  foreach t in array array['threads', 'messages', 'thread_summaries',
                           'thread_technique_state', 'exercise_feedback', 'chat_pauses',
                           'paid_attempts']
  loop
    foreach p in array array['SELECT', 'INSERT', 'UPDATE', 'DELETE']
    loop
      if has_table_privilege('anon', 'public.' || t, p) then
        raise exception 'FAIL: anon holds % on public.%', p, t;
      end if;
    end loop;
  end loop;
  raise notice 'PASS: anon holds no privilege on any user table';
end
$$;

-- ---------------------------------------------------------------------------
-- authenticated holds exactly what the application needs, and nothing more
-- ---------------------------------------------------------------------------

select pg_temp.want('a signed-in user can read their threads',
  has_column_privilege('authenticated', 'public.threads', 'id', 'SELECT')
  and has_column_privilege('authenticated', 'public.threads', 'title', 'SELECT')
  and has_column_privilege('authenticated', 'public.threads', 'last_message_at', 'SELECT'), true);

-- A thread is started by the backend (migration 031): a user's own token writing one could set every column
-- the backend later reads back as its own state.
select pg_temp.want('a user cannot start a thread directly',
  has_table_privilege('authenticated', 'public.threads', 'INSERT'), false);

select pg_temp.want('a user cannot delete a thread outright',
  has_table_privilege('authenticated', 'public.threads', 'DELETE'), false);

do $$
declare
  c text;
begin
  foreach c in array array['understanding', 'rewind_snapshot', 'pending_follow_up', 'safety', 'message_count']
  loop
    if has_column_privilege('authenticated', 'public.threads', c, 'INSERT') then
      raise exception 'FAIL: a user can insert threads.%', c;
    end if;
  end loop;
  raise notice 'PASS: a user cannot insert any of the state the backend reads back';
end
$$;

-- pending_follow_up holds the reading's whole call, system prompt included; understanding and rewind_snapshot are
-- Mani's working record. The API hands them out only in debug mode, so the Data API must not hand them out at all.
do $$
declare
  c text;
begin
  foreach c in array array['understanding', 'rewind_snapshot', 'pending_follow_up', 'vague_streak']
  loop
    if has_column_privilege('authenticated', 'public.threads', c, 'SELECT') then
      raise exception 'FAIL: a user can read threads.% with their own token', c;
    end if;
    if not has_column_privilege('mani_service', 'public.threads', c, 'SELECT') then
      raise exception 'FAIL: the backend cannot read threads.%', c;
    end if;
  end loop;
  raise notice 'PASS: the state the backend reads back is readable by the backend alone';
end
$$;

select pg_temp.want('a user still reads their own thread''s title and state flags',
  has_column_privilege('authenticated', 'public.threads', 'title', 'SELECT')
  and has_column_privilege('authenticated', 'public.threads', 'crisis_detected', 'SELECT')
  and has_column_privilege('authenticated', 'public.threads', 'safety', 'SELECT'), true);

-- Deleting an account is GoTrue deleting from auth.users as supabase_auth_admin, and the cascade reaches every table
-- in `public`: without USAGE on the schema it fails and the account cannot be deleted.
select pg_temp.want('Supabase Auth can reach the tables an account deletion cascades into',
  has_schema_privilege('supabase_auth_admin', 'public', 'USAGE'), true);

select pg_temp.want('nobody gets the public schema by default',
  has_schema_privilege('public', 'public', 'USAGE'), false);

-- A new Supabase project grants the API roles everything on what `postgres` creates in `public`; 000 turns that off,
-- so a project built from the migrations alone holds exactly the grants they make.
select pg_temp.want('nothing created in public is granted to the API roles by default',
  exists (select 1 from pg_default_acl d join pg_namespace n on n.oid = d.defaclnamespace
           where n.nspname = 'public' and pg_get_userbyid(d.defaclrole) = 'postgres'
             and d.defaclacl::text ~ '(anon|authenticated|service_role)='), false);

select pg_temp.want('the backend starts threads',
  has_table_privilege('mani_service', 'public.threads', 'INSERT'), true);

select pg_temp.want('the backend never deletes a thread outright',
  has_table_privilege('mani_service', 'public.threads', 'DELETE'), false);

select pg_temp.want('a signed-in user can read their messages',
  has_table_privilege('authenticated', 'public.messages', 'SELECT'), true);

-- The whole reason create_message_pair exists: a direct insert grant would let a user
-- write a convincing reply from Mani into their own thread and feed it back to the model.
select pg_temp.want('a user cannot insert messages directly',
  has_table_privilege('authenticated', 'public.messages', 'INSERT'), false);

select pg_temp.want('a user cannot edit a message after the fact',
  has_table_privilege('authenticated', 'public.messages', 'UPDATE'), false);

-- A library rating goes through the backend, which cleans and bounds the reason and refuses an inactive exercise.
select pg_temp.want('a user can read their library ratings',
  has_table_privilege('authenticated', 'public.exercise_feedback', 'SELECT'), true);
select pg_temp.want('a user cannot write a library rating directly',
  has_table_privilege('authenticated', 'public.exercise_feedback', 'INSERT')
  or has_table_privilege('authenticated', 'public.exercise_feedback', 'UPDATE')
  or has_table_privilege('authenticated', 'public.exercise_feedback', 'DELETE'), false);
select pg_temp.want('the backend can set and clear a library rating',
  has_table_privilege('mani_service', 'public.exercise_feedback', 'INSERT')
  and has_table_privilege('mani_service', 'public.exercise_feedback', 'UPDATE')
  and has_table_privilege('mani_service', 'public.exercise_feedback', 'DELETE'), true);

-- ---------------------------------------------------------------------------
-- The threads UPDATE grant is column-scoped
-- ---------------------------------------------------------------------------

-- A person's own token reaches the Data API, so it writes no column of a thread: one who could set deleted_at could
-- hide a conversation from review, and last_message_at orders the work done after a reply. The backend writes the
-- three it changes; last_message_at is the trigger's.
do $$
declare
  c text;
begin
  for c in select attname from pg_attribute
            where attrelid = 'public.threads'::regclass and attnum > 0 and not attisdropped
  loop
    if has_column_privilege('authenticated', 'public.threads', c, 'UPDATE') then
      raise exception 'FAIL: a user can update threads.% with their own token', c;
    end if;
  end loop;
  raise notice 'PASS: a user updates no column of a thread with their own token';
end
$$;

select pg_temp.want('the backend renames, restyles and deletes a thread',
  has_column_privilege('mani_service', 'public.threads', 'title', 'UPDATE')
  and has_column_privilege('mani_service', 'public.threads', 'conversation_style', 'UPDATE')
  and has_column_privilege('mani_service', 'public.threads', 'deleted_at', 'UPDATE'), true);

select pg_temp.want('the backend does not write when a thread last had a message',
  has_column_privilege('mani_service', 'public.threads', 'last_message_at', 'UPDATE'), false);

select pg_temp.want('a user cannot clear their own crisis flag',
  has_column_privilege('authenticated', 'public.threads', 'crisis_detected', 'UPDATE'), false);

select pg_temp.want('a user cannot rewrite their own message count',
  has_column_privilege('authenticated', 'public.threads', 'message_count', 'UPDATE'), false);

select pg_temp.want('a user cannot reassign a thread to someone else',
  has_column_privilege('authenticated', 'public.threads', 'user_id', 'UPDATE'), false);

-- The pacing counter behind the vague-reply pivot: a user who could write it could reset
-- their own counter and never be moved off a vague loop.
select pg_temp.want('a user cannot reset their own vague streak',
  has_column_privilege('authenticated', 'public.threads', 'vague_streak', 'UPDATE'), false);

select pg_temp.want('the backend can move the vague streak',
  has_column_privilege('mani_service', 'public.threads', 'vague_streak', 'UPDATE'), true);

-- Migration 022: what Mani understands so far is sent back in [ctx] every turn, so a user who
-- could write it could write their own context block.
select pg_temp.want('a user cannot write what Mani understands of them',
  has_column_privilege('authenticated', 'public.threads', 'understanding', 'UPDATE'), false);

select pg_temp.want('the backend can store what Mani understands',
  has_column_privilege('mani_service', 'public.threads', 'understanding', 'UPDATE'), true);

-- Migration 032: the reading waiting for the app's request is sent to the model as it is stored, so a user who
-- could write it could write the prompt.
select pg_temp.want('a user cannot write the work waiting after a reply',
  has_column_privilege('authenticated', 'public.threads', 'pending_follow_up', 'UPDATE'), false);

select pg_temp.want('the backend can store the work waiting after a reply',
  has_column_privilege('mani_service', 'public.threads', 'pending_follow_up', 'UPDATE'), true);

-- Migration 033: a user who could write where the conversation stands on safety could close their own concern.
select pg_temp.want('a user cannot settle their own safety concern',
  has_column_privilege('authenticated', 'public.threads', 'safety', 'UPDATE'), false);

select pg_temp.want('the backend can move the safety state',
  has_column_privilege('mani_service', 'public.threads', 'safety', 'UPDATE'), true);

select pg_temp.want('a user can change their own nickname',
  has_column_privilege('authenticated', 'public.profiles', 'nickname', 'UPDATE'), true);

select pg_temp.want('a user cannot reassign their profile to another account',
  has_column_privilege('authenticated', 'public.profiles', 'user_id', 'UPDATE'), false);

-- A nickname is interpolated into the system prompt, so its length is a security
-- property, not cosmetics: unbounded, it is somewhere to paste instructions.
do $$
declare
  ok boolean;
begin
  select count(*) > 0 into ok
    from pg_constraint con
    join pg_class t on t.oid = con.conrelid
    join pg_namespace n on n.oid = t.relnamespace
   where n.nspname = 'public' and t.relname = 'profiles'
     and con.contype = 'c' and con.conname = 'profiles_nickname_sane';
  if not ok then
    raise exception 'FAIL: nickname has no length constraint';
  end if;
  raise notice 'PASS: nickname is length-capped';
end
$$;

-- ---------------------------------------------------------------------------
-- The admin schema is out of reach, except the shared catalog
-- ---------------------------------------------------------------------------

select pg_temp.want('anon cannot enter the admin schema',
  has_schema_privilege('anon', 'admin', 'USAGE'), false);

select pg_temp.want('a user cannot read prompts',
  has_table_privilege('authenticated', 'admin.prompts', 'SELECT'), false);

select pg_temp.want('a user cannot read prompt version history',
  has_table_privilege('authenticated', 'admin.prompt_versions', 'SELECT'), false);

select pg_temp.want('a user cannot read the call log',
  has_table_privilege('authenticated', 'admin.llm_calls', 'SELECT'), false);

select pg_temp.want('a user cannot read the turn traces',
  has_table_privilege('authenticated', 'admin.turn_traces', 'SELECT'), false);

select pg_temp.want('a user cannot read what a model call was sent',
  has_table_privilege('authenticated', 'admin.llm_call_contents', 'SELECT'), false);

select pg_temp.want('a user cannot read crisis events',
  has_table_privilege('authenticated', 'admin.crisis_events', 'SELECT'), false);

select pg_temp.want('a user cannot write crisis events',
  has_table_privilege('authenticated', 'admin.crisis_events', 'INSERT'), false);

-- The exercise catalog and the framework registry are served through the API: the backend's role reads them, a
-- person's own token reaches neither the schema nor the tables.
select pg_temp.want('a user cannot enter the admin schema',
  has_schema_privilege('authenticated', 'admin', 'USAGE'), false);

select pg_temp.want('the backend can enter the admin schema',
  has_schema_privilege('mani_service', 'admin', 'USAGE'), true);

select pg_temp.want('a user cannot read the exercise catalog or the frameworks',
  has_table_privilege('authenticated', 'admin.exercises', 'SELECT')
  or has_table_privilege('authenticated', 'admin.frameworks', 'SELECT'), false);

select pg_temp.want('the backend reads the exercise catalog and the frameworks',
  has_table_privilege('mani_service', 'admin.exercises', 'SELECT')
  and has_table_privilege('mani_service', 'admin.frameworks', 'SELECT'), true);

select pg_temp.want('the backend cannot edit the exercise catalog as a user',
  has_table_privilege('mani_service', 'admin.exercises', 'UPDATE'), false);

select pg_temp.want('a user cannot read the library topics, and the backend reads but cannot edit them',
  not has_table_privilege('authenticated', 'admin.library_topics', 'SELECT')
  and has_table_privilege('mani_service', 'admin.library_topics', 'SELECT')
  and not has_table_privilege('mani_service', 'admin.library_topics', 'UPDATE'), true);

select pg_temp.want('a user cannot read which topics list an exercise, and the backend reads but cannot edit them',
  not has_table_privilege('authenticated', 'admin.exercise_topic_links', 'SELECT')
  and has_table_privilege('mani_service', 'admin.exercise_topic_links', 'SELECT')
  and not has_table_privilege('mani_service', 'admin.exercise_topic_links', 'INSERT'), true);

-- ---------------------------------------------------------------------------
-- The privileged paths belong to the backend's role, not to the user's
-- ---------------------------------------------------------------------------
-- A definer function that `authenticated` may call is a privilege `authenticated`
-- holds. create_message_pair takes Mani's words from its caller, so a user able to
-- call it can forge Mani's half of their own transcript - which is exactly what
-- withholding the INSERT grant on public.messages was meant to stop.

select pg_temp.want('a user cannot write a turn through the function',
  has_function_privilege('authenticated',
    'public.create_message_pair(uuid, text, text, text, jsonb, uuid)', 'EXECUTE'), false);

select pg_temp.want('a user cannot record a crisis through the function',
  has_function_privilege('authenticated',
    'public.mark_thread_crisis(uuid, text, uuid, text, text, text, uuid)', 'EXECUTE'), false);

select pg_temp.want('a user cannot write a greeting through the function',
  has_function_privilege('authenticated',
    'public.create_greeting(uuid, text, jsonb)', 'EXECUTE'), false);

select pg_temp.want('a user cannot delete messages through the function',
  has_function_privilege('authenticated', 'public.delete_last_message_pair(uuid, uuid)', 'EXECUTE'), false);

select pg_temp.want('the backend can write a turn through the function',
  has_function_privilege('mani_service',
    'public.create_message_pair(uuid, text, text, text, jsonb, uuid)', 'EXECUTE'), true);

select pg_temp.want('the backend can record a crisis through the function',
  has_function_privilege('mani_service',
    'public.mark_thread_crisis(uuid, text, uuid, text, text, text, uuid)', 'EXECUTE'), true);

select pg_temp.want('the backend can write a greeting through the function',
  has_function_privilege('mani_service',
    'public.create_greeting(uuid, text, jsonb)', 'EXECUTE'), true);

select pg_temp.want('the backend can delete a last message pair through the function',
  has_function_privilege('mani_service', 'public.delete_last_message_pair(uuid, uuid)', 'EXECUTE'), true);

-- `create or replace` would leave the old signature in place, still granted. Dropping
-- it explicitly is what migration 002 does; this is what catches a regression to that.
select pg_temp.want('the old two-argument greeting function is gone, not just re-pointed',
  to_regprocedure('public.create_greeting(uuid, text)') is null, true);

-- Clearing a finished technique is a backend decision. Both halves matter: without the
-- grant the delete raises, without the policy it silently matches nothing.
select pg_temp.want('the backend can clear technique state',
  has_table_privilege('mani_service', 'public.thread_technique_state', 'DELETE'), true);

-- Both feed the model: the summary goes into the system prompt, technique state into [ctx].
select pg_temp.want('a user cannot write their own summary',
  has_table_privilege('authenticated', 'public.thread_summaries', 'INSERT')
  or has_table_privilege('authenticated', 'public.thread_summaries', 'UPDATE')
  or has_any_column_privilege('authenticated', 'public.thread_summaries', 'UPDATE'), false);

select pg_temp.want('a user cannot write their own technique state',
  has_table_privilege('authenticated', 'public.thread_technique_state', 'INSERT')
  or has_table_privilege('authenticated', 'public.thread_technique_state', 'UPDATE')
  or has_any_column_privilege('authenticated', 'public.thread_technique_state', 'UPDATE'), false);

select pg_temp.want('the backend can write summaries and technique state',
  has_table_privilege('mani_service', 'public.thread_summaries', 'INSERT')
  and has_table_privilege('mani_service', 'public.thread_summaries', 'UPDATE')
  and has_table_privilege('mani_service', 'public.thread_technique_state', 'INSERT')
  and has_table_privilege('mani_service', 'public.thread_technique_state', 'UPDATE'), true);

-- Topics are written by the person and pasted into every system prompt.
select pg_temp.want('profile topics are bounded in the database, not only in the API',
  exists (select 1 from pg_constraint where conname = 'profiles_topics_bounded'), true);

-- Every chat stands alone (muhammad, 2026-11-18): nothing is kept about a person across their chats.
select pg_temp.want('no memory is kept about a person across chats',
  to_regclass('admin.user_memory') is null
  and not exists (select 1 from information_schema.columns
                   where table_schema = 'public' and table_name = 'threads' and column_name = 'memory_folded_at'),
  true);

select pg_temp.want('a user cannot delete technique state directly',
  has_table_privilege('authenticated', 'public.thread_technique_state', 'DELETE'), false);

do $$
begin
  if not exists (
    select 1 from pg_policies
     where schemaname = 'public' and tablename = 'thread_technique_state'
       and cmd = 'DELETE'
  ) then
    raise exception 'FAIL: thread_technique_state has no DELETE policy, so the grant deletes nothing';
  end if;
  raise notice 'PASS: technique state has a DELETE policy behind the grant';
end
$$;

-- The separation is only real while PostgREST cannot assume the role.
do $$
begin
  if pg_has_role('authenticator', 'mani_service', 'USAGE') then
    raise exception 'FAIL: authenticator can assume mani_service, so PostgREST can too';
  end if;
  raise notice 'PASS: PostgREST cannot assume the backend role';
exception
  when undefined_object then
    raise notice 'SKIP: no authenticator role on this database';
end
$$;

select pg_temp.want('the backend role does not bypass RLS',
  (select rolbypassrls from pg_roles where rolname = 'mani_service'), false);

-- Postgres grants EXECUTE to PUBLIC by default, so these are only closed if the default
-- was explicitly revoked. Forgetting is how the previous project left its message-writing
-- RPC reachable by an unauthenticated caller.
select pg_temp.want('an unauthenticated caller cannot write a turn',
  has_function_privilege('anon',
    'public.create_message_pair(uuid, text, text, text, jsonb, uuid)', 'EXECUTE'), false);

select pg_temp.want('an unauthenticated caller cannot record a crisis',
  has_function_privilege('anon',
    'public.mark_thread_crisis(uuid, text, uuid, text, text, text, uuid)', 'EXECUTE'), false);

select pg_temp.want('an unauthenticated caller cannot delete messages',
  has_function_privilege('anon', 'public.delete_last_message_pair(uuid, uuid)', 'EXECUTE'), false);

select pg_temp.want('an unauthenticated caller cannot write a greeting',
  has_function_privilege('anon', 'public.create_greeting(uuid, text, jsonb)', 'EXECUTE'), false);

do $$
declare
  r record;
begin
  for r in
    select p.proname, p.prosecdef, p.proconfig
      from pg_proc p
      join pg_namespace n on n.oid = p.pronamespace
     where n.nspname = 'public'
       and p.proname in ('create_message_pair', 'mark_thread_crisis', 'create_greeting', 'delete_last_message_pair',
                         'touch_updated_at', 'sync_thread_message_count',
                         'create_profile_for_new_user')
  loop
    -- An unpinned search_path on a definer function lets a caller shadow a table name
    -- and run their own code with the owner's privileges.
    if r.proconfig is null
       or not exists (select 1 from unnest(r.proconfig) c where c like 'search_path=%')
    then
      raise exception 'FAIL: %() does not pin its search_path', r.proname;
    end if;
  end loop;
  raise notice 'PASS: every function pins its search_path';
end
$$;

-- ---------------------------------------------------------------------------
-- Structural guarantees a later migration could forget
-- ---------------------------------------------------------------------------

do $$
declare
  missing text;
begin
  select string_agg(c.relname, ', ') into missing
    from pg_class c
    join pg_namespace n on n.oid = c.relnamespace
   where n.nspname = 'public' and c.relkind = 'r' and not c.relrowsecurity;
  if missing is not null then
    raise exception 'FAIL: RLS is off on: %', missing;
  end if;
  raise notice 'PASS: every user table has RLS enabled';
end
$$;

do $$
declare
  missing text;
begin
  -- Postgres does not index a foreign key for you, and the absence shows up as slow
  -- joins and slow cascading deletes rather than as an error.
  select string_agg(format('%s.%s(%s)', n.nspname, t.relname, a.attname), ', ')
    into missing
    from pg_constraint con
    join pg_class t on t.oid = con.conrelid
    join pg_namespace n on n.oid = t.relnamespace
    join lateral unnest(con.conkey) with ordinality as k(attnum, ord) on true
    join pg_attribute a on a.attrelid = t.oid and a.attnum = k.attnum
   where con.contype = 'f'
     and n.nspname in ('public', 'admin')
     and k.ord = 1
     and not exists (
       select 1 from pg_index i
        where i.indrelid = con.conrelid
          and i.indkey[0] = k.attnum
     );
  if missing is not null then
    raise exception 'FAIL: foreign keys with no index: %', missing;
  end if;
  raise notice 'PASS: every foreign key is indexed';
end
$$;

-- purpose used to be free text holding the same three values mani/db/llm_calls.py's
-- Purpose enum has always been limited to - migration 006 made the database's contract
-- match the code's. Enum violations raise invalid_text_representation, not
-- check_violation, since this is a real Postgres type now, not a CHECK constraint.
do $$
begin
  begin
    insert into admin.llm_calls (purpose, model, outcome) values ('nonsense', 'x', 'ok');
    raise exception 'FAIL: an off-list llm_calls.purpose was stored';
  exception
    when invalid_text_representation then
      raise notice 'PASS: llm_calls.purpose is pinned to the set the code validates';
  end;
end
$$;

-- A pause is the backend's to start and end; the person reads their own and nothing more.
select pg_temp.want('a user cannot write their own pause',
  has_table_privilege('authenticated', 'public.chat_pauses', 'INSERT')
  or has_table_privilege('authenticated', 'public.chat_pauses', 'UPDATE')
  or has_table_privilege('authenticated', 'public.chat_pauses', 'DELETE')
  or has_any_column_privilege('authenticated', 'public.chat_pauses', 'INSERT')
  or has_any_column_privilege('authenticated', 'public.chat_pauses', 'UPDATE'), false);

select pg_temp.want('a user reads their own pauses',
  has_column_privilege('authenticated', 'public.chat_pauses', 'id', 'SELECT')
  and has_column_privilege('authenticated', 'public.chat_pauses', 'user_id', 'SELECT')
  and has_column_privilege('authenticated', 'public.chat_pauses', 'thread_id', 'SELECT')
  and has_column_privilege('authenticated', 'public.chat_pauses', 'started_at', 'SELECT')
  and has_column_privilege('authenticated', 'public.chat_pauses', 'ends_at', 'SELECT')
  and has_column_privilege('authenticated', 'public.chat_pauses', 'checked_at', 'SELECT'), true);

-- A pause keeps the danger it rested on as one of a fixed set of kinds, never their words, and no free text at all.
select pg_temp.want('a pause keeps no free-text reason',
  exists (select 1 from information_schema.columns
           where table_schema = 'public' and table_name = 'chat_pauses' and column_name = 'reason'), false);

select pg_temp.want('a user reads the kind of danger their pause rested on',
  has_column_privilege('authenticated', 'public.chat_pauses', 'paused_for', 'SELECT'), true);

select pg_temp.want('the backend starts and ends pauses',
  has_table_privilege('mani_service', 'public.chat_pauses', 'INSERT')
  and has_table_privilege('mani_service', 'public.chat_pauses', 'UPDATE'), true);

-- The log of transcript reads stays when its admin's account goes, so Auth must be able to clear the reader's id.
select pg_temp.want('account deletion keeps an admin''s read log, clearing only who it points to',
  has_column_privilege('supabase_auth_admin', 'admin.thread_reads', 'admin_id', 'UPDATE')
  and (select confdeltype = 'n' from pg_constraint
        where conrelid = 'admin.thread_reads'::regclass and conname = 'thread_reads_admin_id_fkey'), true);

-- A restriction and its alert stay when the conversation they began in is deleted, so Auth must be able to clear the
-- link when a person's conversations go before these rows do.
select pg_temp.want('deleting a conversation keeps its restriction and its alert, clearing only the link',
  has_column_privilege('supabase_auth_admin', 'public.chat_pauses', 'thread_id', 'UPDATE')
  and has_column_privilege('supabase_auth_admin', 'admin.crisis_events', 'thread_id', 'UPDATE')
  and exists (select 1 from pg_policies where schemaname = 'public' and tablename = 'chat_pauses'
                 and policyname = 'auth_admin_cascade_update')
  and (select bool_and(confdeltype = 'n') from pg_constraint
        where conname in ('chat_pauses_thread_id_fkey', 'crisis_events_thread_id_fkey')), true);

-- The count of paid requests is the backend's: a person who could remove their own rows could clear their own limit.
select pg_temp.want('a user cannot read or write their own count of paid requests',
  has_table_privilege('authenticated', 'public.paid_attempts', 'SELECT')
  or has_table_privilege('authenticated', 'public.paid_attempts', 'INSERT')
  or has_table_privilege('authenticated', 'public.paid_attempts', 'UPDATE')
  or has_table_privilege('authenticated', 'public.paid_attempts', 'DELETE'), false);

select pg_temp.want('the backend records and counts paid requests',
  has_table_privilege('mani_service', 'public.paid_attempts', 'SELECT')
  and has_table_privilege('mani_service', 'public.paid_attempts', 'INSERT')
  and has_table_privilege('mani_service', 'public.paid_attempts', 'DELETE'), true);

-- An acceptance is the backend's to write: a person's own token could otherwise record agreement to a version
-- never shown. Nothing changes or removes one but the deletion of the account.
select pg_temp.want('only the backend records an acceptance of a document, and never changes or removes one',
  not has_table_privilege('authenticated', 'public.document_acceptances', 'SELECT')
  and not has_table_privilege('authenticated', 'public.document_acceptances', 'INSERT')
  and has_table_privilege('mani_service', 'public.document_acceptances', 'SELECT')
  and has_table_privilege('mani_service', 'public.document_acceptances', 'INSERT')
  and not has_table_privilege('mani_service', 'public.document_acceptances', 'UPDATE')
  and not has_table_privilege('mani_service', 'public.document_acceptances', 'DELETE')
  and has_table_privilege('supabase_auth_admin', 'public.document_acceptances', 'DELETE')
  and exists (select 1 from pg_policies where schemaname = 'public' and tablename = 'document_acceptances'
                 and policyname = 'auth_admin_cascade_delete'), true);

select pg_temp.want('account deletion can clear a person''s count of paid requests',
  has_table_privilege('supabase_auth_admin', 'public.paid_attempts', 'DELETE')
  and exists (select 1 from pg_policies where schemaname = 'public' and tablename = 'paid_attempts'
                 and policyname = 'auth_admin_cascade_delete'), true);

-- When a crisis happened is the backend's record: only the backend's role reads it.
select pg_temp.want('a user cannot read when their thread''s crisis happened',
  has_column_privilege('authenticated', 'public.threads', 'crisis_at', 'SELECT'), false);

select pg_temp.want('the backend reads when a thread''s crisis happened',
  has_column_privilege('mani_service', 'public.threads', 'crisis_at', 'SELECT'), true);

select pg_temp.want('account deletion can clear a person''s pauses',
  has_table_privilege('supabase_auth_admin', 'public.chat_pauses', 'DELETE')
  and exists (select 1 from pg_policies where schemaname = 'public' and tablename = 'chat_pauses'
                 and policyname = 'auth_admin_cascade_delete'), true);
