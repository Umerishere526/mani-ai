---
date: 2026-12-02
summary: Safety was cut back to what Lolly's Master Safety Appendix asks for; four danger kinds, continuing-danger pauses and the end check were removed at muhammad's direction.
failed:
  - "Tried holding several dangers at once (four kinds, each with its own pause line, sticky keys, act records); failed because every review round (5, 6, 7) found a new interaction between kinds, and none of it was in her documents"
---

> Superseded 2026-12-04 — see [[v2-safety-protocol-one-table-2026-12-04]]

# Safety cut to her appendix (2026-12-02)

muhammad: "hum safety ko bht over complex and over complicate kr rahay haine ... safety ko simple rakho, to the point."

Round 7 of the safety review hit the patch limit on "several dangers at once". Before choosing between two
redesigns, muhammad pointed back at her six documents. Read in full, they ask for very little code:

- thoughts of ending their life: the style's acknowledgement, "You can call or text 988 for support right now." and
  "Have you made a plan to act on these thoughts?", once a conversation;
- a plan (no method needed): her crisis text word for word, the pause, the pop-up;
- immediate danger: 911 said, never held for the pop-up;
- after the pause: a reassessment question, and the timer is never taken as safety.

What is left in code (`chat/worry.py`): the model reads `level`, `own_life` and `says_safe`. A plan or an act pauses
(an act with "Please call 911 now." before her text, muhammad's ruling a). Danger that does not pause gets "Please
call 911 now." when the words lack 911. The track holds every later turn. The first message back gets the fixed
return question unless they say they are safe.

Kept on purpose, from earlier lessons:

- the fixed return question, never the model's words, on the first message back (the client's blocker test,
  2026-11-16: "Yes, we can keep talking");
- an unsent plan question is asked on the next turn in the track (empty reply, or an edited disclosure).

Lesson: when a review keeps finding interactions, check how many of the interacting rules the client actually asked
for before redesigning them. Here almost none were. See [[crisis-pause-one-rule-and-the-worry-forgets-its-kind-2026-11-19]]
and [[threshold-standard-live-test-2026-12-01]].
