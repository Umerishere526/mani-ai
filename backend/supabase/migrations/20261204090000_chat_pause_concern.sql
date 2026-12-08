-- ABOUTME: A chat pause keeps the danger it rested on as one of the kinds the client's V2 safety protocol names, so the
-- ABOUTME: question on return and the pop-up fit it; the free-text reason, which could hold a person's words, is dropped.

-- No pause was ever written with a value: the column was added for kinds that were never built.
update public.chat_pauses set paused_for = null where paused_for is not null;

alter table public.chat_pauses drop constraint chat_pauses_paused_for_known;
alter table public.chat_pauses
  add constraint chat_pauses_paused_for_known
  check (paused_for in ('acted', 'medical', 'from_someone', 'to_someone', 'physical', 'unable', 'imminent', 'means',
                        'plan'));

-- The model's line on why it judged danger, kept nowhere else: the V2 protocol asks for no conversation content in
-- safety records.
alter table public.chat_pauses drop column reason;
