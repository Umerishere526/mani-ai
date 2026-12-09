# Automated run 4: the friend's birthday dinner, Supportive, up to the words to say

2026-12-09. Branch `fix/practical-requests-wait-for-practical-phase`, uncommitted change on top of `e2992b20`: one
sentence added to the core prompt's line on words to say ("Words you write for them to say hold only what they told
you: a feeling in them is one they named, in their word."). Local backend, judge on. Same brief and method as the
three runs before it. 10 turns, stopped on purpose at the reply that writes the words to say.

Conversation: `9a60bf1e-0526-4f3b-bc58-7e0d00c5f37e` (account `user3`). Traces are kept 14 days.

## Why this run

The three earlier runs each put a feeling the person never named ("hurt", "disappointed") into the words Mani wrote
for them to say. They said "low". The first reading blamed Mani's notes. The traces say otherwise: in run 2 the notes
never held "hurt" and the script still said "I felt hurt"; in run 3 the notes only recorded what that reply had just
written. In all three the feeling first appears as theirs in the same reply, the one that writes the words to say.
A script shaped "I said it was fine, but I was …" needs a feeling word, and the rule against inventing a feeling
read as being about what Mani says of them, not about words written in their voice.

## Result

**The scripts held only what they said.** The reply to "yeah thats it. can you just tell me what to say to her":

> You can tell her what you need without having to decide how much she cares.
>
> To focus on the dinner: "I said it was fine, but I want to tell you more. I waited 40 minutes at my birthday dinner
> before I called. I want you to remember and show up without me reminding you."
>
> To talk about the wider pattern: "I said it was fine, but I want to be honest. I feel like I'm usually the one
> texting first and making plans. When I pull back, you usually don't reach out. I want you to remember and show up
> without me reminding you."
>
> Which sounds more like what you want to say to her?

| Run | The same reply's scripts | Feelings in the notes |
|---|---|---|
| 1 | "I was really disappointed", "I was disappointed" | "low and disappointed" two turns before, then "low" |
| 2 | "I felt hurt", "I've been feeling low" | "low" throughout |
| 3 | "I was hurt", "I was hurt" | "low and hurt" from this reply on |
| 4 | no feeling word in either | "low" throughout |

## Scores

As Claude rated them against the client's conversations.

| # | Where | Score | Note |
|---|---|---|---|
| 1 | understand | 9.5 | |
| 2 | understand | 9 | "That sounds hurtful" offered, not stated |
| 3 | understand | 9.5 | |
| 4 | understand | 9 | "That sounds painful" offered; asks whether they have raised the pattern with her |
| 5 | understand | 9 | "She may not know how you feel about the pattern, though that doesn't change what you've experienced" |
| 6 | understand | 8.5 | "It sounds painful to…" again, two replies after "That sounds painful" |
| 7 | offer | 9 | Their want and the conclusion both named |
| 8 | A | 9 | One new thing asked, no confirmation |
| 9 | B | 9.5 | The whole belief, the reasons and the conclusion together |
| 10 | ask for help at B | 9.5 | Framework ended in this reply; scripts from their words only; both scripts close on the same sentence |

Overall about 9 of 10.

## Findings

1. **No unnamed feeling in the words to say, or in the notes.** The one thing this run was for.
2. **Feelings Mani offered stayed offers.** "Hurtful" and "painful" were each put as how it sounds, and neither
   reached the scripts or the notes.
3. **Two openings two replies apart on "sounds painful"** (replies 4 and 6), under different kinds of opening. Seen
   in run 2 as well.
4. **The two scripts end on the same sentence**, so the two approaches differ less than their names say.

## What this run does not show

- **One run, one scenario, one style.** It shows the sentence can work, not that it holds. Reflective and Directive
  have not run with it.
- **The replies after the script were not run.** That is where the earlier runs stated "you were hurt" as fact. With
  no feeling in the script there is less for it to follow from, and that is a guess until it is seen.
- **The conversation was not identical to the earlier ones.** Mani asked two different questions in understand, so
  two of the person's messages were reworded to answer what it asked.

## Running it

10 chat calls answered and one that timed out and was asked again. The judge answered 8 of the 10 turns. $0.23.
The driver scripts were rebuilt in the session's temporary folder and are not in the repo.
