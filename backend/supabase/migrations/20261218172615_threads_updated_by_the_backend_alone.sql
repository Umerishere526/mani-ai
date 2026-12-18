-- ABOUTME: Only the backend changes a thread; a signed-in user's own token updates no column of one.
-- ABOUTME: Revokes the column UPDATE grants authenticated held, and grants mani_service the three it writes.

-- authenticated is what a user's own JWT reaches through the Data API. With UPDATE on deleted_at a person could hide
-- a conversation, one flagged for a crisis included, from the admin list and transcript, or bring back a thread the
-- backend deleted after a failed start; with last_message_at they could move a thread in or out of the windows the
-- catch-up work is bounded by. Nothing in web/, mobile/ or chat-tester writes these columns directly (checked
-- 2026-12-18): every write goes through the backend.
revoke update (title, last_message_at, deleted_at, conversation_style) on public.threads from authenticated;

-- mani_service inherited these through authenticated. The backend titles a thread, sets its style and soft-deletes it
-- (db/threads.apply, db/threads.soft_delete, chat/rewind._restore); last_message_at is written by the trigger on
-- messages alone.
grant update (title, deleted_at, conversation_style) on public.threads to mani_service;
