-- ABOUTME: Records why an admin opened a conversation: the purpose the backend allowed the read under, and the
-- ABOUTME: admin's note when the purpose is a support request the person authorised.

-- A read is allowed only for an account under test review, a conversation with a safety alert, or a support
-- request (Manasa, 2026-12-21); mani/db/admin_threads.py decides, and this is where its answer is kept. Null on
-- the reads made before a purpose was asked for.
alter table admin.thread_reads
  add column purpose text check (purpose in ('test_review', 'safety_alert', 'support_request')),
  add column note    text check (char_length(note) <= 300);
