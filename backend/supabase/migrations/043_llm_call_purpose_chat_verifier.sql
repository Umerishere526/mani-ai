-- ABOUTME: Adds the purpose of the call that reads the whole chat before each reply (the verifier), so its cost and
-- ABOUTME: time are kept apart from the writer's, the overseer's and the redraft's.

alter type admin.llm_call_purpose add value if not exists 'chat_verifier';
