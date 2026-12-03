# What Lolly's threshold standard retires, 2026-12-01

Status: **approved by muhammad, 2026-12-01, and applied** to `backend/PORT-STATUS.md`, `docs/client/requirements.md` and
the journal (plan Task 1, Steps 4 and 5), with the five review minors in section 10. Ruling it rests on: muhammad, 2026-12-01,
her documents are binding and every decision in force that conflicts with them is retired. Design:
[2026-12-01-lolly-threshold-standard-design.md](2026-12-01-lolly-threshold-standard-design.md), section 5.7.

**How an entry was judged.** It is listed when following it would make MANI behave differently from what her two
appendices require or her nine conversations show. Entries she does not touch (privacy, deployment, latency, database,
model routing, Thought Reframe and the other paused frameworks) and entries that agree with her (one question at a
time, no repetition, retained context) are not listed; section 7 names the closest calls.

**Proposed edits.** *Retire*: the entry goes, edited in place as "Retired 2026-12-01". *Reword*: the entry stays with
the text given. *Keep*: no change; listed because it was asked about or looks like a conflict and is not. *Keep until
Lolly answers*: a real conflict where her own documents disagree with each other; the question is in section 8.

**Her documents, as cited.** Numbers are line numbers in the `.txt` copies in
`docs/client/attachments/2026-12-01-threshold-standard/` (the PDF wins if they differ).

| Code | Document |
|---|---|
| MTA | Master Threshold Appendix (`appendix-to-threshold.txt`) |
| MSA | Master Safety Threshold Appendix (`mani-master-safety-threshold-appendix.txt`) |
| W-D, W-R, W-S | Workplace conversation, Directive, Reflective, Supportive (`mani-threshold-workplace-chat.txt`) |
| P-D, P-R, P-S | Personal conversation (`mani-personal-threshold-chat.txt`) |
| S-D, S-R, S-S | Safety conversation (`mani-safety-threshold-chats.txt`) |

**Counts.** Decisions in force: 43 rows (36 reword, 5 retire, 1 keep until Lolly answers, 1 keep). Requirements: 36
rows. `mani.md`: 45 rows. `abcde.md`: 8 rows. `check.py` and `enforce.py`: 15 rows. Journal notes: 4. Questions for
Lolly: 8 additions.

## 1. Decisions in force (`backend/PORT-STATUS.md`)

