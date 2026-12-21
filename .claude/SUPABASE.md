# Supabase & Postgres practices

**Status: in use.** The backend reaches a local Supabase Postgres directly with `asyncpg`; the schema lives in `backend/supabase/migrations/`. These rules apply to every schema, policy, and query change.

## Row Level Security

- **RLS on every table with user data. No exceptions.** A table without RLS in a Supabase project is world-readable through the anon key.
- Enable it at creation time in the same migration as the `CREATE TABLE`, never as a follow-up.
- Write a policy per operation (`select`, `insert`, `update`, `delete`) rather than one broad `for all` policy — broad policies hide mistakes.
- Wrap `auth.uid()` in a subselect so Postgres caches it per statement instead of per row:
  ```sql
  using ( (select auth.uid()) = user_id )
  ```
- Test policies as an unprivileged user. A policy that passes as the service role proves nothing.

## Keys

- The **anon / publishable** key is the only one that may reach the web or mobile client. It is public by design and safe *only* because RLS is enforcing access.
- The **service role key** bypasses RLS entirely. It lives on the FastAPI backend, loaded from environment via `pydantic-settings`, and must never appear in `web/`, `mobile/`, or any committed file.
- Never put a service role key in a `NEXT_PUBLIC_*` or `EXPO_PUBLIC_*` variable — those are compiled into the client bundle.

## Which client the backend uses — the rule that makes RLS real

In this architecture no frontend talks to Supabase directly; everything routes through FastAPI. So **if the backend uses the service role key for ordinary user requests, RLS never applies to any real traffic.** You would have policies on every table that are never exercised, and correctness would depend on every endpoint remembering its own `where user_id = …` filter.

That is not hypothetical. It is how the previous codebase leaked: one query omitted the user filter, and any signed-in user could read another person's full conversation, including a suicidal-ideation disclosure. RLS existed. The service-role client walked straight past it.

Two clients, and the distinction must be visible at every call site:

- **User-scoped — the default.** Build a per-request client carrying the caller's JWT, so Postgres enforces ownership whether or not the endpoint remembers to filter. Nearly all traffic uses this.
- **Service role — the exception.** Only for genuine cross-user work: admin dashboards, background jobs, migrations. Give it a distinct name (`admin_client`, never `client`) so its use stands out in review, and justify each one.

**Derive the user id from the verified JWT. Never from the request body, a query parameter, or a header.** A client-supplied `user_id` is an authorization bypass: the caller simply names someone else. Verify the token, extract the subject, ignore anything the request claims about identity.

### The user-scoped connection acts as `mani_service`, not `authenticated`

A backend that acts as `authenticated` can hold no privilege the end user does not also
hold — anything it needs is reachable through PostgREST with an anon-key JWT. That is
not theoretical: it made `create_message_pair` callable by users, and since the function
takes Mani's reply text from its caller, anyone could forge Mani's half of their own
transcript while the missing INSERT grant on `messages` looked like it prevented exactly
that. A `security definer` function is a privilege held by every role that may EXECUTE
it; revoking the DML grant and granting the function to the same role changes nothing.

So `backend/mani/db/pool.py` does `set local role mani_service`. The role is a member of
`authenticated`, so it inherits the ordinary grants, and holds the few the user must not
have, checked against the live database: EXECUTE on the three definer functions (`create_message_pair`, `mark_thread_crisis`, `create_greeting`); INSERT, UPDATE and DELETE on `thread_technique_state`; INSERT and UPDATE on `thread_summaries`; column UPDATE on `threads.vague_streak` and on `threads.title`, `deleted_at` and `conversation_style`, which `authenticated` updates no column of (20261218172615; local only so far); and (037, `chat_pauses`: SELECT including `reason`, which `authenticated` cannot read, INSERT and UPDATE; local only so far); and SELECT, INSERT and DELETE on `paid_attempts`, which `authenticated` holds nothing on (local only so far).

RLS still applies to it — the policies carry no `TO` clause, so they target `PUBLIC`, and
`mani_service` owns no tables and has no `BYPASSRLS`. It is a wider set of privileges,
never a wider view of rows. Two rules follow:

- **A privilege only the backend needs goes to `mani_service`, never to `authenticated`.**
- **Never grant `mani_service` to `authenticator`.** PostgREST could then assume it, and
  the separation would be undone. `backend/tests/sql/test_grants.sql` asserts this.

