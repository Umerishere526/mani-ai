-- ABOUTME: Drops three tables and four columns that nothing reads or writes: offered techniques, response styles and
-- ABOUTME: exercise completions; a framework's flat activation text; and three fields on a thread's technique row.

-- Each table's policies, grants, indexes and constraints go with it. No "cascade": a dependent this file does not
-- know about should stop the migration, not be dropped with it.
drop table public.thread_techniques_offered;
drop table public.thread_response_styles;
drop table public.exercise_completions;

-- admin.frameworks.activation (jsonb) holds what the reply is told about when a framework fits.
alter table admin.frameworks drop column activation_conditions;

-- The answers to a framework's stages live in the conversation itself, and no body check-in is asked.
alter table public.thread_technique_state
  drop column stages_known,
  drop column physical_response,
  drop column conversation_effect;
