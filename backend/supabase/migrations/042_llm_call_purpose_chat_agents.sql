-- ABOUTME: Adds the purposes of the two calls that review and redraft the chat reply (the overseer and the redraft),
-- ABOUTME: so their cost and time are kept apart from the style writer's chat call.

alter type admin.llm_call_purpose add value if not exists 'chat_overseer';
alter type admin.llm_call_purpose add value if not exists 'chat_redraft';