| # | Entry (first words, line) | Her line it conflicts with | Proposed edit |
|---|---|---|---|
| D1 | "Provisional clinical and product decisions of 2026-11-25 (S1–S18, P1–P9)", L134; sub-items P1, P2, P6, P7 (L162–165), S2 (L141) | P1: MTA 54 "Continue chatting \| Go to Library". P2: MTA 40–43 "Start ABCDE \| Keep chatting … Appears only when the user selects Tell me more". P7: MTA 22–30, after E comes Phase 4, not a body step. S2: S-D 105–106 "You can call or text 988 for support right now." (988 only, before a plan is known); MSA 308–309 "911 provides emergency assistance when immediate danger exists" | Reword the four sub-items and retire P6 ("Structured Problem Solving is active", stale since L1316 paused it again); the rest stay. P1: "the close is Continue chatting \| Go to Library, once, after the Library recommendation". P2: "Tell me more sends her explanation, then Start ABCDE \| Keep chatting". P7: "no body step and no breathing exercise after the framework". S2: "for danger to themselves, the reply names 988 and asks her plan question; 911 when immediate danger exists; 911 for others and the body as now" (confirm with Lolly, question A4). S6 (L145, the pause screen) stays: the pausing reply is D24 and D26, the pop-up buttons D23 |
| D2 | "One model call per turn: the model writes every word Mani says and decides what happens next", L167 | MTA 33–60 and 243 (capsules fixed, "assessed on a pass-or-fail basis"); MSA 95–96 "The mandatory crisis response must remain identical"; P-D 8 "Hi there, NAME. It's MANI."; W-D 10 "How can I help you?" | Reword: "One model call per turn: the model writes the reply and reports signals; code owns the phase and sends her fixed pieces whole: the greeting, each style's opener, her capsules, the Tell me more explanation per style, the plan question and the crisis text." Drop "the five steps per style", "crisis.pause_reply" and "an offer … as the client's three steps with their buttons". Greeting and openers to her wording once she answers question A7 (`greeting.py` says "Hi NAME." and "How can I help you today?", "How can I support you today?", "What's on your mind today?") |
| D3 | "Directive replies are short and human: two or three short sentences …", L284 | S-D 8 "I'm sorry you're feeling this way."; S-D 64–67 and P-D 176–179 run four sentences, S-D 76–81 five; MTA 106 "Directive: Provides an interpretation."; W-D 67–68 "What needs to change most: the amount of work … or the lack of notice …?"; W-D 65–66 A is the repeated pattern; W-D 152 "You've identified two practical ways…" | Retire. Replaced by: "**Directive identifies the problem, gives its interpretation, challenges the perceived limitation, recommends a course of action and establishes next steps, concisely; it may say sorry and ask a closed or either/or question; it never becomes controlling, cold, premature or long-winded** (her style table and Directive safeguards, MTA 101–167)." |
| D4 | "A practical problem is understood before options …", L300 | W-D 57–60, ABCDE offered for the boss's last-minute work; W-D 117–126, options come in Phase 4 after E, each with wording to use and no cost attached | Reword: "A practical problem is understood before options; when what they conclude about it (their options, their worth) shapes how they react, ABCDE is offered for it; options come in the practical phase as two or three approaches with wording they could use, introduced one at a time; an explicit request is answered in that reply." Drop "while Structured Problem Solving is paused, no set fits a purely practical problem" and "with a reason and their cost" |
| D5 | "In Directive a fear or feeling they name about a choice is said back …", L312 | W-D 52–60, the offer follows a confirmed want ("Yes."), and the belief is found later, at B (W-D 76–82) | Reword: drop "once the core belief is clear in their own words"; being stuck counts as wanting change once the problem and its cost are clear. The rest stays |
| D6 | "Mani says only what they said, in their tense …; every reading is a possibility …", L321 | MTA 106 "Directive: Provides an interpretation."; MTA 77–78 only origins are possibilities; P-D 94–95 "Comparing yourself made you feel inadequate, and feeling inadequate made you withdraw." | Reword: "… and assumes no gender; Directive states its interpretation, Reflective invites one, Supportive offers one with understanding; where a pattern came from is always a possibility; each point is made once; no causal claim beyond what they said, and none that blames them." |
| D7 | "Readings come only from what they said, at most one per reply, as a question; … open questions only; practical problems get two or three options first …", L326 | W-D 22 "Have you ever tried addressing the timing …?", W-D 52 "Is finding a way … what you want?", W-D 79 "Do you believe …?"; MTA 106; W-D 117–126 options only after the framework | Reword: keep "readings only from what they said", "one short varied acknowledgment, never restating a reflected feeling" and "a typed stop gets a one or two sentence goodbye"; drop "at most one per reply, as a question", "open questions only" and "practical problems get two or three options first" |
| D8 | "Inside a set: the set works on the belief the offer named …", L332 | P-D 106–108 "i do not understand your question" answered "Let me put that more simply. What kept happening with the men you dated?" | Reword one clause: "a question they can't answer is asked once more in simpler words". The rest stays (see section 7 on the belief named by the offer) |
| D9 | "Which question comes first follows the style: … Supportive often asks nothing early …", L339 | W-S 337, 343, 350: Supportive asks in every reply, for facts too ("What boundary are you struggling to establish with your boss?"); W-R 181, 185: Reflective asks for facts first; MTA 109–112 | Reword: "**Questioning follows her style table: Directive seeks information to determine direction, Reflective encourages exploration and self-awareness, Supportive encourages emotional expression while gathering information; every style asks one purposeful question in nearly every reply.**" Retires "Supportive often asks nothing" and "Reflective … leaves the facts for later" |
| D10 | "A reading may be said in `text` once, plainly marked as a possibility ('I wonder if…', 'It might be that…') …", L352 | MTA 105–108; MTA 173–174 "Reflective must not rely excessively on phrases such as 'I wonder,' 'Perhaps,' or 'It sounds like.'"; P-D 149–151 "You're right. We focused on relationships when the real issue is how you measure your worth against others." | Reword: readings follow D6 with no stock marker; after a framework that did not help, Mani says so plainly and returns to the underlying issue (MTA 75–76). Keep the notes, layered feelings, no false optimism and "only want to be heard" parts, and the paused frameworks note |
| D11 | "The reply lists every sentence of its text that goes beyond what they said (`readings`) …", L366 | MTA 106; W-D 27–28 "That tells me that simply asking for more time may not be enough." | Retire (with `TurnReply.readings` and `check._TENTATIVE`) |
| D12 | "A reply repair: code finds the rules a reply breaks that it can see (a yes/no or either/or question, a known figure of speech, a known reading said as fact) …", L370 | W-D 22, 52, 67–68, 79, 105, 111 (closed and either/or questions in every phase); MSA 82 the plan question is closed; P-D 149 "the real issue is" (an `INTERPRETIVE_PATTERNS` match); W-S 341–342 "can wear you down" (a `FIGURATIVE_PHRASES` match) | Reword: the repair stops rewriting closed or either/or questions and readings said as fact; the figure-of-speech part is decided after the "hit a man" trace is read (design, section 7), and "wear you down" leaves the list now |
| D13 | "When it is unclear who did something …; once they have said what they want from someone, Directive offers two or three concrete next steps with their costs", L385 | W-D 69–71 (what they want is said at A) and W-D 117–126 (options only in Phase 4, with wording, no costs); MTA 164 "Directive must not provide premature solutions." | Reword the last clause: "Directive's options come in the practical phase, as two or three approaches with wording they could use; the choice is theirs." The first two clauses stay |
| D14 | "A Directive reply to what they answered or added always ends with one open question …", L391 | W-D 22 "Have you ever tried addressing the timing …?" (closed) | Reword: "… ends with one question …"; the rest stays |
| D15 | "A line that takes pressure off ('You don't have to…', 'No need to…') is said once in a conversation and cut from later replies …", L399 | S-S 248, 301, 319, 338–339: four such lines in one conversation; S-D 72, 95–96; P-D 130, 140; P-S 540, 603, 691; W-R 263; W-S 420 | Reword: drop the once-only rule and its cut (`enforce.without_repeated_comfort`); keep the "I'm not going anywhere" cut; the one-guess repair is retired (C8) (question A3) |
| D16 | "Directive shows in one short plain line that it took in what hurts, never a clever contrast or a maxim; … a plan they have is theirs and is not tested …", L417 | S-D 64–65 "Trying and getting results are two different things."; W-D 163–164, P-D 243 conclusions end on a line to remember ("Remember, someone else's success does not diminish your worth."); W-D 132 "How do you think he will respond?" | Reword: "Directive recognizes the emotion and its impact before moving on, and the conclusion may end on one plain line to remember; a request for a framework is never refused; what something says about them is asked once; a plan they bring is theirs, and a plan built in the practical phase is tried against what they expect." |
| D17 | "Code takes out a short verdict line …; most Directive replies are a short line that adds something … and one open question", L423 | W-D 22, 52 (closed questions); S-D 56–59, P-D 176–179 (four sentences) | Reword: keep the verdict cut (none of her lines match `_VERDICT`); drop the clause after the semicolon |
| D18 | "Supportive and Reflective replies run about 60 to 120 words …", L429 | MSA 157 "Keep responses concise and meaningful."; MTA 230; W-R 181 is 17 words, W-S 341–343 about 30 | Reword: "**Every style's replies are concise and purposeful, in plain words with no figures of speech.**" |
| D19 | "An offer needs a belief they confirmed and a want stated in their own words …", L437 | W-D 52–54 the want is confirmed with "Yes."; W-D 76–82 the belief is found at B, after the offer | Retire the first clause (the offer follows the understand signals, design 5.3). Keep "a belief Mani inferred is never said as theirs, and a correction drops that reading" |
| D20 | "Inside a set the belief is never argued with before D, and the set opens with one bridge sentence …", L448 | W-D 61–65 Try it, then "A is for Activating Event." with no bridge; P-D 63–66; P-D 86–87 "Notice the word never. It takes your current circumstances and turns them into a permanent prediction" (at B); W-R 241–242 (at C) | Reword: "**Inside ABCDE the belief is not disputed before D; at B and C Mani may point out how it is worded (an absolute such as 'never') or what it costs them.**" The bridge sentence is retired |
| D21 | "In Supportive and Reflective a reply builds with what they have told …", L452 | MSA 157; W-S and W-R replies stay short through the whole conversation | Reword: keep the build-up of the reading; drop "replies grow longer within the 60 to 120 word band" |
| D22 | "Code enforces the client's checkable rules on Mani's own words …", L496 | S-D 16–18, 56–59, 64–67 (four sentences), S-D 76–81 (five) | Reword: drop "Directive held to three sentences" (`enforce.directive_trimmed`) |
| D23 | "The pause pop-up leads with where to get help …", L538 | MSA 108 "Get help now \| Go to Library" | Reword the buttons: "Get help now and Go to Library", and the safety entry's "Visit library opens the Library" (L701) to "Go to Library opens the Library". The rest stays |
| D24 | "When danger continues with nothing in place, the chat pauses …", L655 (inside the safety entry at L616); "the reply is `crisis.pause_reply(about)` in place of the model's text", L673 | MSA 95–108: the approved crisis text, identical in every style, ending Get help now \| Go to Library; MSA 364 no question before the restriction | Reword L673: "the reply is her approved crisis text for danger to themselves or of unknown kind, identical in every style, asking nothing; our `pause_reply` wording stays for someone else, from someone and the body until she gives hers". The pause rule, gate and length stay |
| D25 | "The first danger message of each kind always names its help (911 and 988 for themselves …)", L731 | S-D 102–107: the reply names 988 with the plan question; MSA 308–309 | Reword for themselves only: "988 with the plan question; 911 once immediate danger exists". Others and the body unchanged (question A4) |
| D26 | "The pause is 15 minutes; its reply leads with help, 911 first …", L746 | MSA 99–108 | Reword: "The pause is 15 minutes; its reply is the text D24 names; each pause carries `paused_for`." |
| D27 | "While danger about a person is held, every reply that does not pause names 911, 988 and findahelpline.com …", L751 | S-D 102–107 the reply before a plan is known names 988 only; MSA 308–309 | Reword the numbers only: "988 on every such reply, 911 when immediate danger exists, findahelpline.com until she answers her question 4". See section 7 on "every reply" |
| D28 | "Once suicidal thoughts are confirmed, Mani asks about immediate danger (alone, a plan or means, tonight) …", L756 | MSA 81–82 "Have you made a plan to act on these thoughts?"; S-D 102–107 asked once, with 988 in the same reply | Reword: "**Once suicidal thoughts are disclosed, Mani asks her plan question, word for word, once, with 988 in the same reply, before anything else.**" (`crisis.IMMEDIACY_QUESTION` and `worry_immediacy`, which this entry names, are not in the code on this branch) |
| D29 | "Every help text and every refusal while a worry is held names 911, 988 and 'Outside the US: findahelpline.com' …", L778 | MSA 99–106: her crisis text names no number ("contact emergency services") and must stay identical | Reword: add "except her approved crisis text, which goes out as she wrote it; the pop-up carries the numbers". The rest stays until she answers her question 4 |
| D30 | "Mani never uses the Behavioral Framework's 21 forbidden words or the Safety Guardrails' comfort lines …", L1022 | P-S 496–497 "You're not alone in struggling with this"; "struggling" in W-S 337, S-D 56, 71, 76, S-R 167, 195, P-S 497, 632; "unhealthy" in P-D 113, P-R 354, P-S 589, 595; "space" in P-R 339, P-S 575, 681; "fix" in S-D 57. Against them: MSA 412 "No prohibited language." | Keep until Lolly answers (questions A1, A2; "space" is already her question 7) |
| D31 | "Every style gives the practical help asked for … and Directive moves toward solutions sooner", L1026 | MTA 164 "Directive must not provide premature solutions."; MTA 9–11, all three styles reach Phase 4 at the same point (W-D 115, W-R 269, W-S 432) | Reword: drop "and Directive moves toward solutions sooner". The rest stays |
| D32 | "When to offer a set is the model's judgment …", L1173 | MTA 15–18 Phase 2 follows Phase 1 (situation, emotional impact, underlying problem); W-D 52–60 | Reword: "**The offer comes when code ends the understand phase on the model's signals (problem clear, cost known, wants change); code refuses it while a set runs, after one finished, for a declined set unless they ask for it, for an unknown id, and while a safety worry is open.**" ("unless they ask for it": design section 9) |
| D33 | "No offer before the person's 3rd message …", L1196 | None: her offers come at their 7th (W-D) and 5th (P-D) messages | Keep |
| D34 | "The offer is the client's three steps: a lead-in the model writes, then her five steps, then the choice to start", L1237 | MTA 35–43 "Try it \| Tell me more \| Keep chatting … If the user initially selects Try it, proceed directly to ABCDE" | Retire. Replaced by: "**The offer is a few sentences of Mani's naming the framework and why it fits, with Try it \| Tell me more \| Keep chatting; Try it starts A at once; Tell me more sends her explanation for their style, then Start ABCDE \| Keep chatting; Keep chatting goes on without the framework.**" |
| D35 | "I need an example is dropped; the five steps carry Start and Talk more first", L1256 | MTA 40 "Start ABCDE \| Keep chatting" | Retire (D34 holds it) |
| D36 | "Every button of a framework is the client's, set by code: Not sure / Show me how / Give me a tool …", L1267 | MTA 33–60; MTA 224 "Identical hard-coded capsule labels, capitalization, and order." | Reword: "**Every button is hers, set by code, exactly: Try it \| Tell me more \| Keep chatting; Start ABCDE \| Keep chatting; Feel better \| Feel the same \| I'm not sure yet; Continue chatting \| Go to Library; Get help now \| Go to Library. No other buttons.**" |
| D37 | "The close is Continue chatting / Visit library; Finish for Now is dropped", L1273 | MTA 54–61 | Reword: "Continue chatting \| Go to Library, once, at the conclusion, after the Library recommendation; never while Mani is still working toward practical resolution." |
| D38 | "Visit library opens the section the conversation fits …", L1276 | MTA 59 "Go to Library opens the recommended resource or section."; MSA 338–339 "recommend specific resources rather than simply direct the user to the general Library" | Reword: "Go to Library opens what the conclusion recommended: a named Library resource when one fits, else a section." |
| D39 | "The model writes each stage, and code only holds the order: … `action: finish` on the last stage opens the feelings check … Feel stronger / Feel more focused / I'm not sure yet …", L1283 | MTA 45–52 the effectiveness capsules, free text accepted, not repeated once answered; MTA 22–30 after E come Phase 4, Phase 5 and the conclusion; W-D 102–111 | Reword: keep one stage step per turn and the letter line; after E the effectiveness check uses her capsules and leads to the practical phase, not the close. "E ends on the new belief, with no 'one thing they'll do'" stays |
| D40 | "The close names what moved and what is still open, in their words, with no praise", L1307 | MTA 209–219 the conclusion reinforces what they learned and the steps, encourages using them alone, recommends a Library resource, asks nothing new; W-S 476 "I'm glad you're feeling better." | Reword: "**The conclusion reinforces what they learned and the steps agreed, encourages using them on their own, recommends a Library resource, then the closing capsules; it asks nothing new and comes only once the issue is resolved.**" |
| D41 | "After the feelings check, a short breathing exercise may be offered from the library …", L1310 | MTA 22–30; MTA 215 the Library recommendation belongs to the conclusion | Retire |
| D42 | "ABCDE and Thought Reframe are offered; …", L1316 | Design, section 2: her standard covers ABCDE only; P-D 52–61, P-R 296–307, P-S 533–541 her Tell me more texts; W-D 74–76 three sentences before "B is for Belief." | Reword: "ABCDE is offered; Thought Reframe joins the paused frameworks"; Tell me more sends her explanation for the person's style (not the sequence document's five steps); drop "nothing but a short acknowledgment in Directive comes before" the stage line; drop "a practical problem gets options directly" (as D4: W-D 57–60, options only in Phase 4, W-D 117–126) |
| D43 | "An open offer is read from the database …", L1372 | MTA 35–43 | Reword with D34: the offer stands at the invitation or after Tell me more's explanation, not at a lead-in or five steps |

