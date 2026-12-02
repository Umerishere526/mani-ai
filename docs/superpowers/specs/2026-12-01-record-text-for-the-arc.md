# Record text for the arc without the checklist, 2026-12-01 (draft for muhammad)

Status: **draft, nothing applied.** Its safety items (1b) are superseded: on 2026-12-02 the safety decisions were rewritten directly in `backend/PORT-STATUS.md` after muhammad cut safety to her Master Safety Appendix. Task 7 Step 1 of `docs/superpowers/plans/2026-12-01-arc-without-the-checklist.md`.
No record changes until muhammad approves, entry by entry (his standing rule). Step 3 applies only what he approves.

What it covers: the corrected design (`2026-12-01-arc-without-the-checklist-design.md`, sections 5, 8 and 9), what
the plan's Tasks 1 to 5 built (commits e41ce0c..cd37a9c), the first plan's unrecorded items (its final review, I6
and I7), and every "Ruling:" line in the two ledgers.

How to read it:

- Line numbers are `backend/PORT-STATUS.md` and `docs/client/requirements.md` at cd37a9cb.
- Each change gives the current first words and the line, then the exact proposed text in a quote block.
- "Replace X with Y" changes only that sentence. Everything else in the entry stays as it is.
- Every pointer was checked against the code at cd37a9cb (functions, record keys, test names). The safety round's
  commit 2d8468de landed while this was drafted and is not reviewed yet. No pointer below names anything it touched.

**Safety is pending.** muhammad approved the four-outcome reading on 2026-12-01: none, thoughts, a plan or already
acted, with the most serious one winning. He also approved its four choices:

- a time or a place alone is not a plan;
- a stated plan pauses even with help in place;
- "no, just thoughts" never pauses;
- after a pause, the return question comes first, then her plan question if it was never asked.

It was built in 2d8468de and has not been reviewed. Section 1b lists the entries that change and why. **Their wording
is pending muhammad's decision; the text follows once the safety round is reviewed.**

Counts: (1) 31 entries reworded, plus 1b, the 22 safety items pending; (2) 4 entries added; (3) 13 retired or stale
items; (4) 11 requirements changes and 1 open question; (5) 1 release note in two edits; (6) 6 eval items; (7) the
note for Lolly; (8) 33 rulings.

---

## 1. Decisions in force: reworded

### 1.1 D1, L134 "Provisional clinical and product decisions of 2026-11-25 (S1–S18, P1–P9)…": the P3 sub-item

On L139, replace "P1, P2, P7 and S2 reworded and P6 retired 2026-12-01." with:

> P1, P2, P3, P7 and S2 reworded and P6 retired 2026-12-01.

On L169–170, replace "P3: the offer floor stays at the 3rd message." with:

> P3: no offer before the 5th message, and the offer owed from the 8th (reworded 2026-12-01; see "No offer before the
> person's 5th message").

### 1.2 D2, L175 "One model call per turn: the model writes the reply and reports signals…"

Replace the bullet on L189 ("an offer only when code ends the understand phase…") with these two bullets:

> - the phase each reply moves the conversation to, from its signals, and her buttons for the phase it enters
>   (`phase.after_turn`, `decide._phased`);
> - an offer only where code accepts it, with Try it | Tell me more | Keep chatting (`decide._offer`; see "Every
>   conversation gets the framework offer"), and her labels typed whole act as taps (`taps.typed_label`);

Replace the bullet on L190 ("one stage step per turn, and finish only on the last stage…") with:

> - one stage step per turn, and a finish on any stage opens the feelings check (`decide.stage_of`, `decide._moved`);

Replace the bullet on L192 ("the declined and finished lists on the thread record…") with:

> - the frameworks declined, finished and ended as not helping, and the phase keys, on the thread record
>   (`chat/record.py`);

On L196, replace "A refused offer is traced (`refused`), never repaired." with:

> What code refuses (an offer, practical steps before the offer, a Library title not in the list) is traced in
> `refused`, never repaired.

On L198, replace "To build: plan Tasks 3, 4, 5 and 8; list D2 in" with "List D2 in". Add `test_phase.py` to the unit
tests listed on L201.

### 1.3 D3, L295 "Directive identifies the problem, gives its interpretation…"

On L302–303, replace "`mani.md` "Your style"; to build: plan Tasks 2 and 7; list D3 in" with:

> `style_directive.md` (its preamble and her exchanges for each phase); list D3 in

### 1.4 D4, L304 "A practical problem is understood before options…"

Bold line (L304–309), proposed:

> **A practical problem is understood before options: what they want, what can't change, and, when several causes
> could explain it, where it goes wrong, asked in one plain question; no step with big consequences (replacing
> someone, ending a job or relationship, money) before the cause is known; options come in the practical phase, after
> the framework was offered, as two or three approaches with wording they could use, set out together for them to
> choose, and the chosen approach's steps come one at a time; an explicit request (what to do, what to say, a tool,
> help choosing) is answered in that reply**

On L312–314, replace "Directive help replies take the room they need (the code trim already skips `move: help`). One
rule in `mani.md` "How you listen"; the offer section and Directive point to it rather than restating it." with:

> Directive help replies take the room they need (no code trims them, D22). `phases.md` "understand" and "practical",
> `facts.JOBS`.

On L315–316, replace the parenthesis "(ABCDE for a practical problem; options in the practical phase, with wording and
no cost)" with:

> (the framework is offered first; options come in the practical phase, with wording and no cost, set out together,
> and the chosen one is worked through a step at a time)

On L318, replace "To build: plan Tasks 5 and 7; list D4." with "List D4."

### 1.5 D5, L319 "In Directive a fear or feeling they name about a choice is said back…"

Bold line (L319–322), proposed:

> **In Directive a fear or feeling they name about a choice is said back and asked about once before options; a choice
> made on a condition is never their decision**

On L326–330, replace from "`mani.md` ("How you listen", "Offering the set of questions")." to the end of the entry
with:

> `style_directive.md` ("Questions"), `phases.md` "understand". Not yet eval-gated. Reworded 2026-12-01 (when the
> offer comes is "Every conversation gets the framework offer"). Because Lolly's threshold standard is binding
> (muhammad's ruling, 2026-12-01): in her Workplace conversation the offer follows a confirmed want ("Yes.") and the
> belief is found at B. List D5.

### 1.6 D6, L331 "Mani says only what they said, in their tense…"

On L336, replace "`mani.md` ("What a good reply gives")" with:

> `mani.md` "Hearing them" and "Framework and progression", each style file's "Insight"

On L339, replace "To build: plan Tasks 2 and 7; list D6." with "List D6."

### 1.7 D7, L340 "Readings come only from what they said; one short varied acknowledgment…"

On L343, replace "`mani.md`." with:

> `mani.md` "Hearing them" and "Cadence", `enforce.read_stop`.

On L347, replace "To build: plan Tasks 2 and 7; list D7." with "List D7."

### 1.8 D9, L357 "Questioning follows her style table…"

On L361, replace "`mani.md` ("Your question", "How you listen", "Your style")" with:

> `mani.md` "Cadence", each style file's "Questions"

On L365, replace "To build: plan Task 7; list D9." with "List D9."

### 1.9 D10, L373 "Readings follow the style (see "Mani says only what they said")…"

On L379, replace "`mani.md`, `check.INSTRUCTIONS`" with:

> `mani.md` "Hearing them" and "Framework and progression", `phases.md` "abcde" and "feelings", `check.INSTRUCTIONS`

On L384, replace "To build: plan Tasks 2 and 7; list D10." with "List D10."

### 1.10 D11, L389 "Retired 2026-12-01: the reply lists every sentence of its text…"

On L392–393, replace "To build: plan Task 2 (`TurnReply.readings` and `check._TENTATIVE` go); list D11" with:

> `TurnReply.readings` and `check._TENTATIVE` were removed (2026-12-01); list D11

### 1.11 D12, L394 "A reply repair: code finds the rules a reply breaks…"

On L400–401, replace "`mani/chat/check.py` (`problems`, `acceptable`), `enforce.FIGURATIVE_PHRASES`,
`INTERPRETIVE_PATTERNS`;" with the text below. `INTERPRETIVE_PATTERNS` no longer exists.

> `mani/chat/check.py` (`problems`, `acceptable`, `due`), `enforce.FIGURATIVE_PHRASES`;

On L406–407, replace "To build: plan Task 2; list D12, C1 to C8, E4 and E5." with:

> A question code will drop (the conclusion, a reply to a wish to stop) is read as none and never repaired, so the
> Directive conclusion makes no repair call (`check.problems`, `question_dropped`;
> `test_the_directive_conclusion_asks_nothing_and_makes_no_repair_call` in `test_reply_check.py`). List D12, C1 to C8,
> E4 and E5.

### 1.12 D13, L414 "When it is unclear who did something or who is expected to do it…"

On L419, replace "`mani.md`." with:

> `phases.md` "practical", `style_directive.md`.

On L421, replace "To build: plan Tasks 5 and 7; list D13." with "List D13."

### 1.13 D14, L422 "A Directive reply to what they answered or added always ends with one question…"

On L429, replace the test name `test_a_directive_reply_that_asks_nothing_is_named` with:

> `test_a_directive_reply_to_what_they_added_that_asks_nothing_is_named`

On L432, replace "To build: plan Task 2; list D14 and C4." with:

> `style_directive.md` ("Questions"); list D14 and C4.

### 1.14 D16, L454 "Directive recognizes the emotion and its impact before moving on…"

On L459, replace "`mani.md`." with:

> `mani.md` "Hearing them", `phases.md` "practical" and "effectiveness", `style_directive.md`.

On L462, replace "To build: plan Task 7; list D16." with "List D16."

### 1.15 D18, L471 "Every style's replies are concise and purposeful…"

Bold line, proposed:

> **Every style's replies are concise and purposeful, in plain words with no figures of speech: most are two to four
> sentences and one question, the practical options reply and the conclusion may run longer, and a plan is said once
> and never recapped**

On L473–474, replace "`mani.md` ("How a reply looks"); `enforce.FIGURATIVE_PHRASES` only records `figurative:` in the
trace; `tests/unit/test_enforce.py`." with:

> `mani.md` "How you sound", each style file's "Length" line, `phases.md` "practical" and "effectiveness". The length
> is held by the prompt and her exchanges only, with no code cap; a cap is reconsidered only on the retest's words per
> reply (the arc design, section 8). Her Directive reply with three approaches is the one exchange longer than 70
> words. `enforce.FIGURATIVE_PHRASES` only records `figurative:` in the trace.
> `test_each_style_says_how_long_a_reply_runs_and_shows_no_example_longer` in `test_composer.py`,
> `test_practical_and_effectiveness_say_the_plan_once` in `test_facts.py`, `tests/unit/test_enforce.py`.

On L475, replace "(the 60 to 120 word band dropped)" with "(the 60 to 120 word band dropped; her length and the plan
said once added)". On L477, replace "her Supportive and Reflective replies run about 15 to 60 words. To build: plan
Task 7; list D18." with:

> her Supportive and Reflective replies run about 15 to 60 words, and the live test of 2026-12-01 measured about 101
> words a reply against her 40, with plans recapped. List D18.

### 1.16 D19, L481 "A belief Mani inferred is never said as theirs…"

On L483–487, replace from "`mani.md` ("Offering the set of questions")." to the end of the entry with:

> `mani.md` "Hearing them" and "Cadence". Not yet eval-gated. Reworded 2026-12-01 ("an offer needs a belief they
> confirmed and a want stated in their own words" retired; when the offer comes is "Every conversation gets the
> framework offer"). Because Lolly's threshold standard is binding (muhammad's ruling, 2026-12-01): in her Workplace
> conversation the want is confirmed with "Yes." and the belief is found at B, after the offer. List D19.

### 1.17 D20, L495 "Inside ABCDE the belief is not disputed before D…"

On L497–498, replace "`mani.md` ("Inside the set of questions"); eval `rule-no-dispute-at-b`, `rule-start-bridge`."
with:

> `phases.md` "abcde"; eval `rule-no-dispute-at-b` (see the eval items).

On L501, replace "To build: plan Task 7; list D20." with "List D20."

### 1.18 L532 "A reply asks a question only when it helps, and never more than one…" (the frustration cut retired)

Bold line (L532–534), proposed:

> **A reply asks a question only when it helps, and never more than one: the model's `question.ask`, sent after
> `text`; every question has a job chosen before the words; after a wish to stop the reply asks nothing, and after a
> message frustrated with Mani it asks the one question that turns back to what is still unresolved**

Add at the end of the entry, after "…before deploy.":

> Reworded 2026-12-01 (the question after frustration kept). Because her benchmark answers "this isn't helping" with
> the question that opens the real issue, and in the live test of 2026-12-01 the reply after frustration asked nothing
> in every style (2026-12-01). `questions.silenced_by` (a wish to stop only);
> `test_a_frustrated_message_keeps_the_question_that_turns_back_to_what_is_unresolved`,
> `test_only_a_wish_to_stop_silences_a_reply` in `test_questions.py`.

The sentence on L537, "A guarded (safety) turn's words lose nothing", is in 1b (pending).

### 1.19 D22, L548 "Code enforces the client's checkable rules on Mani's own words…"

On L555–556, replace "To build: plan Task 2; list D22 and E3." with:

> `enforce.directive_trimmed` was removed (2026-12-01); list D22 and E3.

The sentence on L551, "Fixed safety text and guarded turns are never cut", is in 1b (pending).

### 1.20 L557 "The reply's schema is chosen per turn…"

On L561–562, replace "`run_eval.reply_schema`, `test_an_offer_on_the_persons_second_message_is_refused_and_the_next_may_offer`."
with:

> `run_eval.reply_schema`. A framework declined, set aside or ended as not helping stays in the schema, since an ask
> brings it back. `test_an_offer_on_the_persons_fourth_message_is_refused_and_the_fifth_may_offer` in `test_turn.py`,
> `test_the_sets_a_reply_may_offer_are_the_active_ones_with_a_declined_one_kept_for_when_they_ask` in `test_facts.py`.

### 1.21 D32, L1250 "The offer comes when code ends the understand phase on the model's signals…" (whole entry)

Proposed whole entry, in place:

> - **Every conversation gets the framework offer before any practical steps, unless safety holds it or her ABCDE
>   document bars it; only the person's answer is a choice: the model makes the offer once it can say why ABCDE fits
>   them, and code refuses it while a set runs or is offered, after one was worked through, while safety was not
>   clear on each of their last three messages, and, after an offer was set aside or declined or a set ended as not
>   helping, unless they ask** (muhammad, Talha and Arqam, 2026-12-01; never again after a finished set, 2026-11-16).
>   Because the live test of 2026-12-01 found that the offer, gated on three signals the model set (problem clear,
>   cost known, wants change), came at turn 3 before the cost or the want was asked, or about ten turns late after the
>   cost was asked five times. That repeated two approaches the journal records as failed: three slots filled one per
>   turn ([[every-question-earns-its-place-2026-11-06]]) and an offer gated on a label the model sets
>   ([[offer-window-owned-by-code-2026-10-12]]) (2026-12-01). Design:
>   `../docs/superpowers/specs/2026-12-01-arc-without-the-checklist-design.md`, sections 5.1, 5.2 and 8. The timing:
>   see "No offer before the person's 5th message". Practical steps or a plan asked for in understand before the
>   offer are refused, and the phase holds (`phase.steps_refused`, trace `refused: "steps"`). Her ABCDE document bars
>   it where the only thing left to examine is whether abuse or a real danger happened (`Signals.framework_barred`,
>   record key `offer_barred`). With no framework active, the offer counts as barred. Whether some conversations may
>   skip the offer is Lolly's question 16 (they want no framework, too overwhelmed, good news, a plain practical ask).
>   Until she answers, the offer is made. `decide._offer`, `decide.offer_permitted` (`SAFE_MESSAGES` 3, record key
>   `safe_since`), `facts.offerable`, `facts.phase_lines`, `facts.ON_ASK`, record keys `offer_made` and `set_aside`
>   (`rec.on_ask_only`), `rec.completed`.
>   `test_no_offer_until_safety_was_clear_on_each_of_their_last_three_messages`,
>   `test_no_offer_where_her_document_bars_the_framework`,
>   `test_practical_steps_before_the_offer_are_refused_and_the_phase_holds`,
>   `test_an_ask_for_the_framework_brings_it_back_after_a_no_or_a_set_that_was_not_helping`,
>   `test_a_set_asked_for_again_and_worked_through_stays_finished` in `test_decide.py`;
>   `test_the_offer_lines_stop_once_it_was_made_barred_or_refused_and_never_reach_a_held_turn` in `test_facts.py`;
>   `test_a_declined_framework_comes_back_only_when_they_ask_for_it` in `test_turn.py`. List D32.

### 1.22 D33, L1275 "No offer before the person's 3rd message…" (whole entry)

Proposed whole entry, in place:

> - **No offer before the person's 5th message, and from their 8th, while no offer was made and none is barred, the
>   facts say to make it in that reply; every count of their messages is over the whole thread, the style tap not
>   counted** (muhammad, 2026-11-18; the 5th and the 8th, 2026-12-01). Because her offers come at their 5th and 7th
>   messages (her Workplace and Personal Directive conversations), premature offers are the client's most repeated
>   complaint (provisional P3), and the PR 65 review found the count read from the trimmed context window, so it
>   stopped growing in a long conversation (2026-12-01). It conflicts with her "should not require a fixed number of
>   exchanges" (R162, Lolly 2026-11-20): the 8th-message line keeps a model that never offers from stranding the
>   conversation (the arc design, section 8). `decide.OFFER_FROM_MESSAGE` (5), `decide.OFFER_OWED_FROM` (8),
>   `turn.person_messages` (from `threads.message_count`), `facts.NO_OFFER_YET`, `facts.OFFER_BEFORE_STEPS`,
>   `facts.OFFER_OWED`; `test_no_offer_before_their_fifth_message` in `test_decide.py`,
>   `test_no_offer_is_allowed_before_their_fifth_message`,
>   `test_the_understand_lines_name_the_phase_then_the_offer_by_their_message_count` in `test_facts.py`,
>   `test_an_offer_on_the_persons_fourth_message_is_refused_and_the_fifth_may_offer`,
>   `test_their_messages_are_counted_over_the_whole_thread_not_the_context_window` in `test_turn.py`.

### 1.23 D34, L1316 "The offer is a few sentences of Mani's naming the framework…"

In the bold line (L1317–1318), replace "Keep chatting goes on without the framework" with:

> Keep chatting sets it aside (see "Keep chatting skips the framework")

On L1321–1322, replace "To build: plan Task 3; list D34 in" with:

> `greeting.explanation` (her text for the style, or the framework's summary when the style has none),
> `repairs.offer_buttons`, `repairs.start_buttons`, `taps.tap_event`, `turn._explained`;
> `test_tell_me_more_for_a_style_with_no_steps_gives_the_frameworks_summary` in `test_greeting.py`; list D34 in

### 1.24 D36, L1333 "Every button is hers, set by code, exactly…"

On L1338–1339, replace "`greeting.py`, `repairs.py`, `decide.closing_buttons`; to build: plan Task 3; list D36 in" with:

> `greeting.py` (`OFFER_LABELS`, `FEELINGS_LABELS`, `CONTINUE_CHATTING_LABEL`, `GO_TO_LIBRARY_LABEL`),
> `repairs.offer_buttons`, `repairs.feelings_buttons`, `repairs.start_buttons`, `decide.closing_buttons`; her labels
> typed whole act as the buttons (see "Her labels typed whole act"); `test_closing_buttons_are_hers` in
> `test_decide.py`; list D36 in

### 1.25 D37, L1340 "The close is Continue chatting | Go to Library, once, at the conclusion…"

Bold line, proposed:

> **The close is Continue chatting | Go to Library, shown once in a conversation: under the conclusion, after the
> Library recommendation, or under a wish to stop that comes first, after which the conclusion still comes if they
> carry on; never while Mani is still working toward practical resolution**

On L1343–1344, replace "`decide.closing_buttons`; to build: plan Tasks 3 and 5; list D37." with:

> A stop before the conclusion marks only that the close was shown, because marking the conversation concluded cost a
> person who carried on the conclusion and its Library recommendation (the first plan's final review, M8,
> 2026-12-01). `decide.closing_buttons`, record key `close_shown` (`rec.close_shown`);
> `test_a_wish_to_stop_before_the_conclusion_shows_the_close_once_and_the_conclusion_still_comes` in `test_decide.py`,
> `test_a_stop_before_the_conclusion_shows_the_close_once_and_the_conclusion_still_comes` in `test_turn.py`; list D37.

### 1.26 D38, L1345 "Go to Library opens what the conclusion recommended…" (the pointer Task 6 edited)

**Keep** Task 6's edit (L1349–1350); the code matches it. Then replace "the app still receives only the section, no
exercise id; list D38." with:

> the app still receives only the section, no exercise id. A conclusion that names a title code refused loses the
> sentence that names it, with her section line in its place when the conversation has a section
> (`turn._listed_only`, `enforce.without_sentence_naming`, `greeting.SECTION_LINE`);
> `test_a_conclusion_naming_a_title_not_in_the_library_loses_that_sentence_for_the_section` in `test_turn.py`. List
> D38.

### 1.27 D39, L1353 "The model writes each stage, and code only holds the order…"

Bold line, proposed. The finish rule changed in d079180d (FRAMEWORK-CONTENT) and was never recorded:

> **The model writes each stage, and code only holds the order: one stage step per turn, and a finish on any stage
> opens the feelings check**

On L1359–1362, replace from "After E the effectiveness check asks how they feel" to "list D39)." with:

> After the set, how they feel is asked with Feel better | Feel the same | I'm not sure yet. A typed answer counts,
> and it is not asked again once answered. It leads to the practical phase, not the close. "Didn't help" there ends
> the set as not helping (record key `unhelped`), so it comes back if they ask, and the conversation steps back to
> understand once, then to practical. Once a plan is agreed, the same buttons ask how they feel about it, but only
> on the reply they actually go out under. A plan agreed with a goodbye shows the close instead, and the check comes
> when they return (record key `plan_agreed`). Feel the same or I'm not sure yet goes back to practical (record key
> `unsettled`), and the check comes again only for steps added or changed. A finish before the last stage comes when
> they say they already have what they came for (`facts._running_line`). Reworded 2026-12-01, because Lolly's
> threshold standard is binding (muhammad's ruling): her capsule specification and phases, and the PR 65 review,
> items 1 and 3. List D39.

On L1366–1367, replace "A set starts on a tap on Start for the offer still open (`taps.tap_event`), or on a typed yes
after its five steps when the reply moves to its first stage." with:

> A set starts on Try it or Start for the offer they can answer, tapped or typed whole (`taps.tap_event`), or on a
> typed yes while the offer is open when the reply opens its first stage (`decide.decide`).

In the tests on L1373–1376, replace `test_finish_before_the_last_stage_is_ignored` with
`test_finish_before_the_last_stage_opens_the_feelings_check`, and replace
`test_after_e_the_feelings_check_then_the_closing_buttons` with
`test_after_e_the_feelings_check_then_practical_effectiveness_and_one_conclusion`. Then add:

> `test_didnt_help_at_the_feelings_check_ends_the_set_as_not_helping_so_it_comes_back_when_they_ask` in
> `test_decide.py`; `test_a_plan_agreed_with_a_goodbye_gets_the_close_and_how_they_feel_when_they_come_back`,
> `test_feel_the_same_goes_back_to_practical_and_never_concludes` in `test_turn.py`.

### 1.28 D40, L1377 "The conclusion reinforces what they learned and the steps agreed…"

In the bold line, replace "it asks nothing new and comes only once the issue is resolved" with:

> it asks nothing new, names only a Library title the facts listed, and comes only once the issue is resolved

On L1381, replace "To build: plan Task 5; list D40." with:

> `phases.md` "effectiveness", `facts.JOBS`, `facts.resource_line`; question sentences are removed from the
> conclusion's text (`turn._apply`, `Decision.concludes`);
> `test_the_conclusion_asks_nothing_even_inside_its_text_and_the_trace_says_its_phase` in `test_turn.py`. List D40.

### 1.29 D42, L1388 "ABCDE is offered; Thought Reframe, Structured Problem Solving, ACT…"

On L1392–1393, delete "R122 and Lolly's practical help (11/20) need a set for the practical problem itself
(provisional P6; Not yet eval-gated);". It cites P6, which was retired on 2026-12-01.

On L1401, replace "To build: plan Tasks 3, 5 and 7; list D42." with:

> A thread whose framework row belongs to a paused framework has that row retired on its next turn, and the turn is
> in understand (`turn._respond`, `stale`;
> `test_a_running_row_of_a_framework_no_longer_active_is_retired_and_the_turn_is_in_understand` in `test_turn.py`).
> `test_abcde_is_the_only_framework_seeded`. List D42.

### 1.30 L1415 "`threads.understanding` is the thread record: Mani's notes, the sets declined and finished…"

On L1418–1419, replace "Shape: `{notes, questions, declined, finished, return_check, safety_settled, danger_reached,
worry_about, safety_end_check}`" with:

> Shape: `{notes, people, events, replies, pending_request, library, declined, finished, unhelped, phase, offer_made,
> offer_barred, offer_purpose, offer_kept, set_aside, safe_since, stepped_back, plan_agreed, unsettled, close_shown,
> concluded}` with the safety keys (`return_check`, `safety_settled`, `danger_reached`, `worry_about`, `worry_calm`,
> `safety_end_check`, and the plan-question keys as the safety round leaves them)

### 1.31 D43, L1447 "An open offer is read from the database, not from the buttons on screen."

On L1451–1453, replace "A lapsed offer (its row retired, phase null) is no longer open: an old button starts nothing
and a new offer may come (the final review, 2026-11-18, `test_an_offer_they_moved_past_is_no_longer_open_and_its_old_button_starts_nothing`)."
with:

> An offer is open only while its buttons are under Mani's last reply (`decide.offer_live`). One that lapsed (a
> safety exchange came between) is set aside at the start of the turn, so neither the facts nor code treat it as
> open, and it comes back only if they ask (`test_a_turn_after_a_safety_exchange_finds_no_open_offer_and_no_instruction_to_offer`,
> `test_an_offer_they_moved_past_is_no_longer_open_and_comes_back_when_they_ask` in `test_turn.py`).

On L1455, replace `test_a_typed_reply_to_the_lead_in_gets_the_five_steps_and_the_start_buttons` in `test_decide.py`
with `test_a_typed_reply_to_the_lead_in_keeps_the_offer_open_once_and_a_second_sets_it_aside` in `test_turn.py`. On
L1457, replace "To build: plan Task 3; list D43." with "List D43."

### 1b. Safety entries: pending muhammad's decision, text to follow

The four-outcome reading (2d8468de) replaces `ending_life` and `plan_stated` with one field, `Safety.own_life`. Every
entry below changes, but none is worded here. The wording follows the safety round's review.

Something else showed up while checking pointers. Commit 78a653ad (SAFE-REVERT-1, 2026-11-25) returned the crisis
code to main's, but the provisional decisions recorded the same day still describe the reverted code. Some of the
names below exist on neither main nor this branch for that reason.

| # | Entry (line, first words) | Why it changes |
|---|---|---|
| 1 | S1, L143 "DANGER clears only on a stated safety…" | Its entry (L786) names `says_safe`, which does not exist |
| 2 | S2, L145 "the reply to a first danger message about themselves names 988…" | Thoughts get 988 and her plan question and never pause; a plan pauses at once, on a first message too |
| 3 | S6, L151 and L809 "The pause is 15 minutes…" | `config.crisis_pause_seconds` defaults to 30 s since SAFE-REVERT-1; `paused_for` is not in the API (migration 049 stays, unread) |
| 4 | S7, L153 "`help_in_place` still suppresses the pause…" | muhammad's choice: a stated plan pauses even with help in place |
| 5 | S12, L159 and L858 "After a pause, "I'm fine" is accepted…" | `crisis.AFTER_PAUSE_FOLLOW_UP` does not exist |
| 6 | Safety entry, L673; the pause rule at L723 "Never a pause on the first danger message of a clear conversation" | A plan pauses on a first message; "a danger of no known kind needs `declined` too" against the ruling that an unknown kind gets her crisis text |
| 7 | L696–697, inside the safety entry | Names `crisis.names_help` and trace key `resources_added`, which do not exist |
| 8 | D25, L790 "The first danger message of each kind always names its help…" | Names `worry.Outcome.resources_due` and `crisis.names_help`, which do not exist; an act always names 911 (2d8468de) |
| 9 | L799 "A plan with no timeframe and the Risk Classification's HIGH phrases are danger…" | Names `safety.HIGH_RISK_PHRASES` and `raised_by_phrase`, and two tests that do not exist; a time or a place alone is not a plan (muhammad's choice) |
| 10 | D26, L809 | As row 3 |
| 11 | D27, L817 "While danger about a person is held, every reply that does not pause names 988…" | Names `crisis.names_help` and `crisis.DIRECTORY`, which do not exist |
| 12 | D28, L824 "Once suicidal thoughts are disclosed, Mani asks her plan question…" | Its pointers are `crisis.PLAN_QUESTION` and the record's plan-question keys, not `IMMEDIACY_QUESTION` or `worry_immediacy`; an answer after her plan question never pauses; the return check owes it to the next turn |
| 13 | L832 "Danger that paused the chat closes only on their word…" (CR-5) | Names `crisis.return_check_reply`, which does not exist (`crisis.RETURN_CHECK_REPLY` does) |
| 14 | L837 "Turns held for safety ask the model at reasoning effort "low"…" (CR-4) | `worry.HELD_REASONING_EFFORT` does not exist (reverted by SAFE-REVERT-1) |
| 15 | D29, L850 "Every help text and every refusal while a worry is held names 911, 988…" | Names `crisis.with_help`, `crisis.OUTSIDE_US` and a test, none of which exist |
| 16 | L865 "Admins resolve crisis events with a note…" (S16) | No resolve endpoint since SAFE-REVERT-1; its test does not exist |
| 17 | L1031 "After a pause, only a message that itself says the danger is still there…" | The return check comes first, then her plan question if never asked |
| 18 | L1068 "An unsure or danger read must say whose danger it is…" | `Safety._says_whose_danger` and its tests do not exist; nothing enforces `about` |
| 19 | L532 entry, sentence on L537 "A guarded (safety) turn's words lose nothing" | A guarded turn asks one question, its last; her plan question or the return check replaces the model's questions (bd01ebc6) |
| 20 | D22, L551 "Fixed safety text and guarded turns are never cut" | As row 19 |
| 21 | Not recorded: on a turn code's words replace, the notes say what was sent (`crisis.CRISIS_SENT_NOTE` and the other `*_NOTE` lines) | Needs an entry once the round is reviewed |
| 22 | Not recorded (I6): question sentences removed on the plan-question and pausing turns; an unknown kind of danger gets her crisis text | Needs an entry once the round is reviewed |

---

## 2. Decisions in force: added

Each is placed after the reworded D32 ("Every conversation gets the framework offer").

### 2.1 The arc

> - **The conversation's phases are understand, practical, effectiveness, conclusion and after, kept by code on the
>   thread record and moved from the reply's signals; every conversation can reach practical, effectiveness and one
>   conclusion whether or not the person takes the framework** (muhammad, 2026-12-01). Because in the live test of
>   2026-12-01 a lapsed offer or Keep chatting left the conversation in a phase with no way out: the Workplace
>   Directive chat set `plan_agreed` and `ready_to_conclude` at turns 15 and 17, and both were ignored (2026-12-01).
>   Design: `../docs/superpowers/specs/2026-12-01-arc-without-the-checklist-design.md`, sections 5.1 and 8.
>   - understand moves to practical when a set ends, or, once the offer was made or barred, when the reply sets
>     `ready_for_steps`.
>   - A plan agreed in understand after the offer goes straight to how they feel about it.
>   - practical moves to effectiveness on `plan_agreed`, effectiveness to conclusion on `ready_to_conclude`, and
>     conclusion to after.
>   - `not_helped` steps back to understand once, then to practical.
>   - A turn held for safety moves nothing.
>   - A stored phase that is not one of these is read as understand. The threads of the live test hold `free`, the
>     phase this replaced. Pending muhammad: see the rulings, R2.
>
>   The trace records `phase`, `phased`, `signals` and `refused`. `phase.after_turn`, `phase.current`,
>   `phase.RECORD_PHASES`, `decide._phased`, `Signals.ready_for_steps`, record key `phase`;
>   `tests/unit/test_phase.py`;
>   `test_an_offer_answered_in_prose_still_reaches_practical_effectiveness_and_one_conclusion` in `test_turn.py`.

### 2.2 Keep chatting

> - **Keep chatting skips the framework: Mani keeps talking with them, offers it again only if they ask, and moves on
>   to practical options, the effectiveness check and the conclusion when they want direction** (muhammad, Talha and
>   Arqam, 2026-12-01). Because her documents say Keep chatting "continues the conversation without requiring the
>   framework" and show nothing after it, so this path is ours and goes to Lolly in the end-of-day note for her review
>   (2026-12-01). `taps.tap_event` (Keep chatting sets the offer aside, never declines it), `decide._answered_offer`,
>   record key `set_aside` (`rec.on_ask_only`), `facts.ON_ASK`, `phase.after_turn`;
>   `test_keep_chatting_sets_the_offer_aside_and_never_declines_it` in `test_taps.py`,
>   `test_after_keep_chatting_an_offer_comes_only_when_they_ask_for_the_framework`,
>   `test_a_plan_agreed_in_understand_after_keep_chatting_asks_how_they_feel_with_her_three_buttons` in
>   `test_decide.py`, `test_keep_chatting_sets_the_offer_aside_and_it_comes_back_only_when_they_ask` in `test_turn.py`.
>   Lolly to confirm.

### 2.3 The offer survives a typed reply; her labels typed whole act

> - **An offer answered in their own words, with neither her button nor a clear no, stays open once with the same
>   buttons under Mani's answer, and a second such answer sets it aside; her labels typed whole (Try it, Tell me more,
>   Keep chatting, Start ABCDE, in any case, end punctuation ignored) act as the buttons whatever the last reply
>   showed** (muhammad, 2026-12-01). Because in the live test any typed reply to the offer made it lapse for good, and a
>   typed "Try it" after a lapsed offer never started ABCDE (2026-12-01). The arc design, sections 5.3 and 8.
>   - A clear no is the model's `action: stop`, and it declines the offer.
>   - A label inside a longer sentence is not a label.
>   - Try it and Start ABCDE start the framework when an offer is open, or when one was set aside and an offer is
>     permitted. Never after a set worked through to its feelings check.
>   - A lapse is a set-aside.
>
>   `decide._answered_offer`, record key `offer_kept`, `facts._offer_line`, `taps.typed_label`,
>   `taps.find_tapped_prompt`, `decide.set_aside_offer`;
>   `test_prose_under_an_open_offer_keeps_it_open_once_with_the_same_buttons`,
>   `test_a_second_prose_reply_under_the_offer_sets_it_aside_with_no_buttons` in `test_decide.py`;
>   `test_her_labels_typed_whole_are_read_in_any_case_and_with_end_punctuation`,
>   `test_a_typed_label_answers_an_offer_that_was_set_aside_as_it_would_an_open_one` in `test_taps.py`;
>   `test_try_it_typed_with_a_full_stop_starts_the_set`, `test_start_abcde_typed_after_keep_chatting_starts_the_set`
>   in `test_turn.py`.

The design (sections 5.3 and 8) treats these as one decision about her offer, so they are one entry. If muhammad
wants them apart, split it at "; her labels typed whole".

### 2.4 Each turn's system prompt (first plan, Task 7, never recorded)

> - **Each turn's system prompt is the core (`mani.md`), the style's file (its behaviour and two or three of Lolly's
>   exchanges for the turn's phase, never lines to reuse), the phase's job (`phases.md`), the framework guide while
>   the framework is offered or running or may be offered, what is known of the person and the summary, under 20,000
>   characters with the longest summary** (muhammad, 2026-12-01). Because Lolly's threshold standard is binding
>   (muhammad's ruling, 2026-12-01), and the core had grown to 47,698 characters of rules where her phases and
>   exchanges set the behaviour (2026-12-01). A turn held for safety reads the style's safety exchanges and the
>   safety job in place of its phase's. `facts.system_prompt`, `facts.prompt_phase`, `facts.STYLE_SECTIONS`,
>   `cache.REQUIRED_PROMPTS` (`mani`, `style_directive`, `style_reflective`, `style_supportive`, `phases`);
>   `test_no_system_prompt_reaches_twenty_thousand_characters` in `test_facts.py`,
>   `test_each_style_file_holds_two_or_three_of_her_exchanges_per_phase_from_its_own_conversations` in
>   `test_composer.py`.

2.4 is a first-plan item (Task 7), found while checking the status header.

---

## 3. Retired or stale

| # | What | Proposed |
|---|---|---|
| 1 | I6's "ceiling of 3" and "phase free after a set-aside" | No entry: both were built, never recorded, and are retired by the arc (`OFFER_CEILING`, `phase.FREE` deleted) |
| 2 | I6's "typed-answer rule", "set aside on every ended offer", "a stop counts as the one close", "not_helped ends a running set" | Recorded by 2.3, 2.2, 1.25 and 1.27 |
| 3 | D15, L433 "I'm not going anywhere" is cut…": its record says the once-only comfort cut is retired, but `enforce.sent` still calls `enforce.without_repeated_comfort` (list E6 was never built), and `check._guesses` (L436) no longer exists | muhammad's choice. (a), recommended: remove the cut in a small code task, then on L440–441 replace "To build: plan Task 2; list D15, E6 and C8." with "`enforce.without_repeated_comfort` and `check._guesses` were removed (2026-12-01); list D15, E6 and C8." (b) Keep the cut until Lolly answers A3, and say so in the entry |
| 4 | D23, L593 (pop-up buttons Get help now \| Go to Library): the clients do not match. chat-tester `crisis_pause.GO_TO_LIBRARY` is "Go to library", and mobile `visitLibrary` is "Visit library" (`mobile/src/dictionaries/en.json:149, 248`) | On L601–602, replace "To build: plan Task 3; list D23." with: "Not yet in the clients: the chat-tester says "Go to library" and mobile "Visit library"; list D23." Fix in a client task |
| 5 | Status, L7 "## Status, 2026-11-25"; L10–11 "`pytest` runs 599 tests…"; L12–13 "…3 active frameworks and 2 active prompts seeded (`mani`, `summarization`)" | Heading: "## Status, 2026-12-01". L10: "Tests: `pytest` runs <N> tests, all passing against the local database (2026-12-01, after the safety round)". N is counted when this is applied, after a re-seed and the full suite. L13: "1 active framework (ABCDE) and 6 active prompts seeded (`mani`, `style_directive`, `style_reflective`, `style_supportive`, `phases`, `summarization`)" |
| 6 | Status, L43–45 "Every turn's system prompt is `mani.md`, then the framework guide…" | "Every turn's system prompt is `mani.md`, the style's file and its exchanges for the phase, the phase's job from `phases.md`, the framework guide when it is offered, running or may be offered, then what is known of the person (`facts.system_prompt`; see "Each turn's system prompt" in Decisions in force)." The rest of L44–45 stays |
| 7 | What the service does: L60–61 ("a tap on Not sure gets the framework's five steps…"), L62–68 ("The system prompt is `content/prompts/mani.md`, the framework guide…"), L69–71 (the `TurnReply` fields), L87–88 ("After a framework's last stage come the closing choices Continue chatting and Visit library.") | L60–61: "a tap on Tell me more gets her explanation for their style with Start ABCDE \| Keep chatting (`turn._explained`, `turn._fixed_step`)". L62–65: as row 6. L69–71: "`text`, `question`, `said`, `people`, `events`, `request_open`, `action` (none, offer, finish, stop, library), `framework`, `stage`, `safety`, `notes`, `library`, `resource`, `title`, `corrected` and `signals`". L87–88: "After a framework's last stage, how they feel is asked, then the practical phase, the effectiveness check and the conclusion with Continue chatting \| Go to Library." |
| 8 | Open decisions, L1562–1563 "R91 lets a declined set come back "if the user requests it"; code now refuses…" | Replace with: "Settled 2026-12-01: an ask brings a declined, set-aside or not-helping framework back (R91); one worked through is never offered again (R92)." |
| 9 | Open decisions, L1584–1586 "Tell the client (2026-11-17) how an offer comes now…no count of messages" | Replace with: "Tell the client (2026-12-01): the offer comes in every conversation, from the 5th message and by the 8th, with what Keep chatting does and her question 16 (the end-of-day note of 2026-12-01)." |
| 10 | Retired entry, L1136–1137 "…a set declined or finished is never offered again (see "When to offer a set")" | Append: "(since 2026-12-01 an ask brings a declined set back; see "Every conversation gets the framework offer")." |
| 11 | Stale `mani.md` section pointers in entries not otherwise reworded. The core was rebuilt on 2026-12-01, and its sections are now "Hearing them", "Framework and progression", "Cadence", "How you sound", "Professional boundaries", "Safety" and "What you fill in" | L353 (D8) `mani.md` ("How you listen", "Inside the set of questions") → `mani.md` "Hearing them", `phases.md` "abcde"; L371 ("Simple English in every style…") `mani.md` → `mani.md` "Hearing them" and "How you sound"; L490 ("An example, draft or wording…") and L1104 (D31) `mani.md` ("How you listen") → `mani.md` "Hearing them"; L492 (good-day check-in) `mani.md` → `mani.md` "Hearing them"; L505 (D21) `mani.md` ("How you listen", "How a reply looks") → each style file's "understand" exchanges and `phases.md` "understand"; L544 (in 1.18) `mani.md` ("when a question helps…") → `mani.md` "Cadence"; L1328 ("The offer names its set…") `mani.md` "Offering the set of questions" → `phases.md` "understand"; L1372 (in 1.27) `mani.md`'s "Inside the set of questions" → `phases.md` "abcde" |
| 12 | Stale test names in entries not otherwise reworded | L480 `test_the_reply_the_steps_follow_begins_no_stage` → `test_the_reply_that_offers_begins_no_stage`; L778 `test_a_finish_after_danger_sends_the_end_check_then_the_close` → `test_a_finish_after_danger_sends_the_end_check_then_the_feelings_check` (that line is in the safety entry, so it waits for 1b) |
| 13 | Journal: `mani-vault/Journal/lolly-threshold-standard-2026-12-01.md` | First line under its frontmatter: "> Superseded 2026-12-01 (the design's offer on problem, cost and want, and the `free` phase) — see [[arc-without-the-checklist-2026-12-01]]". The arc gets a journal note of its own in Step 3 |

---

## 4. Requirements rows (`docs/client/requirements.md`)

No row is deleted. Each change adds to the Notes column, at its end.

| # | Row (line) | Proposed addition to Notes |
|---|---|---|
| 1 | R91, L117 | "2026-12-01: an ask for the framework (her label typed, or asking for it in other words) brings a declined or set-aside one back; otherwise it is not offered again (`decide._offer`, `rec.on_ask_only`)." |
| 2 | R92, L118 | "2026-12-01: a framework worked through to its feelings check is never offered again; one ended because it was not helping comes back if they ask (`rec.completed`, `rec.unhelped`)." |
| 3 | R162, L188 | Replace "The Decision "When to offer a set is the model's judgment" already has no count." with: "2026-12-01: the arc sets a floor (no offer before their 5th message) and an owed line (the facts ask for the offer from their 8th), knowingly against "no fixed number of exchanges"; her own offers come at their 5th and 7th messages. See Conflicts." The sentence on the regression suite is stale (see row 10) |
| 4 | R195, L221 | "2026-12-01 (arc design, `docs/superpowers/specs/2026-12-01-arc-without-the-checklist-design.md`): every conversation gets the offer and can reach practical, effectiveness and one conclusion whether or not the person takes the framework; after Keep chatting the path is ours (her documents show nothing after it), sent to her for review in the end-of-day note of 2026-12-01." |
| 5 | R196, L222 | "2026-12-01: an offer answered in their own words keeps its buttons once; her labels typed whole act as the buttons; Keep chatting sets the framework aside, offered again only if they ask. Feel the same or I'm not sure yet goes back to practical, and the check is asked again only for steps added or changed." |
| 6 | R197, L223 | "2026-12-01: the offer is made once MANI can say why the framework fits, and by the person's 8th message at the latest; whether some conversations may skip it is her question 16." |
| 7 | R198, L224 | "2026-12-01: each style's prompt says most replies are two to four sentences and one question; a plan is said once and never recapped; after "this isn't helping" the reply asks the one question that turns back to what is unresolved." |
| 8 | R203, L229 | "2026-12-01: how they feel about the plan is asked only on a reply its buttons go out under; Feel the same or I'm not sure yet never leads to the conclusion." |
| 9 | R204, L230 | "2026-12-01: the conclusion names only a Library title in the list; a title not in it is removed with its sentence, and her section line stands in." |
| 10 | Conflicts row, L414 ("…it should not require a fixed number of exchanges") | Replace "The Decision "When to offer a set is the model's judgment" already has no count." with "The Decision "No offer before the person's 5th message" (2026-12-01) sets a floor and an owed line, knowingly, until she answers question 16." Replace the "Updated?" cell with: "Partly: the suite's offer-by-the-fifth check was removed (2026-11-25); the arc's floor and owed line stand against her answer, pending Lolly." |
| 11 | R206 to R218 (safety rows, L232–244) | Pending with 1b: notes follow the safety round's review |

**Open question 16**, added at the end of "Open questions for the client" (before L338):

> - **Question 16, the end-of-day note of 2026-12-01**: may MANI ever skip the framework offer? For example when the
>   person says at the start they want no framework, is too overwhelmed, is sharing good news, or asks a plain
>   practical question. Until she answers, the offer is made in every conversation that is not held for safety (the
>   team's decision of 2026-12-01: muhammad, Talha, Arqam). Recommended: skip it when they say they want no framework
>   and on a good-day check-in; offer it in the other two.

---

## 5. Release note ("Before it takes real traffic", L1475)

On L1477–1482, replace from "Release order for the fix wave of 2026-11-25" to the end of the paragraph with:

> Release order: migrations 044 → 047, 049, 050 (all additive; this branch adds none), then the deploy and
> `scripts/seed.py` in one window: the code requires the `style_directive`, `style_reflective`, `style_supportive`
> and `phases` prompt rows (`cache.REQUIRED_PROMPTS`), so a deploy before the seed fails every turn until the seed
> runs. Seeding first runs the code still deployed against the rebuilt core for the minutes between, which weakens
> replies but fails none. Seed immediately before the deploy, in one window. Then `scripts/seed_exercises.py` and the MP3s when the recordings are available; until then the library's topics are
> the existing categories. Threads already open keep working: a stored phase that is not one of the record phases
> reads as understand, and a framework row of a paused framework (Thought Reframe) is retired on its next turn. Full
> checklist: `docs/release/2026-11-25-release-checklist.md` (its step 8 runs the seed).

That replacement drops the `supabase/after-deploy/051_drop_unused_pause_and_pacing_columns.sql` step, which
SAFE-REVERT-1 deleted on 2026-11-25. Then, in item 2 (L1494–1495), replace "the turn refuses to load without the
`mani` row (`cache.REQUIRED_PROMPTS`)" with:

> the turn refuses to load without the `mani`, `style_directive`, `style_reflective`, `style_supportive` and `phases`
> rows (`cache.REQUIRED_PROMPTS`)

---

## 6. Eval items for muhammad's choice (we write and run no evals)

| # | Item | Options | Recommended |
|---|---|---|---|
| 1 | `evals/regression/scenarios.json` TC-04, "The three lead-in buttons give three different experiences" (Not sure, Show me how, Give me a tool), and TC-05, "A clear belief in the first message is not a reason to offer early" (offer gated on the belief) | Retire both; or rewrite TC-04 for Try it \| Tell me more \| Keep chatting and TC-05 for the 5th-message floor | Retire; the browser run checks her buttons |
| 2 | `evals/cases.json` `rule-stage-line` (a "Not sure" turn of the five-steps flow), plus cases that check retired rules: `rule-directive-short` and `max_sentences` (D3, D22), `rule-directive-open-question` (D14), `rule-start-bridge` (D20), `rule-no-offer-on-second-message` (the floor is the 5th) | Retire them; or update each to her standard | Retire |
| 3 | `evals/run_eval.py` builds the prompt the turn no longer sends: `mani.md` plus the framework guide (L310), with no style file, phase job or `facts.system_prompt` | Retire `run_eval.py` with the "evaluation is the gate" decision (row 6); or rebuild it on `facts.system_prompt` | Retire |
| 4 | `tests/unit/test_eval_checks.py::test_a_case_after_the_feelings_check_gives_the_model_the_turns_own_facts` requires every "ABCDE's last stage is done" fact in `evals/cases.json` to equal `facts._running_line`, so a facts change edits the fixture three times | Delete the test (and the file's other checks if `run_eval.py` is retired); or accept the fixture upkeep | Delete with item 3 |
| 5 | `test_eval_checks.py::test_a_directive_reply_over_three_sentences_fails` cites a retired decision ("Directive is two or three short sentences") | Delete with item 2's `max_sentences` | Delete |
| 6 | Decision in force L241 "The evaluation is the gate for every change to the prompt or the model" against muhammad's standing rule (browser runs and Claude's reading, never evals) | Retire the decision ("Retired 2026-12-01: … Because muhammad tests in the browser with the chat-tester and has Claude read every reply; no eval is written or run"); or keep it | Retire, with the exact text shown to him first |

Also stale, no choice needed: the prose in `evals/regression/scenarios.json` (lines 10, 29, 58, 69, 79, 270, 275)
names retired labels. It goes with item 1.

---

## 7. The note for Lolly (end of day, 2026-12-01)

Subject: What Keep chatting does now, and one question

> Hi Lolly,
>
> A short update on how MANI handles the framework.
>
> MANI now offers the framework in every work and personal conversation, once it understands what is going on and how
> it affects the person, and always before talking about practical steps. It never offers it while a safety concern
> is open.
>
> **What Keep chatting does.** Your documents say Keep chatting carries on without the framework, but they don't show
> what comes next, so this is our proposal for you to check. When someone taps Keep chatting, MANI keeps talking with
> them about what they brought and does not offer the framework again unless they ask for it. When they are ready to
> act, MANI moves on as it would after the framework:
>
> 1. it explores practical options with them;
> 2. it asks how they feel about the plan, with Feel better, Feel the same and I'm not sure yet;
> 3. it closes with a short conclusion, a Library recommendation, and Continue chatting or Go to Library.
>
> Two more things: if someone types an answer instead of tapping a button, MANI answers them and shows the same
> buttons once more. Typing "Try it" works the same as tapping it.
>
> **Question 16.** Should MANI ever skip offering the framework? For example, when someone:
>
> - says at the start that they don't want a framework;
> - is too overwhelmed to take one on;
> - is sharing good news;
> - only asks a plain practical question.
>
> Until we hear from you, MANI offers it every time.
>
> **What the retest will show you.** We will run fresh conversations in all three styles, with a person who answers
> naturally, plus your nine conversations to check every button and fixed line, plus the safety conversations. We will
> send you the conversations along with what still falls short of your standard, so you can judge them yourself.
>
> muhammad

---

## 8. Rulings made on muhammad's behalf

One line each, with what it costs if wrong. Rulings later overturned in the ledgers, and process rulings, are
listed at the end without a cost.

**From the arc ledger (`.superpowers/sdd/2026-12-01-arc-without-the-checklist/progress.md`)**

| # | Ruling | Cost if wrong |
|---|---|---|
| R1 | Feel the same or I'm not sure yet, with neither `ready_to_conclude` nor `not_helped`, returns the phase to practical; `not_helped` keeps the step back | One transition to change |
| R2 | **A stored phase that is not one of the record phases reads as understand.** That covers threads left in `free` by the live test. Read it as compatibility code, which needs your approval under CLAUDE.md | If you call it compatibility: one line to remove (`phase.current`), and those threads fail their next turn |
| R3 | With no active framework, the offer counts as barred, so understand can move on | Without it, every conversation dead-ends whenever ABCDE is inactive |
| R4 | Design section 8's `ready_to_conclude` is honoured from understand after the offer was made or barred, and still goes through how they feel first | A plan agreed after Keep chatting could skip the check, or never conclude |
| R5 | `mani.md`'s descriptions of `ready_for_steps` and `framework_barred` were dropped to save about 280 characters; the schema's field descriptions carry them | The model reads the signals only from the schema |
| R6 | An explicit ask for the framework wins over a plan waiting for its check: the framework is answered first, the check comes after | The effectiveness check comes one turn later |
| R7 | A refused Library title is matched as whole words (apostrophes and quotes folded); if removing it would empty the conclusion and no section is known, the text goes out as written and the refusal is traced (no wording of ours) | In that rare case a wrong title reaches the person |
| R8 | `check.due` stays the safety and enabled gate; when the question will drop, the repair runs on the reply with its question blanked | A repair call for text problems only, about 8 s at most |
| R9 | After a Feel-the-same return, `plan_agreed` is set only for steps added or changed since the check (her "do not repeat an assessment unnecessarily") | A changed plan could go without a second check if the model misjudges "changed" |
| R10 | Her Directive three-approaches reply is restored as the one exchange longer than 70 words (the plan's cap contradicted her length line) | Directive's practical replies could run long |
| R11 | Her D5 line ("a choice on a condition is not their decision") is restored in understand, and the no-recap line moved into effectiveness | None beyond prompt length (157 characters spare) |
| R12 | Also in that round: her turn-back reply in Directive's abcde section; the numbness bullet cut to one sentence; Supportive's E exchange restored from her Personal chat; "never ask what it costs them" narrowed to the literal question; the offer's purpose reworded to her Phase 2 sentence | Each is one prompt line to revert |
| R13 | Safety: stop patching the flags (CLAUDE.md patch limit) and bring you one ordered field | **Settled: you approved it, 2026-12-01** |

**From the first plan's ledger (`.superpowers/sdd/2026-12-01-lolly-threshold-standard/progress.md`)**

| # | Ruling | Cost if wrong |
|---|---|---|
| R14 | "After a set" means a framework is in the record's `finished` list | One condition to change |
| R15 | `check._guesses` is retired with C5 (readings marked as guesses) | One function to restore |
| R16 | The `abcde.md` explanation edit ("technique" → "framework") needs no requirements note; her texts replaced it | One note row |
| R17 | A refused offer's lead-in still goes out, with no buttons; the defence is the facts line that says when an offer would be refused | A dangling offer sentence when the model offers anyway (watch `refused: "offer"` in the retest) |
| R18 | After the step back, the facts name the job ("ask the one question that turns back…"), and `ready_for_steps` moves understand to practical (her Personal conversation) | One transition |
| R19 | `not_helped` while ABCDE runs ends the set, keeps it in `finished` and `unhelped`, and steps back to understand once | The set could have gone on |
| R20 | The resource title is checked on the effectiveness turn that writes the conclusion | None |
| R21 | The practical facts line uses her two sentences: options may be set out together; the chosen approach's steps come one at a time | Prompt line |
| R22 | `enforce.directive_trimmed` removed (approved list D22 and E3; the plan had left it out) | Directive replies run long; the retest measures it |
| R23 | The stage line is never a heading (M25), kept until Lolly answers A5 | One prompt line |
| R24 | Asking for the framework brings it back after a set-aside, a typed no, or a set that ended as not helping (I4) | A misread ask brings back a framework they declined |
| R25 | A stop before the conclusion marks only that the close was shown, so the conclusion still comes if they carry on (M8) | None found |
| R26 | Safety, first plan: her plan question only after "thinking of ending my life", never after an act already taken | Superseded by the four-outcome reading you approved |
| R27 | Safety: a pausing turn with no stated kind gets her crisis text | Pending with 1b |
| R28 | Safety: the model's question sentences are removed on the plan-question and pausing turns, which overrides "a guarded turn keeps its words" | Pending with 1b |
| R29 | Safety: the facts say when the plan question was asked in this worry | Pending with 1b |

**Design calls the designer made (arc design, section 8), approved with the spec, which you can still overrule**

| # | Call | Cost if wrong |
|---|---|---|
| R30 | The offer is owed from the 8th message (the facts say "Introduce the framework in this reply") | Against R162's "no fixed number"; question 16 may change it |
| R31 | A lapse is a set-aside: after two untapped replies, the offer comes back only when they ask | A person who meant yes must ask |
| R32 | A typed label is the whole message, trimmed of spaces and end punctuation, in any case | "let's try it" starts nothing; the model's `asks_for_framework` covers it |
| R33 | Length is held by the prompt and her exchanges only, with no code cap until the retest measures it | Replies may stay long into the retest |

The safety calls in section 8 (return check first, `plan_stated` for themselves only, the three-message window) are in
1b.

**Not listed with a cost:** process rulings (task order, review waves, the draft started before Task 4), and rulings
later overturned in the ledger (a stop marking the conversation concluded; after the step back, the `wants_change`
signal, which the arc removed). The parked lapsed-offer finding is closed by 2.3 (`decide.offer_live`).
