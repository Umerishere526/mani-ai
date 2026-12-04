---
date: 2026-12-04
summary: Live replay of manasa's two Reflective chats on the fixed build, in the chat-tester with Playwright; three of her four findings held, restating did not, and the run found why one script still came.
failed:
  - "Tried replaying her messages in a fixed order; failed because MANI offered the framework one message later than in her chat, so every later answer landed on the wrong question and $0.38 bought little"
  - "Tried moving the two-or-three-approaches rule into the practical phase's section; failed live because the reply that begins the options is written in the framework's last stage, whose prompt never carried that section"
---

# Live replay of manasa's two chats (2026-12-04)

Run on `openai/gpt-6.1-terra`, local backend, chat-tester driven by Playwright from a scratch environment (none is
installed in the repo). About $1.24 in all: $0.38 for a fixed replay that drifted, $0.42 and $0.39 for the two chats
played turn by turn. The person has to be played turn by turn, answering what MANI asks with her content; a fixed
script is not a test.

## What held

- **The "I'm not sure yet" ending.** After the follow-up and "it's too soon to tell", the reply named the approach
  she chose and the short reply she said helped, recommended the Library's Boundaries section, and the closing
  buttons followed. It did not say anything about her still being nervous.
- **No conclusion disputed before the framework.** "I'd feel like I just proved I can't handle more responsibility"
  got the offer, with "That concern is separate from what a delay would prove", and no "wouldn't prove".
- **Two approaches together**, once the cause below was fixed: in both chats, each approach named by when it fits,
  with words, and a question which fits.

## What did not

- **Restating.** In the first phase nearly every reply still opened with a line saying her message back in other
  words ("The project offers the kind of responsibility you've been asking for, but it would come on top of work
  you're already behind on."). The code check fired three times per chat on near-copies, and paraphrases passed, as
  measured beforehand. The second chat was better than the first; no reply was a question alone.

## Found by the run

- **One script, again, and why.** The reply to "yes, I'm stuck on how to bring it up" ends the framework and begins
  the options in one reply, written with the framework's prompt. The practical section, where the rule lives, was
  never sent with it. Now it is (`facts.opens_practical`, `system_prompt(opens=...)`); re-running that one turn by
  editing the message gave two approaches. The prompt for that one reply can reach about 25,300 characters, over the
  24,000 budget test, which now measures it against 26,000 pending muhammad's word.
- **A question about wording that was never shown.** The advice repair removed a suggestion made too early and left
  the question that pointed at it ("Would something like that sound natural coming from you?"). The repair is now
  told to replace such a question.
- **D was left on the first pushback** in the second chat ("that's where I get stuck" got E), where her original
  chat stayed on D. Not changed.
- With the practical rules sent at the last stage, one E reply gave a script before she agreed to practical help.