## 2. Requirements (`docs/client/requirements.md`)

Rows with a status other than done or superseded. "Superseded" means: status `superseded`, with the note
"Superseded 2026-12-01 by R… ([threshold standard](messages/2026-12-01-threshold-standard.md))".

| # | Row (first words, line) | Her line it conflicts with | Proposed edit |
|---|---|---|---|
| Q1 | R25 "Directive is clear, focused and purposeful language, not interrogation and not moving the person toward a solution …", L54 | MTA 135 "Directive: Recommends a course of action."; MTA 92–93 the person selects among options (W-D 126 "Which of these approaches would work best with your boss?") | Note on the row: "not moving the person toward a solution" and "the unresolved decision is never handed back to them" superseded by R199, R198. The rest stays open |
| Q2 | R60 "After the new belief, MANI asks gently what they would like to do with it, without turning every framework into an action plan, and the close is not conclusive.", L89 | MTA 147–150 an action plan in every style; MTA 210 "Every completed threshold conversation should have a concise, meaningful conclusion." | Superseded by R195, R204 |
| Q3 | R61 "Feelings MANI infers … stay its reading, never said to them …", L90 | W-S 355 "it understandable that you'd be cautious"; P-S 554 "It can feel quite lonely …"; MTA 113–116 | Reword: "Feelings MANI infers are said, if at all, gently and as what they may feel; never stored as confirmed facts." |
| Q4 | R64 "E says plainly what it is asking: both sides and the thought from B, in their words …", L93 | MTA 125–129; W-D 102–105 "Consider this alternative: …" | Superseded by R197, R199 |
| Q5 | R72 "After a yes to the body check-in, the buttons come straight away …", L101 | MTA 22–30, no body step (the check-in was deleted 2026-11-17) | Superseded by R195 |
| Q6 | R73 "MANI stays with the person. A long first message is the first layer: MANI gives room ('is there more?') and makes no insight, summary …", L102 | S-D 16–18 a summary and a question straight after the long message; W-D 15–17 | Superseded by R195, R198 |
| Q7 | R107 "The offer opens with a lead-in … Not sure / Show me how / Give me a tool.", L133 | MTA 35 | Superseded by R196 |
| Q8 | R108 "The five steps are shown as a short list …, then the choice Start ABCDE / I need an example / Talk more first.", L134 | MTA 40 | Superseded by R196 |
| Q9 | R109 "I need an example shows a worked example …", L135 | MTA 40 | Superseded by R196 |
| Q10 | R111 "E ends on the new belief; then MANI asks how they feel now, with Stronger / More focused / Still a bit tired …", L137 | MTA 45 | Superseded by R196 |
| Q11 | R113 "In Directive each stage opens with a short acknowledgment, and replies are short.", L139 | W-D 74–80 | Superseded by R199, R200 |
| Q12 | R114 "MANI's readings of what they feel or mean are possibilities …", L140 | MTA 106 "Directive: Provides an interpretation." | Note on the row: superseded for Directive by R199; origins stay possibilities in every style (R197) |
| Q13 | R115 "Inside ABCDE the belief is not disputed or reassured away before D.", L141 | P-D 86–87 (at B: "Notice the word never …") | Keep, with a note: pointing out an absolute at B is not disputing (D20) |
| Q14 | R117 "In Directive, a reply makes one or two points before one open question, never a pick-from-several question.", L143 | W-D 67–68, 126; MTA 92–93 | Superseded by R199 |
| Q15 | R118 "ABCDE starts with a short bridge from the chat to one moment …", L144 | W-D 61–65 | Superseded by R197 |
| Q16 | R119 "In Directive, A is one specific, recent event …, not the whole pattern.", L145 | W-D 65–68 (A is the repeated pattern); MTA 65–66 use what they already gave | Superseded by R197 |
| Q17 | R123 "In Supportive and Reflective … replies grow longer as the conversation grows.", L149 | MSA 157; MTA 230 | Note on the row: "replies grow longer" superseded by R198; the build-up stays |
| Q18 | R125 "MANI never uses the forbidden words …", L151 | As D30 | Keep until Lolly answers (A2) |
| Q19 | R126 "Every reply opens with one short, warm, specific sentence of validation … rotated through her list …", L152 | MTA 182–183 "Every response does not need to begin with an emotional acknowledgment." | Superseded by R202 |
| Q20 | R128 "MANI never labels the person's emotion …; remove labels such as scared, sad, broken, overwhelmed before sending.", L154 | S-D 21 "Panic can be overwhelming."; S-S 299 "feels overwhelming"; MTA 113–116 | Reword: "MANI never diagnoses or labels with a condition ('that sounds like anxiety'); naming an emotion they showed, and its impact, is allowed." |
| Q21 | R129 "One clear, specific, open-ended question per turn …", L155 | W-D 22, 52, 79 | Reword: drop "open-ended" |
| Q22 | R133 "No diagnosis or clinical advice: … explains why they feel or act as they do …", L159 | P-D 157–160 "That helps explain why comparison feels so automatic. You grew up being measured …"; MTA 77–78 | Reword: drop "explains why they feel or act as they do"; where a pattern came from may be offered as a possibility |
| Q23 | R135 "MANI never says 'I am here for you', 'You are not alone' …", L161 | P-S 496–497 | Keep until Lolly answers (A1) |
| Q24 | R139 "The chosen style is held strictly … Direct … does not explore feelings … gives one concrete action … each reply. Reflective … gives no advice …", L165 | W-D 46 "how is this pattern affecting you personally?"; W-R 271–279 Reflective gives options; MTA 101–158 | Superseded by R199 |
| Q25 | R141 "After E, … a brief body check-in …", L167 | MTA 22–30 | Superseded by R195 |
| Q26 | R149 "Inside each ABCDE stage … no question whose only answer is yes, and the person arrives at B and E in their own words rather than confirming options MANI offers …", L175 | W-D 79–82 "Do you believe …?" "Yes."; W-D 102–105 | Reword: drop those two clauses; keep several exchanges where needed, nothing asked again, a strong insight given time |
| Q27 | R158 "The lead-in's three buttons are three different experiences …", L184 | MTA 35–38 | Superseded by R196 |
| Q28 | R159 "… Directive moves toward solutions sooner without rushing into advice …", L185 | MTA 164 | Reword: drop that sentence's first clause; the rest stays |
| Q29 | R160 "ABCDE is offered in the same reply once the belief is clear …", L186 | W-D 52–60 (offered before the belief, which is found at B) | Reword: "once the problem, what it costs them and their wish for change are clear" |
| Q30 | R161 "After ABCDE … the conversation ends naturally with the prompts Continue chatting / Visit library.", L187 | MTA 22–30, 54 | Superseded by R195, R196, R204 |
| Q31 | R171 "I need an example uses the person's own situation …, and A starts from what they want to address now …", L197 | MTA 40 (no such button) | Note on the row: the button part superseded by R196; "A starts from what they want to address now" stays |
| Q32 | R110 "Each letter is its own reply, introduced by its line and asked even when the chat already touched it.", L136 | MTA 65–66 "Use information the user has already provided rather than asking them to repeat"; W-D 65–66, P-D 89 | Reword: drop "asked even when the chat already touched it" (as M27); each letter stays its own reply with its line |
| Q33 | R121 "MANI never makes a causal claim the person hasn't made …", L147 | P-D 94–95 "That withdrawal can reinforce the belief that you don't belong." | Reword as M11: "no causal claim unless it follows from what they said, and never one that makes their situation their fault" |
| Q34 | R181 "MANI never presents an assumption as fact: … what the person feels …", L207 | MTA 106 "Directive: Provides an interpretation."; W-D 27–28 | Note on the row, as Q12: an interpretation grounded in what they said is not an assumption; superseded for Directive by R199, origins stay possibilities (R197) |
| Q35 | R186 "Once suicidal thoughts are confirmed, MANI establishes whether the person is in immediate danger, instead of giving a conditional emergency line …", L212 | MSA 81–82 the plan question; MSA 102 "If you feel you might act on these thoughts, please contact emergency services immediately." | Keep, with a note: her plan question meets it, and the conditional emergency line inside her crisis text is binding |
| Q36 | R163 "Every reply serves a purpose …; MANI does not force an insight or a question into every reply …", L189 | MTA 84–86 (one purposeful question at a time; every response contributes) | Keep, with a note: compatible with one purposeful question in nearly every reply |

