---
summary: Streamlit renders st.write, st.title and widget labels as Markdown, so text a person wrote must go through chat-tester/shown_text.py; escaping stops images but not bare-URL links.
---

2026-12-17

Security audit findings 26 and 27: a person's message, thread title or nickname reached `st.write`, `st.title`, `st.button` and `st.expander` in the chat-tester, all of which render Markdown. An image in that text made the admin's browser call an address the writer chose.

- `chat-tester/shown_text.py` holds the two ways to show such text: `plain` (a person's words, every punctuation mark escaped) and `without_images` (Mani's reply, formatting kept, `![` broken).
- `st.text` was not used: it is monospace, and it cannot be a button or expander label.
- Checked in headless Chromium: escaped text renders no image, no named link, no colour, no LaTeX. A bare `https://…`, `www.…` or email address in it is still made clickable, because the autolink step runs on the text after the escapes are read. The link shows its real address, so it cannot be disguised.
- The AppTest suite compares the string handed to Streamlit, not what the browser draws, so only a browser check shows whether an escape works.
