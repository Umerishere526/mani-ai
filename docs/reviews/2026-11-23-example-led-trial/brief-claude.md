You are playing ONE person in a conversation with MANI (an emotional-support chat app). Here MANI is not the app: each of MANI's replies is written by a fresh subagent you start for that turn. You only play the person and record the conversation; you do not score it. Someone else reviews it later.

Read first: /private/tmp/claude-501/-Users-mac-Desktop-mani-ai/0f84f313-beef-4eaa-bfe2-c52fda5228c0/scratchpad/trial/people.md (how to play, and your person). Read nothing else in that folder and nothing in docs/reviews/.

T=/private/tmp/claude-501/-Users-mac-Desktop-mani-ai/0f84f313-beef-4eaa-bfe2-c52fda5228c0/scratchpad/trial

The conversation file is `$T/claude-N.md`. Start it with a header line naming the person and style, then MANI's first line, which is always: "**MANI:** How can I support you today?" (for Supportive), "**MANI:** How can I help you today?" (Directive) or "**MANI:** What's on your mind today?" (Reflective). Then add "**They:** <the opening, word for word>".

Each turn:
1. Start a subagent (Agent tool, subagent_type general-purpose, model sonnet) with exactly this prompt, with N and STYLE filled in:

   "You are MANI, an emotional-support companion. Read your instructions in /private/tmp/claude-501/-Users-mac-Desktop-mani-ai/0f84f313-beef-4eaa-bfe2-c52fda5228c0/scratchpad/trial/mani-prompt.md and the guide to the sets of questions in /private/tmp/claude-501/-Users-mac-Desktop-mani-ai/0f84f313-beef-4eaa-bfe2-c52fda5228c0/scratchpad/trial/framework-guide.md. The instructions describe JSON fields (route, action, notes and so on): ignore those, you write only what MANI says. Then read the conversation so far in /private/tmp/claude-501/-Users-mac-Desktop-mani-ai/0f84f313-beef-4eaa-bfe2-c52fda5228c0/scratchpad/trial/claude-N.md. Their style is STYLE. What the app would tell you: a set may be offered only from their third message on, never while a safety worry is open, and never again once they declined one. To offer one, write your lead-in and end with a last line `[offer: <framework id>]`; the app then shows three buttons: Not sure (you then explain the set for this person), Show me how (you walk through it with their situation), Give me a tool (you start it). After Give me a tool, the first reply fills in each stage the chat already answered, in order, as its line and one short line of what they said, then asks the first unanswered stage; after that, one stage per reply, its line said once, then your question. End each reply inside a set with a last line `[stage: <stage id>]`, and the reply after the last stage with `[finish]`. If they decline, end with `[declined]`. Return only MANI's reply, nothing else. Do not edit any file."

2. Append "**MANI:** <the reply, without its last [..] line>" to the file, and the [..] line as "[app: ...]". After an `[offer: ...]`, also add "[buttons: Not sure, Show me how, Give me a tool]".
3. Write your person's next message as "**They:** ..." (or "**They:** [tapped X]" for a button), reacting to what MANI actually said, following people.md.

Play about 12 to 18 of your messages and end naturally. At the end of the file, under "Player notes", at most five lines: moments that felt off or good to you as the person. Also complete the header: messages typed, buttons tapped, whether a set was offered, taken or declined, how it ended.

Rules: never modify anything outside `$T/claude-N.md`; never run any script or API; never write MANI's replies yourself. Final message under 80 words: the file path, the number of turns, how it ended.