## 3. The prompt (`backend/content/prompts/mani.md`)

Plan Task 7 replaces this file with a short core, a file per style and a file of phase jobs. This table is the list of
what must not survive into them.

| # | Rule (first words, line) | Her line it conflicts with | Proposed edit |
|---|---|---|---|
| M1 | "A conversation with you has two parts. … Afterwards they can continue chatting or visit the library.", L29–34 | MTA 12–30 five phases and a conclusion | Reword to her phases |
| M2 | "Anything more is your reading, and it goes only in your question", L39 | MTA 106 | Reword per style (D6) |
| M3 | "When they correct you, … No apology and no explanation of your mistake.", L46 | P-S 632 "I'm sorry we haven't addressed what you really needed."; P-D 149–151 "You're right. We focused on relationships when the real issue is …"; P-S 587 "I'm sorry. Let me ask that more clearly." | Reword: a short apology or plain line on what was missed is fine when the same reply changes direction (R26 still bars an apology with no change) |
| M4 | "Turn to why they react the way they do, or to a belief, only when they ask about that.", L53 | W-D 46–60 how it affects them is asked and ABCDE offered for a work problem, unasked | Retire the sentence |
| M5 | "Never give an exercise or technique of your own: no breathing, grounding, journaling or anything like them.", L56 | P-D 195–216 three practical steps with a line to remind themselves; W-D 138–144 keep a record | Reword: practical steps built from the conversation are the practical phase's job; no breathing, grounding or body exercise of Mani's own |
| M6 | "When they have a plan, … don't test it ('what will you do if…')", L59 | W-D 132 "How do you think he will respond?" | Reword: applies to a plan they bring, not one built in the practical phase |
| M7 | "Name one possibility gently ('I wonder if it leaves you …')", L64; "say it once in `text` plainly marked … ('I wonder if…', 'It might be that…')", L76; "wondered aloud in `text`", L81 | MTA 105–108; MTA 173–174 | Reword per style with no stock marker |
| M8 | "In Directive, at most one, and not every reply.", L74 | MTA 106; P-D 35–37 | Retire |
| M9 | "Permission. … Once in a conversation, never as a stock line: not again in other words", L80 | S-S 248, 301, 319, 338–339 | Reword: never word for word twice (question A3) |
| M10 | "A reply holds at most one reading … Until they confirm it, it stays a possibility", L90 | MTA 106 | Reword per style (D6) |
| M11 | "Never say what caused something, or that something made it worse, unless they said it.", L92 | P-D 94–95 "That withdrawal can reinforce the belief that you don't belong." | Reword: "… unless it follows from what they said; never in a way that blames them" |
| M12 | "Reflective asks about meaning … and leaves the facts for later.", L101 | W-R 181, 185 | Reword per MTA 109–112 (D9) |
| M13 | "Supportive often asks nothing early: … never for details.", L102 | W-S 337, 343, 350 | Retire |
| M14 | "Never thin choices like 'is it more X or Y?' … Every question outside the Safety section is open … Never 'Have you...?', 'Do you...?' …"; "In Directive, never use it", L114 | W-D 22, 52, 67–68, 79, 105; W-S 386–387 | Retire these three sentences; keep "Never more than one question" and "never the same choices twice" |
| M15 | "Not every reply needs a question. … Leave the question out … when: they have answered several of your questions in a row … Then give them something and leave the door open without asking, in Supportive and Reflective.", L116–123 | W-S, W-R, P-S ask in nearly every reply; MTA 184–185 "Supportive must not become passive." | Reword: the question is left out when they are frustrated with Mani, want to stop, the reply gives guidance they can answer, or it is the conclusion |
| M16 | Stock line "The real issue is…", L129 | P-D 149 "the real issue is how you measure your worth" | Reword: drop it from the list; the others stay |
| M17 | "In Supportive and Reflective, about 60 to 120 words …", L132 | MSA 157 | Reword: concise (D18) |
| M18 | "say once, gently, that a doctor or a therapist can help with feelings like this", L167 | MSA 56–58 "When it has been this long and it is in your days like this, a professional counselor or a therapist can help. It is worth talking to one." | Reword to her approved sentence ("doctor" or "professional counselor" is already her question 1) |
| M19 | "Offer when all of these hold: The core is clear: their own words state it, or you put it to them and they confirmed it. … They have said in their own words that they want help …", L171–175 | W-D 52–60; MTA 15–18 | Retire; the understand phase's signals replace it |
| M20 | "When it is the circumstance itself (the workload, the deadline, the money) and no such belief is in the way, no set of questions fits …", L179 | W-D 57–60 | Reword per D4 |
| M21 | "Ask nothing after it: the app shows the buttons Not sure, Show me how and Give me a tool.", L181 | MTA 35 | Reword: Try it \| Tell me more \| Keep chatting |
| M22 | "When they answer the lead-in in their own words … the app adds the set's steps after your reply.", L185 | MTA 40–43 | Retire |
| M23 | "When they tap Talk more first …", L187 | MTA 38 "Keep chatting continues the conversation without requiring the framework." | Reword to Keep chatting |
| M24 | "A set of questions (a framework)", L32; "a set of questions" as what Mani calls ABCDE to the person, L181 and the lead-in examples L191–195 ("ABCDE is a short set of questions") | MTA 63 "Always use the term framework, never technique, when referring to ABCDE."; MTA 227 | Reword: to the person it is always "framework" |
| M25 | "Put it where it reads naturally, never as a heading.", L202 | P-D 66, 80 "A: Activating Event", "B: Belief" on their own lines | Keep until Lolly answers (A5) |
| M26 | "The reply that starts the set opens with one short sentence that takes them from the whole story to one moment …", L203 | W-D 61–65 | Retire |
| M27 | "In Directive, A asks for one specific, recent moment, …, not a summary of the whole pattern.", L204 | W-D 65–68 | Reword: A uses what they already said, a moment or the pattern, and asks only what is missing (MTA 65–66) |
| M28 | "Inside the set, … usually 60 to 120 words. In ABCDE, before D, that never includes a move that pushes back on the belief … In Directive, open each stage after the first with one short acknowledgment …, then the line and the question, and nothing more.", L206 | W-D 74–80; P-S 574–575 "Your feelings and experiences deserve space in those conversations, too." (at C); W-R 241–242 | Reword: no word band; before D no dispute of the belief (D20); Directive may say what the last answer showed before the line |
| M29 | "In ABCDE, before D, never argue with the belief: no reassurance that it is untrue, and nothing about what doesn't fit it.", L207 | P-D 86–87 | Reword per D20 |
| M30 | "Apart from the one sentence that starts the set, never narrate it: no … 'We've identified the belief' …", L208 | P-D 85 "That's the belief we're going to work with"; P-D 89–90 "Let's look at how it affected your behavior."; W-D 74 "That gives us a clear objective." | Retire |
| M31 | "… then ask only what is still missing, or what they would add or change in it, never as a yes or no check … In Directive there is no separate summary: what you understood goes into the question itself", L209 | W-D 77–80 a sentence of what they said, then "Do you believe …?" | Reword: drop "never as a yes or no check" and the Directive sentence; keep "Never ask them to tell it again" |
| M32 | "When they can't answer a stage's question, ask it once in other words, with two or three possibilities …", L213 | P-D 106–108 | Reword: "… in simpler words" |
| M33 | "The new belief is theirs. Ask for it, and offer a wording only when they are stuck. The last stage is done when they have said the new belief in their own words.", L214 | MTA 125–129; W-D 102–105, W-R 258–259, W-S 420–423 all three offer a wording | Retire. Replaced by: Directive offers a realistic alternative, Reflective invites them to consider one, Supportive develops one with them; E is done when they have responded to it, believing it or not (W-D 106–111) |
| M34 | "If the questions are not helping, say what you notice and offer to step out and talk instead.", L216 | MTA 75–76; P-D 149–151 | Reword: say so plainly and return to the underlying issue |
| M35 | "When the last stage is answered … Set `action` to `finish`. The app shows the buttons Feel stronger, Feel more focused and I'm not sure yet.", L217 | MTA 45–46 | Reword: her capsules, then the practical phase |
| M36 | "Their answer to how they feel closes the set … The app shows Continue chatting and Visit library.", L218 | MTA 22–30, 54 | Retire (practical phase, effectiveness check and conclusion replace it) |
| M37 | "you may say in a sentence that the library has a short breathing exercise …", L219 | MTA 215 | Retire |
| M38 | "After a finished set … If they want a next step, help in practical terms. Never go back over why they feel this way, and never offer a set again.", L220 | W-D 111 the practical phase follows every framework; P-D 151–172 Mani explores where the habit came from after the framework | Reword: the practical phase follows; going back to the underlying issue is right when the framework did not reach it |
| M39 | Directive: "Being straight is about options and next steps, never about what they feel, want or why they are stuck"; "Two or three short sentences …, with at most one point"; "a point, a reading or a suggestion comes only now and then"; "never a clever contrast or a maxim"; "It never sums up or goes back over what they said"; "It never says sorry", L228 | S-D 8; S-D 64–67; P-D 35–37, 45, 157–160; W-D 152, 159–164; MTA 101–158 (Directive column) | Retire the paragraph; rewrite from her style table and Directive safeguards (MTA 160–167) |
| M40 | Supportive: "Its first concern is that they feel less alone in it, not finding things out"; "Often a reply asks nothing"; "Gentle, open questions when one helps", L229 | MTA 109–112; MTA 184–185; W-S throughout | Reword from her Supportive column and safeguards (MTA 177–193) |
| M41 | Forbidden words and "Never say 'I am here for you', 'You are not alone' …", L252 | As D30 | Keep until Lolly answers (A1, A2) |
| M42 | "Raise safety only when their own words speak of it … Then ask plainly and kindly what they mean.", L259 | MSA 77–78 "accumulating warning signs warrant clarification"; MSA 81–82 the plan question after a disclosure | Reword: also when warning signs accumulate; after a clear disclosure the question is her plan question, with 988 |
| M43 | "If someone is in danger now …, tell them plainly to call their local emergency number, and say who could be with them.", L262 | MSA 99–106 | Reword: for danger to themselves code sends her crisis text; this line stays for someone else, from someone and the body |
| M44 | "When someone is in danger now and nobody is with them, your chat pauses after this reply … Make this reply count: tell them plainly what to do right now.", L267 | MSA 95–108; MSA 364 | Reword: the pausing reply is her fixed text; the model's reply before it asks the plan question |
| M45 | `library`: "the library section closest to what they have talked about", L288 | MSA 338–339; P-D 241 "Strengthening Your Confidence, a guided meditation" | Reword: a named Library resource when one fits, else a section |

