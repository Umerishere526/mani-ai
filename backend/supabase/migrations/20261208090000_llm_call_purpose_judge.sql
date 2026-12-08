-- ABOUTME: Adds the judge to the purposes a model call is recorded under: a short call before the reply is written that
-- ABOUTME: decides whether they ask outright for practical help and whether the framework may be offered now.

alter type admin.llm_call_purpose add value if not exists 'judge';
