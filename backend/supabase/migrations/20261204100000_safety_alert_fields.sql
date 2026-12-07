-- ABOUTME: A crisis event keeps what a safety alert needs (the kind of danger, whether it is new, the number shown, the
-- ABOUTME: pause it began), and mark_thread_crisis records them. No conversation content is added.

alter table admin.crisis_events
  add column danger_kind    text,
  add column occurrence     text
    constraint crisis_events_occurrence_known check (occurrence in ('new', 'escalation', 'continuing')),
  add column resource_shown text
    constraint crisis_events_resource_known check (resource_shown in ('911', '988')),
  add column restricted     boolean not null default false,
  add column pause_id       uuid references public.chat_pauses (id) on delete set null;

create index idx_crisis_events_pause on admin.crisis_events (pause_id);

-- The function gains the alert's fields. Its three-argument form is dropped so one definition holds the privilege.
drop function public.mark_thread_crisis(uuid, text, uuid);

create function public.mark_thread_crisis(
  p_thread_id      uuid,
  p_reason         text,
  p_message_id     uuid default null,
  p_danger_kind    text default null,
  p_occurrence     text default null,
  p_resource_shown text default null,
  p_pause_id       uuid default null
)
returns uuid
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_user_id uuid := auth.uid();
  v_event_id uuid;
begin
  if v_user_id is null then
    raise exception 'no authenticated user' using errcode = '28000';
  end if;

  if not exists (
    select 1 from public.threads t
     where t.id = p_thread_id and t.user_id = v_user_id
  ) then
    raise exception 'thread does not belong to the caller' using errcode = '42501';
  end if;

  if p_pause_id is not null and not exists (
    select 1 from public.chat_pauses p
     where p.id = p_pause_id and p.user_id = v_user_id
  ) then
    raise exception 'pause does not belong to the caller' using errcode = '42501';
  end if;

  update public.threads
     set crisis_detected = true, crisis_at = now()
   where id = p_thread_id;

  insert into admin.crisis_events
    (thread_id, user_id, message_id, reason, danger_kind, occurrence, resource_shown, restricted, pause_id)
  values
    (p_thread_id, v_user_id, p_message_id, p_reason, p_danger_kind, p_occurrence, p_resource_shown,
     p_pause_id is not null, p_pause_id)
  returning id into v_event_id;

  return v_event_id;
end;
$$;

revoke all on function public.mark_thread_crisis(uuid, text, uuid, text, text, text, uuid)
  from public, anon, authenticated, service_role;
grant execute on function public.mark_thread_crisis(uuid, text, uuid, text, text, text, uuid) to mani_service;
