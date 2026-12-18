-- ABOUTME: Limits a thread's title to 100 characters, the length the backend already cuts its own titles to.
-- ABOUTME: A person can write their own thread's title directly, so the database has to hold the limit itself.

-- Titles are shown in the admin's conversation list, which reads every person's threads at once.
update public.threads set title = left(title, 100) where char_length(title) > 100;

alter table public.threads
  add constraint threads_title_length check (title is null or char_length(title) <= 100);
