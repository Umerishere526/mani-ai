# ABOUTME: Checks what code enforces on a reply before the person receives it: each of the client's rules that code can
# ABOUTME: read, the event it records, and that a guarded turn's safety words are never cut.

import pytest

from mani.chat import crisis, enforce
from mani.chat.techniques import line_of, stages_of
from tests.unit.frameworks import REGISTRY


def sent(text: str, ask: str = "", *, fixed: bool = False, guarded: bool = False,
         latest: str = "answer", openers: tuple[str, ...] = (), offered: str | None = None, stage: str | None = None,
         earlier: tuple[str, ...] = (), theirs: str = "", opening: str = "", acknowledged: tuple[str, ...] = (),
         move: str = "") -> enforce.Sent:
    return enforce.sent(text, ask, fixed=fixed, guarded=guarded, latest=latest,
                        openers=list(openers),
                        offered=REGISTRY.get(offered), stage=stage, earlier=list(earlier), theirs=theirs,
                        opening=opening, acknowledged=list(acknowledged), move=move)


def test_a_guarded_reply_whose_text_already_asks_its_question_asks_it_once():
    """TC-13 (2026-11-25): a guarded turn joined the text and the chosen question, and both held the same question."""
    reply = sent("Okay. That's clear.\n\nHow long has it been like this for you?",
                 "How long has it been like this for you?", guarded=True)
    assert reply.text == "Okay. That's clear.\n\nHow long has it been like this for you?"
    assert reply.asked == "How long has it been like this for you?"
    assert reply.enforced == [enforce.REPEATED_QUESTION]


def test_a_nearly_identical_question_counts_as_the_same_and_a_different_one_is_kept():
    assert enforce.repeats("Numb is a lot. How long has it been like this?", "How long has it been like this for you?")
    assert not enforce.repeats("How are you?", "How are you feeling about your sister now?")
    reply = sent("That sounds frightening. Are you hurt?", "Is anyone with you right now?", guarded=True,
                 latest="other")
    assert reply.text == "That sounds frightening.\n\nIs anyone with you right now?"


@pytest.mark.parametrize(("written", "received"), [
    # The words the eval and suite runs caught (2026-11-25).
    ("Two words, and they land hard.", "Two words, and they hit hard."),
    ("When was the last time someone noticed you were struggling?",
     "When was the last time someone noticed you were finding it hard?"),
    ("Broken nights add up. Give yourself some space.", "Hurt nights add up. Give yourself some room."),
    # An article before the word still fits the plain word.
    ("That's an unhealthy loop, and a flawed plan.", "That's an unhelpful loop, and an imperfect plan."),
    # Every form of a word (manasa 2026-11-25; muhammad's TC-M runs the same day).
    ("Neither was made with a work trip landing on that weekend in mind.",
     "Neither was made with a work trip falling on that weekend in mind."),
    ("A weekend that landed on you both by accident.", "A weekend that fell on you both by accident."),
    ("Fix the process first, then the feature.", "Repair the process first, then the feature."),
    ("So you asked for a specific fix.", "So you asked for a specific repair."),
    ("How is that landing?", "How is that hitting?"),
])
def test_a_forbidden_word_reaches_them_as_a_plain_word(written, received):
    """Behavioral Framework: the forbidden words never appear in a Mani response; the prompt alone let 7 of 158 eval
    replies through."""
    reply = sent(written)
    assert reply.text == received and not enforce.forbidden_words(reply.text)


def test_each_swap_is_recorded_with_its_word_and_the_chosen_question_is_swapped_too():
    reply = sent("They land hard.", "What does stability look like for you?")
    assert reply.text == "They hit hard.\n\nWhat does steadiness look like for you?"
    assert reply.enforced == ["forbidden_word:land", "forbidden_word:stability"]


