---
summary: 2026-11-25, mani.md sorted into conversation order with a "Before you write" step; what the prompts lacked (vague and unclear replies, help, relevance of a question, asking again, a varied lead-in) and that none of it is measured yet
---

2026-11-25

Root cause behind Manasa's four chats and the day's evals: the prompt said what a reply should contain and never said
to first judge what the person just did and where the conversation stands, so every message got the same treatment
(say it back, add an insight, ask). The rules for special moments were single bullets spread through "How you listen".

What `mani.md` has now, in order: the steps of a conversation (arrive, what happened, what it does, what it means, the
core, the offer, the set, after the set); "Before you write", one entry per kind of message; "Giving help" as its own
section; "After the set" as its own section. Safety, the set's stages and the fields kept their wording.

| Area | Was there | Added |
|---|---|---|
| Judging their message | `question.latest` | The "Before you write" step and its kinds |
| Vague replies | Only inside a set | Open chat: no repeat, one real moment or possibilities, stop after two |
| Replies that cannot be followed | Nothing | Never guess; answer the clear part; ask once |
| Giving help | Refused until a set finished | Never a bare no, never refused twice; help after a declined set |
| A question worth asking | Five jobs | In the chat already? Would it change the reply? Does it follow? |
| Asking again | "Never ask again" | Say what you have, then ask the narrower thing |
| How far to go | "Explored as far as it goes" | Stop when answers shorten or repeat; no thread they did not raise |
| Lead-in | One formula, one example per style | Fresh each time, what they would do together, only a belief in their words |
| Notes | What is happening, the core, what they want | The main thing in their words, the step, what is still unknown |

- muhammad asked for no eval run in this pass. The evaluation is still the gate before this ships; `run_eval.py --only
  <case id>` runs chosen cases in about two minutes.
- `mani.md` grew to about 5,600 words. Watch reply time and cost on the next run.
- The correction line was moved, not changed: three edits to it on 2026-11-25 could not be told apart from noise.
- Later the same day: each style's `fields.py` gained the `latest` labels `vague`, `unclear`, `asks_for_help` and
  `good_news`, so a trace shows how the message was read; Directive was rewritten as a reply built sentence by
  sentence; Supportive got the same flow as Reflective; Manasa's four emails were filed as R125 to R134.

See [[manasa-reflective-feedback-2026-11-25]], [[styles-separated-into-their-own-files-2026-11-24]].

Later still (muhammad): the model, not code, judges each turn whether to push, ask, give, stay or help, from how the
person is responding and the situation they are in. `mani.md` gained "Your picture of them" (the notes are now that
picture, up to 200 words) and "Push, ask, give or stay" (signs to hold back, signs they are ready, hold back when they
disagree; the cadence says what comes next, their responses say whether now). Each style's `fields.py` has
`question.move`, which the trace shows. Code reads none of it. Not measured.

Help with words, measured on the targeted cases: "never a bare no, do what you can now" alone made the model draft the
email on a first ask (0 of 3). Adding "on a first ask, don't write" flipped it: after a declined set it then refused
(0 of 3), because the bullets were read in order and the first one won. Written as one ordered decision (write now if
asked before, declined or finished; otherwise a first ask), all five help cases and the vague-reply case passed 3 of 3.
The full eval has not run on it.

Audit after muhammad's own test got stuck (Directive, the work trip and the birthday, 2026-11-25). Rules that pushed the
conversation forward against the person: the question-run fact's escape "unless its question moves them a step on"
(added in e1ca877, not on main; the model took it on every turn), the `step` job toward the core and the set with no
condition, Directive's "each reply moves one step on", and two of my own from that morning, the map's "know which step
you are on" and the notes keeping "which step you are on", which turned into a plan in the notes ("Next: the belief
and a possible set"). All changed: the brake has no escape, `step` only on a push and never after "I don't know",
the map is not a plan, the notes keep how they are now, and no question asks them to predict someone else. Measured:
with the brake firing, Directive asked no question 5 of 5; without it, Directive still ended on a question 5 of 5, and
replies still repeat an earlier point in most samples.

muhammad did not remember setting "after a run of questions, give something and ask nothing": it came in with the
question engine (e1ca877) and was written into Decisions in force under his name. His rule (2026-11-25): Mani keeps
leading, so after a run of questions or "I don't know", every style, Directive included, offers two or three
possibilities from what was said and asks which is closest. Directive's pick-from-several ban (R117) is set aside for
those moments only, recorded as a conflict. Measured on the stuck chat: replies now lead with possibilities, but most
still open by repeating an earlier point ("it's all in your head").

Repetition (muhammad: never tell them a point again unless they bring it up): "say each point once" in the prompt and
"what you have already said back" in the notes never held. Now each reply names its `point`, the thread record keeps
the last 12 (`record.POINTS`), and each style's facts list them with "never make any of them again unless their latest
message brings it up". On the stuck work-trip chat the opener that repeated "it's all in your head" in 4 to 5 of 5
samples went away (9 of 10 passed). Not fixed by it: Directive saying the person's own words back (directive-short
2 of 5), and describing a vague "everything" back (vague-reply 2 of 5).

Offer rule against the highlight, and readiness (muhammad: feeling words only as a pick list they choose; the chat decides
it is time to offer from what they said, and may ask about a point it can work out). The 3rd-message cases failed because the
highlight's pick list was read as "a set of options": the judge now fails only an offer of the set, and `mani.md` says possible
readings are not an offer (5 of 5, both styles). Highlight length is one number: the prompt says about 120 to 200 words, the
check floor is 80; the judge passed 8 of 9 replies at 56 to 142 words. A first readiness rule ("check four things before you
offer, including what they want") made `rule-lead-in` fail 0 of 5, because the person had already confirmed the core; it now
applies before the core is said back, and once they take it up the offer is never held back for it (lead-in 5 of 5, the new
`rule-asks-derived-point` 5 of 5). Hard words per 100 replies in the report: 0.0. Open: Directive's possibilities still say "fear"
and open by repeating a point (dont-know cases 2 of 5 under the stricter judge).