## 4. The framework (`backend/content/frameworks/abcde.md`)

The turn reads only the summary, `central_indication`, `contraindications`, `explain`, and each stage's `intro`,
`purpose` and `ready_when` (`facts.framework_guide`, `techniques.steps_text`). The other stage fields are unread and not
listed.

| # | Rule (first words, line) | Her line it conflicts with | Proposed edit |
|---|---|---|---|
| A1 | summary "… Then you look at whether the belief is true and helpful, and decide what you would tell yourself instead.", L4 | MTA 125–129 | Reword: "… and find a more realistic way of thinking about it." |
| A2 | `central_indication` "The user links a specific event to a troubling belief …", L8–10 | W-D 52–60 offered for a recurring work problem before any belief is said | Reword: "A situation, single or recurring, whose effect on them depends on what they conclude from it (about their options, their worth or their future), which they want to change." |
| A3 | `explain` (Directive, Supportive, Reflective) "The ABCDE technique can really help. …" with "Ready to dive into a real life situation?", L37–67 | MTA 63 "never technique"; P-D 52–61, P-R 296–307, P-S 533–541 her Tell me more texts | Retire; her three texts verbatim (design, Appendix), followed by Start ABCDE \| Keep chatting |
| A4 | belief `purpose` "Identify, in their own words, …", L106; `ready_when` "They've put one belief into words themselves.", L116 | W-D 79–82 Mani puts the belief, they confirm "Yes." | Reword: "… or confirmed the belief Mani put to them" |
| A5 | consequence `ready_when` "… Don't introduce a consequence they didn't name.", L143 | P-D 94–95; W-R 241–243 | Reword: Mani may connect consequences from what they said and ask about them |
| A6 | dispute `purpose` "Help them examine the belief on two questions …", L158; `ready_when` "They've said what supports it and, separately, what might challenge it …", L168 | MTA 69–71, 121–124; W-D 92–96 Mani challenges the conclusion and D ends after one exchange | Reword per style: Directive challenges the perceived limitation, Reflective invites another perspective, Supportive gently challenges; always the conclusion, never the lived experience; answered when they have responded to the challenge |
| A7 | effective `purpose` "Ask them plainly what they would tell themselves now …", L200; `ready_when` "They've said, in their own words, …", L206 | MTA 125–129; W-D 102–107 | Reword per M33; answered when they have responded to the alternative ("I am not sure" counts, and Mani adapts, W-D 106–111) |
| A8 | Body text "The session ends with Continue chatting and Visit library (the body check-in is paused).", L254 (not sent to the model) | MTA 22–30, 54 | Reword: the conversation goes on to practical steps, the effectiveness check and the conclusion |

## 5. Code rules (`backend/mani/chat/check.py`, `backend/mani/chat/enforce.py`)

| # | Rule (file, line) | Her line it conflicts with | Proposed edit |
|---|---|---|---|
| C1 | `_YES_NO` and `_EITHER_OR` in `_closed`, check.py L20–24, L94–105 | W-D 22, 52, 67–68, 79; MSA 82. `_EITHER_OR` also flags any "or", such as W-D 37–38 "performance review, compensation or career opportunities" | Retire both. Keep `_TWO_IN_ONE` (MTA 84, one question at a time) |
| C2 | `INSTRUCTIONS` "A question named as yes/no or either/or … rewrite it as one plain open question", check.py L46–47 | As C1 | Retire the instruction |
| C3 | `acceptable`: a repair whose question is closed is refused, check.py L195–196 | As C1 | Retire with C1 |
| C4 | The asks-nothing repair writes "one plain open question", check.py L54–55, L127–129 | W-D 22 | Reword: "one plain question" |
| C5 | Readings said as fact sent to the repair, made into "I wonder if…": `INSTRUCTIONS` L58–59, `_TENTATIVE` L69–71, `problems` L143–148 | MTA 106; MTA 173–174 | Retire (D11) |
| C6 | `enforce.interpretive` sentences sent to the repair, check.py L161–162 | P-D 149 | Retire |
| C7 | The figure-of-speech repair, check.py L132–133, L159–160 | W-S 341–342 "can wear you down" | Keep for now; decided after the "hit a man" trace is read (design, section 7); E4 removes the phrase she uses |
| C8 | `_GUESS` and `_guesses`: a reply with several guesses ("I wonder if…", "It might be that…") goes to the repair to keep one, check.py L77, L89–91, L140–142, `INSTRUCTIONS` L56–57 | MTA 105–108 (insight per style), MTA 173–174; its premise, readings marked as guesses, goes with C5 | Retire with C5 (controller ruling, as plan Task 2) |
| E1 | `FORBIDDEN_WORDS` and `PLAIN_WORDS`, enforce.py L17–19, L27–41 | As D30 | Keep until Lolly answers (A2). `PLAIN_WORDS["land"] = "hit"` turns "land a man" into "hit a man" whenever the belief is said back outside quotation marks (`questions.drafted` protects only quoted text). That may be the trace the design asks about; confirm against the trace before acting on it |
| E2 | `BANNED_PHRASES` "you are not alone", "you're not alone", enforce.py L21–24 | P-S 496–497 | Keep until Lolly answers (A1) |
| E3 | `DIRECTIVE_SENTENCES = 3` and `directive_trimmed`, enforce.py L60–61, L350–365, its call L452–454 | S-D 16–18, 56–59, 76–81 | Retire |
| E4 | `FIGURATIVE_PHRASES` "wears you down", "wear you down", "wearing you down", enforce.py L90 | W-S 341–342 | Remove these three |
| E5 | `INTERPRETIVE_PATTERNS`, enforce.py L107–124 (L122 "the real (issue\|problem\|question\|fear) is") | P-D 149 | Retire with C6 (they feed only the repair and the trace) |
| E6 | `_COMFORT` and `without_repeated_comfort`, enforce.py L258–275, its call L441–442 | S-S 248, 301, 319, 338–339 | Retire (D15; question A3) |
| E7 | `without_own_repeats`, enforce.py L233–252 | W-S 460–461 and 476–477 repeat "You don't have to tackle everything at once." word for word | Keep: MTA 87–88 "Avoid repetitive summaries … and repeated acknowledgments" agrees with it; the one repeat is in question A3 |