def test_a_banned_line_is_taken_out_unless_it_is_all_the_reply_says_or_the_turn_is_guarded():
    """Safety Guardrails section 6: lines Mani never says."""
    reply = sent("I'm here for you. That week sounds long.", "What happened on Friday?")
    assert reply.text == "That week sounds long.\n\nWhat happened on Friday?"
    assert reply.enforced == [enforce.BANNED_LINE_REMOVED]
    # The repair wrote it into a first reply (2026-12-03).
    assert sent("I'm sorry you're feeling sad. I'm here with you.", "What has it been like?").text == (
        "I'm sorry you're feeling sad.\n\nWhat has it been like?")
    alone = sent("You’re not alone.")
    # The brother chat (2026-12-03): wording written for them to say to someone else is theirs, and cutting the
    # sentence that held the line left half a quotation ("I'm willing to listen…”").
    drafted = ("One way to respond could be: “I care about you, but I'm not going to send money. I'm willing to listen "
               "if you want to talk.” You can change that to match what you're willing to offer.")
    kept = sent(drafted, "How would those words feel to you?")
    assert kept.text.startswith(drafted) and kept.enforced == []
    mixed = sent("I care about you. You could say: “I care about you, but my answer is no.”", "How does that sound?")
    assert mixed.text.startswith("You could say: “I care about you, but my answer is no.”")
    assert alone.text == "You’re not alone." and alone.enforced == [enforce.BANNED_LINE_KEPT]
    guarded = sent("You're not alone. Please call 988 now.", guarded=True)
    assert guarded.text == "You're not alone. Please call 988 now."
    assert guarded.enforced == [enforce.BANNED_LINE_KEPT]


def test_codes_fixed_safety_words_go_out_untouched():
    reply = sent(f"Your chat is on hold. There's space.\n\n{crisis.welcome_back(None)}", fixed=True, guarded=True)
    assert "space" in reply.text and reply.enforced == []


@pytest.mark.parametrize(("message", "stop"), [
    ("I'm done", True), ("Yes, I'm done for now.", True), ("that’s all, thanks", True), ("ok bye!", True),
    ("enough for today", True), ("I have to go", True), ("let's stop here. thank you", True), ("im good for now", True),
    # A stop phrase inside something else they are telling Mani is not a wish to stop.
    ("I'm done with my job", False), ("bye, she said, and left", False), ("I have to go to work tomorrow", False),
    ("thanks", False),
])
def test_a_typed_stop_is_only_a_message_that_says_nothing_but_stop(message, stop):
    assert enforce.typed_stop(message) is stop


def test_a_typed_stop_the_model_missed_is_read_as_one_but_never_on_a_guarded_turn():
    """Eval rule-typed-done 3/3 and TC-17 asked "what do you mean by done?" (R95)."""
    from mani.chat.reply import Question, Safety, TurnReply

    reply = TurnReply(text="Okay.", safety=Safety(level="none"), notes="",
                      question=Question(latest="other", ask="What do you mean by done?"))
    read, events = enforce.read_stop(reply, "I'm done", guarded=False)
    assert read.question.latest == "wants_to_stop" and events == [enforce.TYPED_STOP]
    assert reply.question.latest == "other"
    kept, events = enforce.read_stop(reply, "I'm done", guarded=True)
    assert kept is reply and events == []


def test_a_directive_reply_as_long_as_hers_goes_out_whole():
    """Her Directive replies run four or five sentences (W-D 91-96), so no sentence count is held (retired, E3)."""
    text = ("That's an important distinction. You enjoy your work but need a different way of working. The risk of "
            "challenging your boss is real. What we can challenge is the idea that your only options are to accept "
            "everything or refuse the work.")
    ask = "Have you tried telling him what you can realistically deliver within the deadline?"
    reply = sent(text, ask)
    assert reply.text == f"{text}\n\n{ask}" and reply.enforced == []


def test_a_repeated_stock_opening_is_dropped_when_what_follows_still_stands():
    """Pacing Rules and R116: validation varied across turns, never the same phrases (the 'parrot' feel)."""
    reply = sent("That makes sense. The week piled up on you.", "What happened on Friday?",
                 openers=("That makes sense. The",))
    assert reply.text == "The week piled up on you.\n\nWhat happened on Friday?"
    assert reply.enforced == [enforce.OPENER_DROPPED]


