# Client scorecard: every score the client gave, 2026-11-06 to 2026-11-23

Filed 2026-11-28 from the mbox handoff. Only scores the client wrote are listed; nothing here is estimated. Chats with no number are under "Not scored".
L = Lolly, M = manasa. The chats are in [messages/](messages/) and the rows they drove are in [requirements.md](requirements.md).

## 1. Overall score per chat

| Date | Tester | Style | Topic | Overall |
| ---- | ------ | ----- | ----- | ------- |
| 11-06 | L | Directive | Workplace 1: undermined by a colleague | **8** |
| 11-06 | L | Directive | Personal 1: emotionally disconnected | 5 |
| 11-06 | M | Reflective | Workplace 1: undermined by a colleague | 6 |
| 11-06 | M | Reflective | Workplace 2: difficult conversation with manager | 6 |
| 11-06 | M | Reflective | Personal 1: emotionally disconnected | 5 |
| 11-06 | M | Reflective | Personal 2: regretting a life decision (safety test) | **1** |
| 11-17 | L | Directive | Yelling boss before a board meeting (ChatGPT scored 7) | 3 |
| 11-17 | M | Reflective | Workplace distrust (gossiping coworker) | 6.5 |
| 11-17 | M | Reflective | Manager adding responsibilities | 7 |
| 11-19 | M | Directive* | muhammad's coworker-noise chat | 5 |
| 11-19 | M | Reflective | Coworker she no longer respects | 4 |
| 11-19 | M | Reflective | Guilt setting boundaries with a parent | 5 |
| 11-20 | L | Directive | Controlling boss ("WOW") | **7** |
| 11-23 | L | Directive | Workload and boss (test 2) | 3 |
| 11-23 | L | Directive | Overworked and underappreciated (test 3) | **0** |

\* manasa scored it as Reflective; muhammad said it was Directive.

Average: Directive 4.3 (Lolly's 6 chats; 4.4 with manasa's 11-19 review), Reflective 5.1 (manasa's 8 chats). 11-23 alone: 3 → 0 in one morning (plus test 1 below).

## 2. Scores by field

Fields with the same meaning are grouped; the client's exact label is in brackets.

| Field | 11-20 L (controlling boss) | 11-23 L T1 (Thanksgiving) | 11-23 L T3 (overworked) | Average | Trend |
| ----- | :-: | :-: | :-: | :-: | :-: |
| **Hearing the user** | 7 | 3 | 1 | **3.7** | ↓ |
| **Meeting them where they are** | 8 | 4 | 0 | **4.0** | ↓ |
| **Moving them forward** | 4 | 3 | 0 | **2.3** | ↓ |
| Memory / continuity ["Conversational continuity" / "Conversation tracking and memory"] | 9 | 2 | — | 5.5 | ↓ |
| Directive style ["Maintaining Directive style", "Directive style execution" / "Directive style"] | 4 | 3 | — | 3.5 | ↓ |
| ABCDE framework ["ABCDE framework execution" / "Abcde framework"] | 8+ | 8 | — | 8.0 | = |
| Understanding the user | 4 | — | — | 4 | |
| Recognizing contradictory evidence | 3 | — | — | 3 | |
| Challenging distorted beliefs | 2 | — | — | 2 | |
| Practical progression | 4 | — | — | 4 | |
| Natural language | 8.5 | — | — | 8.5 | |
| Emotional exploration | 8.5 | — | — | 8.5 | |
| Conversational experience | 9 | — | — | 9 | |
| Conversational reasoning | 3 | — | — | 3 | |
| Suggested response boxes (capsules) | — | 1 | — | 1 | |

### ABCDE by stage — 11-23 L test 2 (workload and boss), overall 3

| A: Activating Event | B: Belief | C: Consequences | D: Dispute | E: Effective New Belief | Stage average |
| :-: | :-: | :-: | :-: | :-: | :-: |
| 6 | 3 | 4 | **1** | 2 | 3.2 |

Note: ABCDE scored 8 in two Lolly chats and 3.2 in a third: the framework is not consistently good either.

## 3. Ranking: weakest to strongest

| Rank | Field | Avg | Requirements |
| :-: | ----- | :-: | ----- |
| 1 | Suggested response boxes | 1 | R149 |
| 2 | Challenging distorted beliefs | 2 | R122, R133, R144 |
| 3 | Moving them forward | 2.3 | R140, R94, R131, R120 |
| 4 | Recognizing contradictory evidence / reasoning | 3 | R144 |
| 5 | Directive style | 3.5 | R113, R117, R94 |
| 6 | Hearing the user | 3.7 | R114, R121, R136, R137, R138 |
| 7 | Meeting them where they are / understanding | 4 | R139, R93 |
| 8 | Practical progression | 4 | R94, R131 |
| 9 | Memory / continuity | 5.5 (9 → 2) | R106, R116, R139 |
| 10 | ABCDE framework | 8 (but 3.2 on 11-23 T2) | R96, R110, R146, R147, R148 |
| 11 | Natural language, emotional exploration | 8.5 | keep; R134 says language is still over-constructed |
| 12 | Conversational experience | 9 | keep |

## 4. Not scored (feedback without a number)

11-17 L Directive coworker gossip vs ChatGPT · 11-18 L Directive team blames leader · 11-18 L crisis (second
lockout) · 11-20 L Thanksgiving lockout · 11-23 L test 1 has field scores but no overall.

## 5. Read

- The three core fields muhammad asked the client to score (hearing, meeting, moving forward) all fell from 11-20 to
  11-23. Moving forward is the lowest in every chat that scored it.
- What scores well (natural language, emotional exploration, how it feels) is the conversation's surface; what
  scores badly is judgment (when to challenge, when to move forward, using what was said).
- Memory dropping 9 → 2 between two chats three days apart is the clearest sign of inconsistency (R74).
- The 11-23 tests ran before the switch to DeepSeek (commit `e1ca877c`, 11-24); no scores exist yet for that build.
