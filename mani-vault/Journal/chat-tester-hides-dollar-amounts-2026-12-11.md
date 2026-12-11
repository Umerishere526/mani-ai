---
type: journal
date: 2026-12-11
apps: [chat-tester]
tags: [journal, chat-tester, streamlit, display]
summary: "The chat-tester shows a reply with two dollar amounts without the dollar signs, because st.write reads the text between two $ as a formula. MANI's reply is correct; only the tester's display is wrong. Not fixed."
---

2026-12-11

In a Directive test chat MANI wrote "We agreed to decide anything over $50,000 together. The new hire's $90,000 salary was decided without me." The trace (`raw_reply.text`) holds both dollar signs. The chat-tester page showed "over 50,000 together. The new hire's 90,000 salary".

Cause, not yet confirmed by a fix: `chat-tester/app.py` and `chat-tester/admin_view.py` show a message with `st.write`, which renders Markdown, and Streamlit's Markdown treats text between two `$` as a formula. A reply with one dollar amount showed correctly in the same chat ("decisions over $50,000 in writing"), which fits that cause.

What it means for testing: when a reply holds two money amounts, read the trace before judging the reply's wording. The mobile and web apps do not use Streamlit and are not affected.

Not fixed: it was outside the task (testing two prompt wordings). The fix belongs in the tester's display of a message, and the Streamlit docs should be checked first for the supported way to show text without formulas.

Related: [[automated-chat-run-in-visible-chrome-2026-12-09]]