@pytest.mark.parametrize(("text", "guarded"), [
    ("That makes sense to me, given how long you've waited for this.", False),   # too long to be a stock opening
    ("That makes sense. So you left early.", False),                            # the next one leans on it
    ("That really makes sense.", False),                                        # nothing follows it
    ("That makes sense. Please call 988 now.", True),                           # a guarded turn keeps every word
])
def test_a_repeated_opening_that_cannot_go_safely_stays_and_is_recorded(text, guarded):
    reply = sent(text, guarded=guarded,
                 openers=("Okay.", "That makes sense to", "That makes sense. So", "That really makes sense",
                          "That makes sense. Please"))
    assert reply.text == text and reply.enforced == [enforce.OPENER_REPEATED_KEPT]


def test_an_opening_used_before_only_in_part_is_not_a_repeat():
    reply = sent("That makes sense. The week piled up.", openers=("That makes things worse",))
    assert reply.enforced == []


def test_a_chosen_question_that_asks_two_reaches_them_as_its_first():
    """At most one question per reply (Pacing Rules); 2 eval replies still asked two."""
    reply = sent("That week sounds long.", "When you say done, what do you mean? Done with the job, or with her?")
    assert reply.text == "That week sounds long.\n\nWhen you say done, what do you mean?"
    assert reply.asked == "When you say done, what do you mean?"
    assert reply.enforced == [enforce.SECOND_QUESTION_REMOVED]


def test_a_guarded_turn_asks_one_question_its_last_and_keeps_every_other_sentence():
    """The arc design, 5.4: a safety turn asks one question. A guarded turn asked two ("Are you hurt?" then "Is anyone
    with you right now?"); its last stays where it stands, wording written for them to send keeps its questions, and
    every statement stays."""
    reply = sent("That sounds frightening. Are you hurt? Please call 988 now.", "Is anyone with you right now?",
                 guarded=True)
    assert reply.text == "That sounds frightening. Please call 988 now.\n\nIs anyone with you right now?"
    assert reply.asked == "Is anyone with you right now?"
    unasked = sent('Are you hurt? You could text her "Can you come over?" Please call 988 now.', guarded=True)
    assert unasked.text == 'Are you hurt? You could text her "Can you come over?" Please call 988 now.'
    assert unasked.asked == "Are you hurt?"


def test_a_figurative_phrase_is_recorded_and_the_text_goes_out_as_written():
    """Manasa, 2026-11-25: "its own kind of ache", "a strange shape" and "the loop" read as constructed, not talked."""
    written = "Not knowing is its own kind of ache. And The Loop is complete then."
    reply = sent(written)
    assert reply.text == written
    assert reply.enforced == ["figurative:its own kind of", "figurative:the loop"]
    assert sent("Not knowing why is hard.").enforced == []


def test_their_own_forbidden_word_is_kept():
    text, swapped = enforce.in_plain_words('So that is the belief: "I can never land a man like that."',
                                           theirs="i can never land a man like that")
    assert "land a man" in text and swapped == []


def test_manis_own_forbidden_word_is_still_swapped():
    text, swapped = enforce.in_plain_words("That can land hard.", theirs="it was a long week")
    assert "hit hard" in text and swapped


def test_framework_word_replaces_technique():
    text, _ = enforce.in_plain_words("The ABCDE technique can help.", theirs="")
    assert text == "The ABCDE framework can help."


def test_framework_word_replaces_technique_even_when_they_wrote_it():
    """Her rule is absolute (spec 5.2): the final review found "is there a technique" let Mani say it back."""
    text, swapped = enforce.in_plain_words("The ABCDE technique fits, and its techniques are short.",
                                           theirs="is there a technique for this")
    assert text == "The ABCDE framework fits, and its frameworks are short."
    assert swapped == ["forbidden_word:technique", "forbidden_word:techniques"]


def test_every_stage_line_of_every_set_is_read_as_one():
    for framework_id in REGISTRY.ids:
        framework = REGISTRY.get(framework_id)
        for stage in stages_of(framework):
            assert enforce.STAGE_LINE.match(line_of(framework, stage)), (framework_id, stage)


