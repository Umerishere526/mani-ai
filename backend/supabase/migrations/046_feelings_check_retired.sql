-- ABOUTME: Retires the feelings check that followed a framework's last stage: the framework now ends at its last stage,
-- ABOUTME: and how they feel is asked after the practical steps (the Master Threshold Conversation Appendix, 2026-12-01).

-- A conversation left at the feelings check had answered every stage, so its framework counts as finished.
update public.threads t
set understanding = jsonb_set(
      coalesce(t.understanding, '{}'::jsonb), '{finished}',
      coalesce(t.understanding -> 'finished', '[]'::jsonb) || to_jsonb(s.framework_id))
from public.thread_technique_state s
where s.thread_id = t.id
  and s.phase = 'feelings_check'
  and not coalesce(t.understanding -> 'finished', '[]'::jsonb) ? s.framework_id;

update public.thread_technique_state
set phase = null
where phase = 'feelings_check';

-- An edit restores the snapshot taken before a turn; one taken while a framework stood at the feelings check would bring
-- the retired phase back.
update public.threads
set rewind_snapshot = null
where rewind_snapshot -> 'technique' ->> 'phase' = 'feelings_check';