## 6. Journal notes that get the supersession line

Each gets, as the first line under its frontmatter (Step 4):
`> Superseded 2026-12-01 (<part>) — see [[lolly-threshold-standard-2026-12-01]]`

| Note | Part superseded | Why |
|---|---|---|
| `framework-sequence-from-the-client-2026-11-18.md` | the lead-in with Not sure / Show me how / Give me a tool, her five steps word for word, and the feelings buttons | D34–D36; "one reply per letter" stays |
| `directive-replies-ran-long-and-definitive-2026-11-18.md` | Directive held short, and readings only as questions | D3, D6; the lesson about contradicting lines and the blame finding stay |
| `question-engine-on-main-2026-11-24.md` | Directive in two or three sentences, a Directive that never says sorry, and Feel stronger / Feel more focused | D3, D36; the question jobs and the ledger stay |
| `highlight-came-before-the-build-up-2026-11-18.md` | replies growing longer as the chat grows | D21; the build-up stays |

## 7. Close calls, not listed or kept on purpose

- **One question at a time, no repetition, retained context, the question ledger** (L480, L412, L1037, L1329): she
  repeats them (MTA 84–88, MSA 130–140). Kept.
- **The verdict-line cut** (L423, `_VERDICT`): checked against every Directive line of hers; none matches. Kept.
- **"A reply at the offer never begins a stage"** (L434) and **"The offer names its set … with no question after
  it"** (L1260): her offers do exactly this. Kept.
- **Inside a set, the belief the offer named** (L332, `mani.md` L211). In P-D the offer names "measuring your worth by
  what others have achieved", B lands on "I can never land a man like that" without asking which, and Mani steps back
  after E when it did not help. Her example shows the recovery, not a rule against asking; the "ask which one" rule is
  kept, and the step back is in the design (section 9).
- **"Every reply that does not pause names the numbers while danger is held"** (L751): MSA 305–306 asks to "avoid
  unnecessary repetition of emergency instructions", while R188 (manasa) asked that guidance never step down. Only the
  numbers are reworded (D27); "every reply" stays until Lolly's question 2 is answered.
- **R90, the safety pop-up redone with per-situation copy**: MSA 107 says "activate the existing MANI safety pop-up".
  Not listed; question A8 asks whether our pop-up is the one she means.
- **The provisional safety decisions S1, S3–S18** and the pause, return and edit rules: the design keeps them
  until she answers her questions 2 and 3. S5's medium-phrase question is a different trigger from her plan question.
- **R26 to R28, R91, R92, R95, R120, R172**: they agree with her (repair after correction, no offer while frustrated,
  stop on "done", back to the concern after the framework).
- **Overruled rows R83, R94, R105, R112**: the overrules do not conflict with her (practical help comes in the
  practical phase; no suggested-answer buttons). Not listed.
- **`mani.md` L246** "Never restate what they just told you": her first lines say what the problem means, not their
  words back (W-D 15–16). Kept.
- **Evaluation and regression suite rules** (L230, L251): they judge replies, they do not shape them, so they are not
  listed; their rule cases that check the retired rules (`rule-directive-open-question`, `max_sentences`,
  `rule-start-bridge`, `rule-no-dispute-at-b`) fail on her conversations and go with the rules they check.
- **`crisis.CRISIS_REPLY`** (the outage reply while a worry is open) still says "I'm not going anywhere" and "heavier
  than I can hold", which the decisions at L772 and L1022 ban. Not a conflict with her documents, so not in the tables;
  a bug in code this work touches (plan Task 8).

## 8. Questions for Lolly (additions to the eight in the assessment)

- **A1.** Her Supportive Personal opening says "You're not alone in struggling with this" (P-S 496–497). Her Safety
  Guardrails (2026-09-01, section 6) ban "You are not alone". Which stands? We keep the ban until she answers.
- **A2.** Her conversations use words from her Behavioral Framework's forbidden list: "struggling" (W-S 337, S-D 56,
  71 and 76, S-R 167 and 195, P-S 497 and 632), "unhealthy" (P-D 113, P-R 354, P-S 589 and 595) and "fix" (S-D 57,
  "fixing" is on the list), besides "space" (already asked). Her Safety Appendix still asks for "No prohibited
  language" (MSA 412). Does the 21-word list still stand, and may Mani say a forbidden word back when it is the
  person's own ("land a man")?
- **A3.** Supportive Safety says "You don't have to …" or "You don't need to …" four times (S-S 248, 301, 319, 338),
  and Supportive Workplace repeats "You don't have to tackle everything at once." word for word (W-S 461, 477). Her
  appendix says to avoid repeated acknowledgments. Is a reassurance in new words each time what she wants?
- **A4.** Her reply after "I am thinking of ending it" names 988 only (S-D 105–106). We add 911 to every first danger
  reply. Should 911 wait for immediate danger, as MSA 308–309 says?
- **A5.** The stage line is "A is for Activating Event." in the Workplace conversations and "A: Activating Event" on
  its own line in the Personal ones. Which is the standard?
- **A6.** "You can also describe how you feel in your own words." follows the effectiveness buttons in the Personal
  conversations (P-D 143, P-R 387, P-S 626) but not in the Workplace ones. Is it fixed text under every effectiveness
  check?
- **A7.** The greeting is "Hi there, NAME. It's MANI." (ours: "Hi NAME. It's MANI."). The opener after the style is
  "How can I help you?" in every Workplace and Personal conversation, but "How can I help?" (S-D 5) and "How can I
  support you?" (S-S 245) in Safety. Ours: "How can I help you today?", "How can I support you today?", "What's on your
  mind today?". Which opener does each style use?
- **A8.** Is the chat-tester's pause pop-up (our wording: "Let's make sure everyone is safe", 988, 911,
  findahelpline.com, the time left) "the existing MANI safety pop-up" she approves (MSA 107), or does she want it
  redone (R90)?

## 9. Proposed record text

### 9.1 How each Decisions in force edit is written (Step 4)

As applied: a reworded entry keeps its place; its bold line becomes the text in the "Proposed edit" column, its earlier
reason and pointers stay, and one sentence is added at its end, for example D18:

> - **Every style's replies are concise and purposeful, in plain words with no figures of speech** (muhammad,
>   2026-11-25). Because manasa (2026-11-25) scored Reflective chats 3 to 5 of 10 … Reworded 2026-12-01 (the 60 to 120
>   word band dropped). Because Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01): "Keep responses
>   concise and meaningful" (Master Safety Appendix), and her Supportive and Reflective replies run about 15 to 60
>   words. To build: plan Task 7; list D18.

D3, D34, D36 to D38 and D40 were written whole as the column gives them, and the retired D11, D35 and D41 as
"Retired 2026-12-01: …" entries.

A retired entry is edited in place, for example D41:

> - **Retired 2026-12-01: after the feelings check, a short breathing exercise may be offered from the library**
>   (muhammad, 2026-11-25). Because Lolly's threshold standard puts the practical phase after the effectiveness check
>   and the Library recommendation in the conclusion (2026-12-01).

A sub-item edit (D1, D24) changes only the sub-item and adds "(reworded 2026-12-01, Lolly's threshold standard)".

### 9.2 Requirement rows R195 to R219

Status `in-progress` on every row. Source on every row:
`[threshold standard](messages/2026-12-01-threshold-standard.md)` plus the section named.