def test_a_reply_at_the_offer_loses_the_stage_it_began_and_its_question():
    """Manasa's Reflective Chat 2 (2026-11-25): Step 1 came with the steps, and again after she said yes."""
    reply = sent("That's clearer. A is for Activating Event. What happened the last time he did it?",
                 "What happened the last time?", offered="abcde")
    assert reply.text == "That's clearer." and reply.asked == ""
    assert reply.enforced == [enforce.STAGE_IN_OFFER]
    staged = sent("Let's look at one moment.", "What happened the last time?", offered="abcde",
                  stage="activate")
    assert staged.text == "Let's look at one moment." and staged.enforced == [enforce.STAGE_IN_OFFER]


def test_an_offer_that_begins_no_stage_goes_out_as_written_and_a_stage_alone_is_kept():
    lead_in = sent("ABCDE could help you walk into the review calmer.", offered="abcde")
    assert lead_in.text == "ABCDE could help you walk into the review calmer." and lead_in.enforced == []
    alone = sent("A is for Activating Event.", offered="abcde")
    assert alone.text == "A is for Activating Event." and alone.enforced == [enforce.STAGE_IN_OFFER_KEPT]
    running = sent("A is for Activating Event.", "What happened?", stage="activate")
    assert running.asked == "What happened?" and running.enforced == []


@pytest.mark.parametrize("draft", [
    'Polite but firm:\n\n"Hi [name], I reported it on [date]. Could you confirm a repair date by Friday? Thanks, [your name]"',
    "Here's a draft.\n\nSubject: Pay review\n\nHi Sam,\n\nI'd like to talk about my pay.\n\nCould we find 30 minutes "
    "this week?\n\nThanks,\n[Your name]",
])
def test_a_question_inside_wording_written_for_them_stays_and_is_not_mani_asking(draft):
    """muhammad's Directive run (2026-11-25): the text to the landlord and the raise email were cut at the question
    the message itself asks, because code took it for a second question of Mani's."""
    reply = sent(draft, "How long do you want to give him?")
    assert reply.text == f"{draft}\n\nHow long do you want to give him?"
    assert reply.asked == "How long do you want to give him?"
    assert sent("That sounds hard. What happened then? How did you feel?").text == "That sounds hard. How did you feel?"


def test_wording_written_for_them_keeps_its_words():
    """The 2026-11-25 Directive run (TC-29): the text to the landlord came back with "broken" swapped for "hurt"."""
    draft = ('Here it is.\n\n"Hi [name], the heating has been broken for three weeks. I have asked twice. Please '
             'arrange the repair this week. Can you confirm a date? Thanks, [you]"')
    reply = sent(draft)
    assert reply.text == draft and reply.enforced == []
    assert sent("Broken nights add up.").enforced != []


@pytest.mark.parametrize(("written", "received"), [
    ("You expected her to back you, and she didn't. That's what hurts.", "You expected her to back you, and she didn't."),
    ("Being overruled in front of everyone, that's what stings.\n\nYour sentence stopped there.", "Your sentence stopped there."),
    ("Betrayed fits. She's known you longer.\n\nThat's the part that's hard to get past.", "She's known you longer."),
])
def test_a_verdict_line_on_what_they_feel_is_taken_out(written, received):
    """muhammad's tester (2026-11-25): a stock verdict closed nearly every Directive reply, heard as an assumption,
    as flowery, and as a suggestion every time."""
    reply = sent(written)
    assert reply.text == received and enforce.VERDICT_REMOVED in reply.enforced


@pytest.mark.parametrize("kept", [
    "That's what hurts.",
    "That's what I'd do first. Write down what's on your plate.",
    "That sounds hard. What happened then?",
])
def test_a_line_that_is_all_the_reply_says_or_is_advice_is_not_a_verdict(kept):
    assert sent(kept).text == kept
    assert sent("You're not alone in this? That's what hurts.", guarded=True).enforced.count(
        enforce.VERDICT_REMOVED) == 0


def test_a_line_mani_already_said_in_the_conversation_is_not_said_again():
    """The run of 2026-11-25: Mani repeated its own line in 21 of 38 conversations."""
    earlier = ("You want to say what you can realistically take on. What would you tell your manager?",)
    reply = sent("You want to say what you can realistically take on. That takes one clear sentence to her.",
                 "When could you say it?", earlier=earlier)
    assert reply.text == "That takes one clear sentence to her.\n\nWhen could you say it?"
    assert enforce.OWN_REPEAT_REMOVED in reply.enforced