Test both paths as an unprivileged user. A policy that passes under service role proves nothing.

## What the Data API exposes — set this deliberately, per environment

PostgREST runs against the database whether or not this project uses it, so anything it
exposes is reachable by anyone holding the anon key. Two settings decide that, and both
default to the permissive answer.

- **`[api] schemas` in `supabase/config.toml`.** Only `public` and `graphql_public` are
  listed, so `admin` — prompts, providers, `llm_calls`, `crisis_events` — is not merely
  denied, it is invisible: requests return `404`, even with the service key. Keep it that
  way. Anything added to that list becomes internet-reachable.
- **`auto_expose_new_tables`.** Ships commented out and **defaults to `true`**, which
  grants the Data API roles access to new `public` tables without explicit GRANTs. Left on,
  it silently overrides column-scoped grants — including the one stopping a user clearing
  their own `crisis_detected` flag. It is set to `false` here, so explicit GRANTs are the
  whole story.
- **Default privileges.** A new project also grants anon, authenticated and service_role
  everything on each table, sequence and function `postgres` creates in `public`, so a
  `revoke ... from public` on a definer function leaves it callable. Migration `000` turns
  those defaults off before anything is created, and `test_harness.sql` grants them so the
  suites prove the migrations undo them. Never remove either.

**`config.toml` configures local development only.** A hosted project has its own
equivalents in the dashboard under Data API settings, and they are **not** migrated by
`supabase db push`. Set them by hand on every hosted project before it takes traffic, and
re-check after any dashboard change.

Assert the result rather than trusting it. `backend/tests/sql/test_grants.sql` checks the
privilege model directly — that `anon` holds nothing, that the column-scoped grants are
still column-scoped, that definer functions pin their `search_path`, that RLS is on
everywhere, and that every foreign key is indexed. Run it against local Supabase with
`scripts/test_db.sh --local`, and against a hosted project before it goes live.

## Schema changes

- All schema changes go through migration files in version control. No ad-hoc SQL against a live database, and no clicking through the dashboard for anything structural.
- One logical change per migration, with a descriptive name.
- **Name every migration from here on with a UTC timestamp, never the next number:** create it with `supabase migration new <descriptive_name>`, which writes `backend/supabase/migrations/<YYYYMMDDHHMMSS>_<descriptive_name>.sql`. The files `000` to `048` keep their numbers; never rename one that has run anywhere, because `supabase_migrations.schema_migrations` keys on that version. A timestamp sorts after every number, so the order holds. Why: two branches each took the next free number and collided (two `011` and two `012` after a merge, 2026-10-06; `043` held by a stashed branch, so `044` skipped it; on 2026-11-25 two parallel branches both planned a `046`), and a database records only one migration per version.
- A data migration's fixtures in `backend/tests/sql/migrations/` are named by the migration's version, the part before the first `_`: `before_<version>.sql` and `after_<version>.sql` (`scripts/test_db.sh`).
- Migrations are forward-only in shared environments — to undo, write a new migration.
- Regenerate TypeScript types after every schema change and commit the result, so `web/` and `mobile/` fail at compile time rather than runtime.

## Schema design

- Prefer `text` over `varchar(n)` unless a limit is a real business rule; Postgres gains nothing from the length cap.
- Use `timestamptz`, never bare `timestamp`. Store UTC.
- Every foreign key gets an index — Postgres does not create one automatically, and its absence makes joins and cascading deletes slow.
- Use `identity` columns or `uuid` primary keys; avoid `serial` in new tables.
- Add `check` constraints for invariants rather than relying on application validation alone.

## Queries

- Select only the columns you need. `select *` over a wide table across a network is waste that compounds.
- Always paginate list endpoints — an unbounded query is a latency incident waiting for the table to grow.
- Reach for `explain analyze` before adding an index; guessing at indexes adds write cost without read benefit.
- Push filtering into SQL rather than fetching rows and filtering in Python or JavaScript.

## Client usage

- Instantiate one client per app and import it — do not construct a client per component or per request.
- In Next.js, respect the server/client split: server components use a server client with cookie-based session handling, client components use the browser client. Mixing them breaks auth in confusing ways.
- Handle the `error` field on every Supabase response. The client does not throw; ignoring `error` silently yields `null` data.
