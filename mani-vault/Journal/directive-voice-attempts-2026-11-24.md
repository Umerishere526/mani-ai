---
summary: "What was tried on 2026-11-23 and 24 to make Directive sound like a person who hears them, what failed, and what is in force now: muhammad's own Directive file, scored by a reviewer calibrated against his feedback."
failed:
  - "Tried Claude writing Directive's example lines itself (7f59c35: 'What part feels weirdest?', 'When does it hit hardest?'); failed because the model copied their shape into 'What's the idiot part about for you?' and 'How did you find out?', which no person says, and Claude scored them well against its own checklist"
  - "Tried two whole example conversations with each MANI line labelled by its move, plus a 'say more than you ask' rule; failed because the blind reviewer preferred the file without them on the fair scenario (about 6 against 5.5), the scenario matching an example just recited its lines, and every reply still ended in a question (24 of 24)"
  - "Tried code telling Directive to ask nothing after two replies that asked (question pacing, counted by code); failed because the quiet replies retold the person's words, the 'hands their words back' mistake, and the blind reviewer preferred the version without it in both scenarios; muhammad also ruled it mixed Reflective's way of working into Directive from shared code"
---
> Superseded 2026-11-24 — see [[one-root-three-voices-2026-11-24]] (the "In force now" paragraph: muhammad's Directive file is now the backbone of the shared prompt `mani-chat.md`, and its wording is in `voice-directive.md`)

2026-11-24

# Directive's voice: what was tried

muhammad's verdict on the Directive chats: the replies don't talk like a person, feelings are never stayed with, and
the belief is told, not examined. "Directive does not mean moving quickly through the cadence. It means clear,
concise and focused, without sounding cold, abrupt, transactional or interrogative."

**In force now:** muhammad's own rewrite of the Directive file (a127610, written with ChatGPT), plus the safety
section word for word, the stage lines, never asking "how could you test it", no exercises of Mani's own, the client's
definition and never saying "set" to the person. Two plain examples from the reviewed coworker chat sit in its 3.5
and 4.4 (ccb592d). The chat tries Crusoe first and DeepInfra only when Crusoe fails (17385d1).

**How to judge a change:** a fresh reviewer that first scores muhammad's calibration chat close to his own verdict,
then scores replays blind, with "would a thoughtful, plain-spoken person say this?" as its first test. Claude's own
scores ran one to two points high and passed lines muhammad rejected. See [[a-target-and-a-calibrated-reviewer-2026-11-23]].

**What still holds:** the model copies examples more than it follows rules
([[the-model-copies-the-examples-2026-11-23]]), so an example that shows a rule shapes replies more than the rule
does, and an example taken from the scenario under test only proves the model can recite it.

**Still open after these attempts:** every Directive reply ends in a question; told conclusions at the offer and at
D; buttons that guess things the person never said. Related: [[natural-language-is-the-models-habit-2026-11-23]].
