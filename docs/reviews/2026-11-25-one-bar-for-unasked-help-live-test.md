# Live test: one bar for help they didn't ask for, and Directive's two example lines

2026-11-25. Branch `feat/overseer-and-style-writers` at 4b1b8e0, prompts seeded, backend restarted. Five chats replayed
by tester agents through the chat-tester's own client:
- muhammad's birthday story (his wife's birthday falls on his investor meeting) in Directive, Supportive and
  Reflective;
- the friend and brother stories in Directive.

The person file for the birthday story is drawn from his two birthday chats. Testers adapted messages where Mani's
reply made them not fit.

One fresh reviewer read nine transcripts blind: the five above, plus four earlier ones (muhammad's own two birthday
chats, and the friend and brother Directive replays from before this change). Transcripts and the key:
`2026-11-25-one-bar-live-test/`. Full reading: [2026-11-25-one-bar-blind-reading.md](2026-11-25-one-bar-blind-reading.md).

## Scores and the pairs

| Story, style | Before | After | Verdict |
|---|---|---|---|
| birthday, Directive | 6 (muhammad's chat) | 6 | after is better |
| friend, Directive | 5 | 6 | after is better |
| brother, Directive | 6 | 5 | before is better |
| birthday, Reflective | 6 (muhammad's chat, cut off at reply 7) | 7 | after is better |
| birthday, Supportive | none | 5 | no baseline |

- **Birthday, Directive.**
  - Before: Mani gave advice at reply 4 on a guessed meaning and closed at reply 5.
  - After: no advice before the set. Mani asked "What would it mean to you if she was upset with you over this?", tested the belief against the time he forgot their anniversary, and he wrote E himself.
- **Friend, Directive.** After asks plainly what the friendship means and what he owes, and one reframe ("loyalty and covering may not be the same thing") does more than the earlier set. It offered the wrap-up three times and never examined the belief.
- **Brother, Directive.** After offered the set at reply 3, read his belief wrong ("saying no makes you a bad brother") and wrote E for him. Before listened longer.

## Findings

- **What the change aimed at moved in Directive.** In the birthday story, the first unasked help went from reply 4 to after the set. Directive asked what it meant to them before any help in two of three stories. Replies stayed short (24 to 35 words on average) with no runs of bare questions.
- **The brother replay went the other way:** an early offer, the wrong belief, and E written by Mani. This is the older problem of the set working on the wrong belief, which is still open.
- **A leading question comes from the framework file.** "What would it say / mean about you" appears at the B step in four Directive chats, before and after this change, and once in Supportive. Its source is ABCDE's B question list (`content/frameworks/abcde.md:136`, "What did it seem to say about you?"). The shared prompt lists that same form under Avoid. This is older than this change, and the file is the client's.
- **The set offer states the belief and its cost as fact, in Mani's words,** in most chats ("betrayal", "failed her as a husband"). This is older than this change.
- **Supportive (no baseline):**
  - long replies (62 words on average);
  - three "I wonder"s in a row;
  - details he never said;
  - ends with an order ("Go home tonight and say it").
  - The earlier Supportive replays scored 4 and 5, so nothing shows a change. But this one story is not proof either way.
- **Reflective after scored 7, the best of the nine.** It is repetitive ("two days at the office" four times).
- **E is in the person's words in five of six sets.**

## Caveats

- One reviewer and nine chats: this shows a direction, not a measurement.
- Testers adapted many messages once Mani went another way.
- muhammad's own Reflective birthday chat is unfinished, so its pair is not like for like.