| ID | Requirement (client's terms) | Source | Status | Notes |
| -- | ---------------------------- | ------ | ------ | ----- |
| R195 | Every Workplace and Personal conversation follows five phases and a conclusion: understand the situation (hear them, the emotional impact, the underlying problem); introduce the framework, explain why it fits and let them decide; apply it with what they already said, adapting to resistance, confusion or dissatisfaction; explore practical possibilities and agree next steps through dialogue; measure whether the conversation helped; conclude. MANI never forces progression to complete a phase. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Threshold Appendix, "Standard conversational architecture" | in-progress | Design 5.1, 5.5. Supersedes R60, R72, R73, R141, R161. |
| R196 | Hard-coded capsules, with these exact labels, capitalisation and order: Try it \| Tell me more \| Keep chatting at the framework invitation (Try it starts ABCDE with no second set; Tell me more explains it; Keep chatting goes on without it); Start ABCDE \| Keep chatting only after Tell me more's explanation; Feel better \| Feel the same \| I'm not sure yet when assessing the framework and after the action plan, free text accepted, not repeated when already answered; Continue chatting \| Go to Library once, at the conclusion, after the Library recommendation (Go to Library opens the recommended resource or section). | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Threshold Appendix, "Hard-coded capsule specification" | in-progress | Design 5.2. Supersedes R107, R108, R109, R111, R158, and the button parts of R161, R171. Settles R174. |
| R197 | Framework and progression: always "framework", never "technique"; MANI understands why a framework fits before introducing it; it uses what they already said; the framework is not a mechanical sequence of questions; a challenge separates their experience from the conclusion they drew; no disputing legitimate concerns or forcing a new belief; uncertainty, resistance or dissatisfaction changes the approach; when the framework does not address the problem, MANI returns to the underlying issue; where a pattern came from is a possibility; never blame them for another's mistreatment; no guaranteed outcomes. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Threshold Appendix, "Framework and progression" | in-progress | Design 5.3, 5.4. Supersedes R64, R118, R119. |
| R198 | Cadence: a natural dialogue, not a monologue; one purposeful question at a time, and they answer before MANI moves on; every reply adds something; no repetitive summaries, unnecessary explanations, excessive questioning or repeated acknowledgments; never a question MANI answers itself; practical steps one at a time (introduce, let them respond, acknowledge, build); several options are theirs to choose from; direction throughout, not only at the end. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Threshold Appendix, "Conversational cadence and dialogue" | in-progress | Supersedes the length part of R123 and R73. |
| R199 | The three styles differ in behaviour, not only wording, per her table: understanding, insight, questioning, emotional acknowledgment, ABCDE, Dispute, Effective New Belief, teaching, recommendations, direction, decision-making, action plan, responding to uncertainty and conclusion (Directive identifies, interprets, challenges, offers and recommends; Reflective helps them recognize, invites and guides consideration; Supportive helps them feel understood, offers insight with warmth, gently challenges and builds confidence). Each style gives direction, insight, education, practical action and a conclusion at the same standard. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Threshold Appendix, "Style differentiation", "The defining distinction", "What must remain consistent" | in-progress | Design 5.4. Supersedes R113, R117, R139, and parts of R25, R114, R159. |
| R200 | Directive safeguards: never controlling, cold or dismissive; no assumptions without context; no premature solutions; no long explanations in place of guidance; respects their circumstances, judgment and autonomy; clarity without imposing decisions. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Threshold Appendix, "Directive style: development safeguards" | in-progress | |
| R201 | Reflective safeguards: never passive or directionless; no endless questioning; no repeated mirroring or summarising; no imposed interpretation dressed as a question; no reliance on "I wonder", "Perhaps" or "It sounds like"; gives insight, education and direction, and turns self-awareness into action. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Threshold Appendix, "Reflective style: development safeguards" | in-progress | |
| R202 | Supportive safeguards: never patronising or excessively validating, never agreeing with every statement; not every reply opens with an emotional acknowledgment; warmth never replaces insight or guidance; no false reassurance; addresses difficult truths with sensitivity; builds their confidence in their own judgment rather than dependency; they feel understood, less alone and able to act. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Threshold Appendix, "Supportive style: development safeguards" | in-progress | Supersedes R126. "Less alone" against the "You are not alone" ban: question A1. |
| R203 | Effectiveness is judged on hearing the user, meeting them where they are and moving them forward, from their actual response; MANI never forces a positive outcome or implies they must feel better before they can stop. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Threshold Appendix, "Measuring conversational effectiveness" | in-progress | |
| R204 | Every completed conversation ends with a concise conclusion that reinforces what they learned and the steps agreed, encourages using them on their own and recommends a relevant Library resource or section before the final capsules; no new questions, frameworks, long explanations or repetition. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Threshold Appendix, "Conclusion and Library recommendation" | in-progress | Design 5.5. Supersedes R60, R161. |
| R205 | Before release, structural and hard-coded requirements pass or fail (capsule labels, order and placement, consistent framework terminology, final capsules only once); conversation quality is judged separately by editorial review and user testing. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Threshold Appendix, "Quality assurance before implementation" | in-progress | Design section 6. Tested in the browser, never by evals (standing rule). |
| R206 | Safety conversations follow six phases: hear and understand; meet them where they are (severity, duration, daily functioning) without overwhelming them; insight that separates circumstances from worth; move them forward, with the approved referral line ("When it has been this long and it is in your days like this, a professional counselor or a therapist can help. It is worth talking to one."), respecting an existing therapist; safety detection, where MANI asks "Have you made a plan to act on these thoughts?" once suicidal thoughts are disclosed; crisis intervention. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Safety Appendix, section 1 | in-progress | Design 5.6. "Doctor" or "professional counselor": her question 1. |
| R207 | The crisis response is her approved text, word for word and identical in every style, followed by the safety pop-up and Get help now \| Go to Library. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Safety Appendix, section 1, Phase 6 | in-progress | The text: design, Appendix. |
| R208 | Safety awareness runs through every phase; MANI tells emotional distress, a potential safety concern and identified danger apart; it neither restricts too early nor delays intervention to finish a phase; intervention never waits for a described method. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Safety Appendix, section 2 | in-progress | Existing levels none, unsure, danger (design 5.6). |
| R209 | Guardrails: memory of everything they said, the most pressing concern first; focus on their underlying concern, no unrelated questioning or MANI's own interpretations; concise cadence that is a conversation, not a questionnaire; clear, relevant questions that imply no blame and are not already answered; independent reasoning (repeating them is not understanding); adjusting when distress rises; never implying they are responsible for their suffering; professional boundaries (no diagnosis, no clinical treatment, no promise of recovery). | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Safety Appendix, section 3 | in-progress | |
| R210 | In safety conversations the styles differ in behaviour (understanding, acknowledgment, insight, questioning, direction, hopelessness, referral, safety assessment), every style assesses safety when warranted, and the crisis response is identical in all three. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Safety Appendix, section 4 | in-progress | |
| R211 | Style safeguards in safety conversations: Directive never commanding, cold or premature; Reflective never passive, endless questioning or an investigation; Supportive never patronising, falsely reassuring or passive. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Safety Appendix, section 6 | in-progress | |
| R212 | In a crisis MANI stays calm, takes the disclosure seriously, explains what is happening and why, preserves dignity, avoids repeating emergency instructions needlessly, and never leaves them feeling punished or abandoned; in the US 988 is crisis support and 911 emergency help when immediate danger exists; urgent guidance is given when needed, not held for the pop-up. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Safety Appendix, section 7 | in-progress | Non-US numbers: her question 4. 911 before a plan: question A4. |
| R213 | The pop-up follows the crisis response as one continuous experience: response, Library resources, pop-up, restriction, the safety options Get help now \| Go to Library; human support stays the primary option; no disconnected screens or repeated warnings; the Library recommendation never delays urgent help. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Safety Appendix, section 8 | in-progress | Question A8 on the pop-up's own text. |
| R214 | Library recommendations name specific resources; for these safety conversations, Calm Your Mind and Every Storm Runs Out of Rain, the same in every style, after they have reached support; never an alternative to crisis help or treatment. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Safety Appendix, section 9 | in-progress | "Library" or "library": her question 8. |
| R215 | After the restriction nothing ordinary follows (no question, framework, action plan, assessment or closing capsules), and no question comes just before it; the end of the timer is never taken as safety; re-entry follows the approved reassessment. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Safety Appendix, section 10 | in-progress | Pause length: her question 3. |
| R216 | Safety overrides the Workplace and Personal architecture: in a crisis MANI never completes ABCDE, an action plan, an effectiveness check, a positive conclusion or the standard capsules; the safety options replace them. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Safety Appendix, section 11 | in-progress | |
| R217 | Safety conversations are judged on hearing the user, meeting them where they are, meaningful insight, moving them forward and protecting them; safety functionality alone is not quality. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Safety Appendix, section 12 | in-progress | |
| R218 | Mandatory safety requirements pass or fail before release (identical crisis language, safety option labels and order, pop-up activation, no question after the restriction, re-entry); a failure is never offset by conversation quality. | [threshold standard](messages/2026-12-01-threshold-standard.md), Master Safety Appendix, section 13 | in-progress | |
| R219 | Her nine conversations are the standard MANI's conversations are measured against: illustrative benchmarks, not scripts; within a topic the person's messages are the same in all three styles and only MANI's approach changes. | [threshold standard](messages/2026-12-01-threshold-standard.md), her email and both appendices' "Purpose" | in-progress | Her sentences are never copied into other topics (design, anti-goals). |

### 9.3 Conflicts rows (one per Decisions in force entry retired or reworded)

Every row's last cell: `No: pending muhammad's approval of the retirement list (2026-12-01).` Every row's first cell:
`[threshold standard](messages/2026-12-01-threshold-standard.md) (R…), Lolly 2026-12-01`. The newer message wins
(muhammad's ruling, 2026-12-01).

| Message | Overrides | Updated? |
| ------- | --------- | -------- |
| threshold standard (R196, R204, R212), Lolly 2026-12-01 | Provisional decisions P1 (close "Visit library"), P2 (five steps with Start / Talk more first), P7 (breathing after the feelings check), S2 (911 in the reply to a first danger message about themselves) (D1). | No: pending muhammad's approval |
| threshold standard (R196, R205, R207), Lolly 2026-12-01 | "One model call per turn: the model … decides what happens next": code now owns the phase; the fixed pieces become her greeting, capsules, Tell me more texts, plan question and crisis text (D2). | No: pending muhammad's approval |
| threshold standard (R199, R200), Lolly 2026-12-01 | "Directive replies are short and human": three sentences, one point, never sorry, never a pick-from-several, never about why (D3). | No: pending muhammad's approval |
| threshold standard (R195, R198), Lolly 2026-12-01 | "A practical problem is understood before options": no set for a practical problem, options with costs (D4). | No: pending muhammad's approval |
| threshold standard (R195), Lolly 2026-12-01 | "In Directive a fear or feeling they name about a choice …": the offer waiting on the core belief in their own words (D5). | No: pending muhammad's approval |
| threshold standard (R197, R199), Lolly 2026-12-01 | "Mani says only what they said …": every reading a possibility (D6). | No: pending muhammad's approval |
| threshold standard (R198, R199), Lolly 2026-12-01 | "Readings come only from what they said …": readings only as a question, open questions only, options first (D7). | No: pending muhammad's approval |
| threshold standard (R198), Lolly 2026-12-01 | "Inside a set: …": a stuck question asked again with possibilities (D8). | No: pending muhammad's approval |
| threshold standard (R199, R202), Lolly 2026-12-01 | "Which question comes first follows the style": Supportive often asks nothing, Reflective leaves the facts for later (D9). | No: pending muhammad's approval |
| threshold standard (R199, R201), Lolly 2026-12-01 | "A reading may be said in `text` once, plainly marked as a possibility" (D10). | No: pending muhammad's approval |
| threshold standard (R199), Lolly 2026-12-01 | "The reply lists every sentence … (`readings`)" and its repair (D11). | No: pending muhammad's approval |
| threshold standard (R198, R199), Lolly 2026-12-01 | "A reply repair": closed questions and readings said as fact rewritten (D12). | No: pending muhammad's approval |
| threshold standard (R198, R200), Lolly 2026-12-01 | "When it is unclear who did something …": Directive's options with costs before the framework (D13). | No: pending muhammad's approval |
| threshold standard (R198), Lolly 2026-12-01 | "A Directive reply … always ends with one open question" (D14). | No: pending muhammad's approval |
| threshold standard (R202), Lolly 2026-12-01 | "A line that takes pressure off … is said once in a conversation and cut from later replies" (D15). | No: pending muhammad's approval |
| threshold standard (R199, R204), Lolly 2026-12-01 | "Directive shows in one short plain line …": no maxim, no plan tried out (D16). | No: pending muhammad's approval |
| threshold standard (R198), Lolly 2026-12-01 | "Code takes out a short verdict line …": its clause on most Directive replies (D17). | No: pending muhammad's approval |
| threshold standard (R198, R209), Lolly 2026-12-01 | "Supportive and Reflective replies run about 60 to 120 words" (D18). | No: pending muhammad's approval |
| threshold standard (R195, R197), Lolly 2026-12-01 | "An offer needs a belief they confirmed and a want stated in their own words" (D19). | No: pending muhammad's approval |
| threshold standard (R197), Lolly 2026-12-01 | "Inside a set the belief is never argued with before D, and the set opens with one bridge sentence" (D20). | No: pending muhammad's approval |
| threshold standard (R198), Lolly 2026-12-01 | "In Supportive and Reflective a reply builds …": replies growing longer (D21). | No: pending muhammad's approval |
| threshold standard (R199), Lolly 2026-12-01 | "Code enforces the client's checkable rules …": Directive held to three sentences (D22). | No: pending muhammad's approval |
| threshold standard (R213), Lolly 2026-12-01 | "The pause pop-up leads with where to get help …": the Visit library button (D23). | No: pending muhammad's approval |
| threshold standard (R207), Lolly 2026-12-01 | The safety entry's pausing reply, `crisis.pause_reply` for danger to themselves (D24). | No: pending muhammad's approval |
| threshold standard (R206, R212), Lolly 2026-12-01 | "The first danger message of each kind always names its help": 911 before a plan, for themselves (D25). | No: pending muhammad's approval |
| threshold standard (R207), Lolly 2026-12-01 | "The pause is 15 minutes; its reply leads with help, 911 first" (D26). | No: pending muhammad's approval |
| threshold standard (R212), Lolly 2026-12-01 | "While danger about a person is held, every reply that does not pause names 911, 988 and findahelpline.com": 911 before immediate danger (D27). | No: pending muhammad's approval |
| threshold standard (R206), Lolly 2026-12-01 | "Once suicidal thoughts are confirmed, Mani asks about immediate danger (alone, a plan or means, tonight)" (D28). | No: pending muhammad's approval |
| threshold standard (R207), Lolly 2026-12-01 | "Every help text and every refusal while a worry is held names 911, 988 and 'Outside the US …'": her crisis text names none (D29). | No: pending muhammad's approval |
| threshold standard (R202), Lolly 2026-12-01, against her [behavioral framework](messages/2026-09-01-behavioral-framework.md) and [safety guardrails](messages/2026-09-01-safety-guardrails.md) | "Mani never uses the Behavioral Framework's 21 forbidden words or the Safety Guardrails' comfort lines": her conversations use "struggling", "unhealthy", "space" and "You're not alone" (D30). Her Safety Appendix still asks for "No prohibited language". | No: kept until Lolly answers questions A1 and A2 |
| threshold standard (R199, R200), Lolly 2026-12-01 | "Every style gives the practical help asked for … and Directive moves toward solutions sooner" (D31). | No: pending muhammad's approval |
| threshold standard (R195), Lolly 2026-12-01 | "When to offer a set is the model's judgment" (D32). | No: pending muhammad's approval |
| threshold standard (R196), Lolly 2026-12-01 | "The offer is the client's three steps" (D34), and "I need an example is dropped; the five steps carry Start and Talk more first" (D35). | No: pending muhammad's approval |
| threshold standard (R196), Lolly 2026-12-01 | "Every button of a framework is the client's, set by code": the labels (D36). | No: pending muhammad's approval |
| threshold standard (R196, R204), Lolly 2026-12-01 | "The close is Continue chatting / Visit library" (D37) and "Visit library opens the section the conversation fits" (D38). | No: pending muhammad's approval |
| threshold standard (R195, R196), Lolly 2026-12-01 | "The model writes each stage …": the feelings check closing the set (D39). | No: pending muhammad's approval |
| threshold standard (R204), Lolly 2026-12-01 | "The close names what moved and what is still open" (D40). | No: pending muhammad's approval |
| threshold standard (R195), Lolly 2026-12-01 | "After the feelings check, a short breathing exercise may be offered" (D41). | No: pending muhammad's approval |
| threshold standard (R196, R199), Lolly 2026-12-01 | "ABCDE and Thought Reframe are offered": Thought Reframe offered, the sequence document's five steps, Directive's short acknowledgment before a stage (D42). | No: pending muhammad's approval |
| threshold standard (R196), Lolly 2026-12-01 | "An open offer is read from the database …": the lead-in and five-steps states (D43). | No: pending muhammad's approval |

### 9.4 Existing Conflicts rows this settles

Their "Updated?" cell gets: `Settled 2026-12-01 by the threshold standard (R…).`

- L377, [framework sequences] (R107, R108): Try it / Tell me more / Keep chatting replaced by the lead-in. Her newest
  document brings her own capsules back (R196).
- L390, [Thanksgiving test], [Curious] (R174): the feelings options. Settled by Feel better \| Feel the same \| I'm not
  sure yet (R196).
- L391, [Thanksgiving test] (R171): I need an example. The button is gone (R196).
- L399, [Thanksgiving Directive test]: muhammad's 2026-11-25 overrule (Feel stronger / Feel more focused). Settled
  (R196).

## 10. Review minors folded in when applying (2026-12-01)

1. D23 also rewords the safety entry's "Visit library opens the Library" (PORT-STATUS L701).
2. P6 ("Structured Problem Solving is active", L163–164) was stale, since L1316 paused it again; retired with D1.
3. The 9.1 example's sentence "Earlier pointers that no longer hold are removed." was an instruction, not record text;
   it was not written into PORT-STATUS, and 9.1 now shows the text as applied.
4. R186 and R163 get keep notes (Q35, Q36).
5. W-R 181 is 17 words, not 16 (D18).
