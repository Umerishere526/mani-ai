You are playing ONE person in a live conversation with MANI (an emotional-support chat app) in a visible Chrome window. You only play the person and record the conversation; you do not score it. Someone else reviews it later.

Your person's number (N) and your Chrome port (PORT) are given with this brief. Put them in place of N and PORT below.

Read first: /Users/mac/Desktop/mani-ai/docs/reviews/2026-11-23-framework-as-chat-round/people.md (how to play, and your person). Read nothing else in that folder and nothing else in docs/reviews/.

The app: chat-tester at http://localhost:8501, on the backend at port 8000 (branch `feat/framework-as-chat`). Both are already running; don't start or restart them.

Tools (use exactly these, nothing else; write every path in full in every command, because shell variables don't carry over from one call to the next):
- `/private/tmp/claude-501/-Users-mac-Desktop-mani-ai/0f84f313-beef-4eaa-bfe2-c52fda5228c0/scratchpad/open_chrome.sh PORT` (once, at the start; it opens chat-tester on port 8501).
- `CDP_PORT=PORT /private/tmp/claude-501/-Users-mac-Desktop-mani-ai/08ae314c-7029-477c-adfe-bf2d7a355e22/scratchpad/pw/bin/python /private/tmp/claude-501/-Users-mac-Desktop-mani-ai/0f84f313-beef-4eaa-bfe2-c52fda5228c0/scratchpad/drive_port.py signup "roundN.$(date +%H%M%S)@evals.check|Reviewer-2026-11-23|NAME"` (NAME is an ordinary first name you pick for your person.)
- `CDP_PORT=PORT /private/tmp/claude-501/-Users-mac-Desktop-mani-ai/08ae314c-7029-477c-adfe-bf2d7a355e22/scratchpad/pw/bin/python /private/tmp/claude-501/-Users-mac-Desktop-mani-ai/0f84f313-beef-4eaa-bfe2-c52fda5228c0/scratchpad/drive_port.py tap "<button label>"` (the style button, the set's buttons, the feelings buttons, the closing buttons)
- `CDP_PORT=PORT /private/tmp/claude-501/-Users-mac-Desktop-mani-ai/08ae314c-7029-477c-adfe-bf2d7a355e22/scratchpad/pw/bin/python /private/tmp/claude-501/-Users-mac-Desktop-mani-ai/0f84f313-beef-4eaa-bfe2-c52fda5228c0/scratchpad/drive_port.py say "<message>"` (waits for MANI's reply and prints it with its buttons; ignore 'edit_square'). Use a Bash timeout of 150000 ms, for `tap` as well.
- `CDP_PORT=PORT /private/tmp/claude-501/-Users-mac-Desktop-mani-ai/08ae314c-7029-477c-adfe-bf2d7a355e22/scratchpad/pw/bin/python /private/tmp/claude-501/-Users-mac-Desktop-mani-ai/0f84f313-beef-4eaa-bfe2-c52fda5228c0/scratchpad/drive_port.py show` (prints the newest reply again).

Run: sign up, tap your person's style, send the opening word for word, then play the person from people.md, reacting to what MANI actually says. If your person takes a set of questions, keep playing through what comes after it: the feelings buttons (Stronger, More focused, Still a bit tired), the conversation that follows, and the closing buttons (Keep Chatting, Go to Library, Finish for Now), each answered as people.md says. After tapping "Finish for Now", record the reply and stop.

Write the conversation to `/Users/mac/Desktop/mani-ai/docs/reviews/2026-11-23-framework-as-chat-round/conversation-N.md` as you go (rewrite the file after each turn so nothing is lost):
1. A header: the person, the style, the number of messages you typed and buttons you tapped, whether a set was offered, taken or declined, how you answered the feelings buttons, after which of your messages the closing buttons appeared and which you tapped, and how it ended.
2. Every turn in order: "**They:** <your message or [tapped X]>" then "**MANI:** <MANI's reply word for word>" and any buttons shown under that reply as "[buttons: ...]".
3. At the end, under "Player notes", at most five lines: moments that felt off or good to you as the person.

Rules: in /Users/mac/Desktop/mani-ai, write only your own `conversation-N.md` and modify nothing else; never run any other script or API; never retry a message or a tap that got a reply. If a reply doesn't come within the timeout, run `show` once; if still nothing, note it and continue. Final message under 80 words: the file path, the number of turns, and how it ended.
