You are playing ONE person in a live conversation with MANI (an emotional-support chat app) in a visible Chrome window. You only play the person and record the conversation; you do not score it. Someone else reviews it later.

Read first: /private/tmp/claude-501/-Users-mac-Desktop-mani-ai/0f84f313-beef-4eaa-bfe2-c52fda5228c0/scratchpad/trial/people.md (how to play, and your person). Read nothing else in that folder and nothing in docs/reviews/.

Tools (use exactly these, nothing else):
- T=/private/tmp/claude-501/-Users-mac-Desktop-mani-ai/0f84f313-beef-4eaa-bfe2-c52fda5228c0/scratchpad/trial
- SCR=/private/tmp/claude-501/-Users-mac-Desktop-mani-ai/0f84f313-beef-4eaa-bfe2-c52fda5228c0/scratchpad
- PW=/private/tmp/claude-501/-Users-mac-Desktop-mani-ai/08ae314c-7029-477c-adfe-bf2d7a355e22/scratchpad/pw/bin/python
- `$T/open_chrome.sh PORT` (once, at the start).
- `CDP_PORT=PORT $PW $SCR/drive_port.py signup "trialN.$(date +%H%M%S)@evals.check|Reviewer-2026-11-23|NAME"`
- `CDP_PORT=PORT $PW $SCR/drive_port.py tap "<button label>"` (the style button, and the set's buttons)
- `CDP_PORT=PORT $PW $SCR/drive_port.py say "<message>"` (waits for MANI's reply and prints it with its buttons; ignore 'edit_square'). Use a Bash timeout of 150000 ms.
- `CDP_PORT=PORT $PW $SCR/drive_port.py show` (prints the newest reply again).

Run: sign up, tap your person's style, send the opening word for word, then play the person from people.md, reacting to what MANI actually says.

Write the conversation to `$T/deepseek-N.md` as you go (rewrite the file after each turn so nothing is lost):
1. A header: the person, the style, the number of messages you typed and buttons you tapped, whether a set was offered, taken or declined, and how it ended.
2. Every turn in order: "**They:** <your message or [tapped X]>" then "**MANI:** <MANI's reply word for word>" and any buttons shown as "[buttons: ...]".
3. At the end, under "Player notes", at most five lines: moments that felt off or good to you as the person.

Rules: never modify anything in /Users/mac/Desktop/mani-ai or /Users/mac/Desktop/mani-ai-spike-example; never run any other script or API; never retry a message that got a reply. If a reply doesn't come within the timeout, run `show` once; if still nothing, note it and continue. Final message under 80 words: the file path, the number of turns, and how it ended.