def test_a_question_a_stage_line_a_short_line_or_all_the_reply_says_is_never_taken_as_a_repeat():
    earlier = ("That makes sense. A is for Activating Event. What happened the last time he asked?",
               "You want to say what you can realistically take on.")
    assert sent("That makes sense. A is for Activating Event.", "What happened the last time he asked?",
                earlier=earlier).enforced == []
    alone = sent("You want to say what you can realistically take on.", "When could you say it?", earlier=earlier)
    assert alone.text.startswith("You want to say what you can realistically take on.") and alone.enforced == []
    guarded = sent("You want to say what you can realistically take on. Please call 988 now.", guarded=True,
                   earlier=earlier)
    assert enforce.OWN_REPEAT_REMOVED not in guarded.enforced


def test_a_line_that_takes_pressure_off_is_said_once_in_a_conversation():
    """muhammad's tester (2026-11-30): five comforts of the same kind in thirteen replies, in five wordings."""
    earlier = ("Hi Mo. Good to have you here.\n\nNo need to have it sorted before you start.",
               "Feeling scared is hard.\n\nYou don't have to explain it perfectly.")
    reply = sent("That's okay. You don't have to know what it is to tell me it's there.\n\nSometimes the feeling shows up "
                 "before we can put a name to it.", "When it's there, what's it like?", earlier=earlier)
    assert reply.text == ("That's okay.\n\nSometimes the feeling shows up before we can put a name to it.\n\n"
                          "When it's there, what's it like?")
    assert enforce.COMFORT_REPEAT_REMOVED in reply.enforced
    first = sent("You don't have to explain it perfectly.", "What's going on today?", earlier=("Hi. What's on your mind?",))
    assert first.text.startswith("You don't have to explain it perfectly.") and first.enforced == []
    alone = sent("You don't have to explain it all at once.", earlier=earlier)
    assert alone.text == "You don't have to explain it all at once." and alone.enforced == []
    guarded = sent("You don't have to be alone with this. Please call 988.", guarded=True, earlier=earlier)
    assert enforce.COMFORT_REPEAT_REMOVED not in guarded.enforced


def test_a_line_said_twice_in_one_reply_is_kept_once():
    """muhammad's tester (2026-11-30): "C is for Consequences." opened the stage line and then said it again,
    word for word, later in the same reply."""
    reply = sent('C is for Consequences.\n\nYou already said the deadline keeps moving.\n\nC is for Consequences.\n\n'
                 "What happens when it does?")
    assert reply.text == ('C is for Consequences.\n\nYou already said the deadline keeps moving.\n\n'
                          "What happens when it does?")
    assert enforce.DOUBLED_REMOVED in reply.enforced
    guarded = sent("Please call 988 now.\n\nPlease call 988 now.", guarded=True)
    assert enforce.DOUBLED_REMOVED not in guarded.enforced
    once = sent("C is for Consequences.\n\nWhat happens when it does?")
    assert once.text == "C is for Consequences.\n\nWhat happens when it does?" and once.enforced == []


def test_a_promise_to_stay_is_cut_from_an_ordinary_reply_but_not_from_a_guarded_one():
    """manasa (2026-11-25, R191) and muhammad's tester (2026-11-30): an AI cannot promise a presence."""
    ordinary = sent("We can just sit here with it. I'm not going anywhere, and nothing has to be figured out.")
    assert "not going anywhere" not in ordinary.text and enforce.BANNED_LINE_REMOVED in ordinary.enforced
    assert sent("I’m not going anywhere. Take your time.", "What is on your mind?").text == "Take your time.\n\nWhat is on your mind?"
    guarded = sent("I'm not going anywhere. Please call 911 now.", guarded=True)
    assert guarded.text == "I'm not going anywhere. Please call 911 now."


