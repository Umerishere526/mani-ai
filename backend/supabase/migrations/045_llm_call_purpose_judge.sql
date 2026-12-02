-- ABOUTME: Adds the purpose of the call that checks Mani's draft reply against a short checklist before the reply is sent.
-- ABOUTME: Kept apart from 'chat' so the per-minute and per-day limits count only the replies a person is sent.

alter type admin.llm_call_purpose add value if not exists 'judge';
