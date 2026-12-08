-- ABOUTME: A chat pause keeps whether a 911 emergency was told during it, so its pop-up and its fixed words keep
-- ABOUTME: leading with 911 until it ends, while the pause still rests on the danger its return is asked about.

alter table public.chat_pauses add column emergency boolean not null default false;

-- The person reads their own pause (the chat-tester and the apps show it).
grant select (emergency) on public.chat_pauses to authenticated;
