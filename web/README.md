# web

The admin portal for Mani: a Next.js app where an admin edits prompts, manages the exercise library, and reviews chats, crisis events and library feedback. It has no pages for the people who use Mani; they use the mobile app.

It is one of four independent apps in this repository, with its own `node_modules`. Run every command from inside `web/`.

## Run it

The portal needs the FastAPI backend and a Supabase project (local or hosted) running first; see `.claude/BACKEND.md` at the repo root.

1. Create `web/.env.local` with three server-only variables:

   ```bash
   MANI_API_URL=http://127.0.0.1:8000   # the FastAPI backend
   SUPABASE_URL=                        # the Supabase project's URL
   SUPABASE_SECRET_KEY=                 # its secret key (sb_secret_…), never the anon key
   ```

2. Install and start:

   ```bash
   cd web
   npm install
   npm run dev
   ```

3. Open http://localhost:3000. `/` redirects to `/auth/login`.

## Sign in

Only an account with the admin claim gets past sign-in. To make an existing account an admin, run this from `backend/` with its virtual environment active:

```bash
python scripts/grant_admin.py someone@example.com
```

The claim takes effect the next time that account signs in. `--revoke` removes it.

## Commands

| Command | What it does |
| --- | --- |
| `npm run dev` | Development server on port 3000 |
| `npm run build` | Production build; downloads fonts, so it needs network access |
| `npm run start` | Serves the production build |
| `npm run lint` | ESLint |
| `npx tsc --noEmit` | Type check; run `npx next typegen` first if the dev server or a build has not run yet |

There is no test script.

## Where things are

| Path | What lives there |
| --- | --- |
| `app/` | Routes only: `app/admin/` (prompts, exercises, chats, crisis events, feedback) and `app/auth/` |
| `components/` | UI components, one per file |
| `hooks/` | Custom hooks |
| `lib/` | Backend calls (`lib/api/`), sign-in and session (`lib/auth/`), form schemas, helpers |
| `dictionaries/` | Every piece of text a user sees |
| `proxy.ts` | Sends a visitor with no session to sign-in and refreshes an expiring token |

## Rules that are easy to break

- The browser never calls the backend or Supabase. Every call goes through the server (`lib/api/admin-fetch.ts`), which checks the admin session first.
- Components are Server Components unless they need state, effects or browser APIs.
- User-facing text goes in `dictionaries/`, never in a component.
- Tailwind v4 is configured in `app/globals.css`; there is no `tailwind.config.js`.

The full conventions are in `.claude/WEB.md` and the `nextjs-best-practices` skill at the repo root.
