-- ABOUTME: A chat pause may rest on self-harm that the person cannot stop or that needs medical care, which the client
-- ABOUTME: classifies apart from suicide (her answers of 2026-12-04).

alter table public.chat_pauses drop constraint chat_pauses_paused_for_known;
alter table public.chat_pauses
  add constraint chat_pauses_paused_for_known
  check (paused_for in ('acted', 'medical', 'from_someone', 'to_someone', 'physical', 'unable', 'imminent', 'means',
                        'plan', 'harm_medical', 'harm_unable'));