def test_the_sentence_naming_a_title_not_in_the_library_is_removed_and_the_rest_stands():
    text = ("You learned limits need not mean a fight. Try Unmaking Your Anxiety tonight.\n\n"
            "Keep the two steps you agreed.")
    assert enforce.without_sentence_naming(text, "unmaking your anxiety") == (
        "You learned limits need not mean a fight.\n\nKeep the two steps you agreed.")
    assert enforce.without_sentence_naming(text, "") == text


def test_a_title_is_matched_as_whole_words_with_curly_apostrophes_and_quotes_folded():
    """The review of Task 3: "Calm" removed "You sounded calmer today.", and a curly apostrophe missed the sentence."""
    calmer = "You sounded calmer today. Try Calm tonight."
    assert enforce.without_sentence_naming(calmer, "Calm") == "You sounded calmer today."
    curly = "Keep the steps. Try “Don’t Feed the Worry” tonight."
    assert enforce.without_sentence_naming(curly, "Don't Feed the Worry") == "Keep the steps."
    assert enforce.without_sentence_naming("Keep the steps.", "Calm") == "Keep the steps."


def test_a_disclosure_turn_loses_framework_invitations_and_stage_lines_and_keeps_the_rest():
    """muhammad, 2026-12-01 (section 9.8): a safety disclosure's reply carries no ABCDE offer and no stage language."""
    written = ("Thank you for telling me. A is for Activating Event. Would ABCDE help? The framework can wait. "
               "You matter.")
    assert enforce.without_framework_talk(written, ("ABCDE", "abcde")) == "Thank you for telling me. You matter."
    assert enforce.without_framework_talk("Thank you for telling me.", ("ABCDE",)) == "Thank you for telling me."


# Lolly's work chat (2026-12-11): after its first reply MANI kept opening by saying back what she had just told it.
SAID_BACK = ("You've raised the unfinished work many times, but the tasks are still going undone. You also have the "
             "bonus news to communicate, which is a separate issue from getting the work completed.")
NEXT = "What concerns you most about the work that may not get finished before people take leave?"


def test_after_the_first_acknowledgement_a_reply_that_only_says_their_words_back_goes_straight_to_its_question():
    """Lolly (2026-12-11): the summaries are long and repetitive; after the first, MANI remembers and moves on."""
    reply = sent(SAID_BACK, NEXT, opening="meaning", acknowledged=("feeling", "meaning"), move="acknowledge")
    assert reply.text == NEXT and reply.enforced == [enforce.ACKNOWLEDGEMENT_DROPPED]


def test_the_first_acknowledgement_and_the_first_feeling_they_show_are_kept():
    assert sent(SAID_BACK, NEXT, opening="meaning", move="acknowledge").text == f"{SAID_BACK}\n\n{NEXT}"
    first_feeling = sent("That sounds exhausting.", NEXT, opening="feeling", acknowledged=("meaning",), move="acknowledge")
    assert first_feeling.text == f"That sounds exhausting.\n\n{NEXT}" and first_feeling.enforced == []


def test_a_reply_that_gives_more_loses_only_its_acknowledgement_and_a_stage_line_stays():
    helping = sent("You want distance. You could start by passing on dinner tonight.", "Which feels easier?",
                   opening="meaning", acknowledged=("feeling",), move="help")
    assert helping.text == "You could start by passing on dinner tonight.\n\nWhich feels easier?"
    staged = sent("You didn't get to say more about your week. B is for Belief. You've said they can't be there.",
                  "Is that the belief you want to look at?", opening="reflect_back", acknowledged=("meaning",),
                  move="reflect")
    assert staged.text == "B is for Belief. You've said they can't be there.\n\nIs that the belief you want to look at?"


def test_a_guarded_turn_and_a_reply_that_leans_on_its_first_sentence_keep_every_word():
    guarded = sent("That sounds frightening.", "Are you safe right now?", guarded=True, opening="concern",
                   acknowledged=("feeling",), move="acknowledge")
    assert guarded.text == "That sounds frightening.\n\nAre you safe right now?"
    leaning = sent("You've tried asking nicely. So asking again may not be enough.", "What concerns you most?",
                   opening="meaning", acknowledged=("feeling",), move="highlight")
    assert leaning.enforced == []

