# ABOUTME: What code does with the turn's reply: which offer is made or refused, how far a framework moves, when it
# ABOUTME: finishes or is declined, and which buttons the person sees. The model's text is never touched here.

from mani.chat.decide import closing_buttons, decide, offer_due, offer_live, set_aside_offer, stage_of, unknown_areas
from mani.chat.reply import Question, Safety, Signals, TurnReply, Understood
from mani.chat.taps import TapEvent
from mani.chat.techniques import Registry
from mani.models.rows import TechniqueOutcome
from tests.unit.frameworks import REGISTRY, THREAD, offered, running

ABCDE = REGISTRY.get("abcde")
ASKS = Signals(asks_for_framework=True)
START = ["Start ABCDE", "Keep chatting"]
# The Library's active exercises as the turn reads them: title to the section it sits in.
RESOURCES = {"Strengthening Your Confidence": "BuildingHabits", "Winding Down for Sleep": "Sleep"}


def reply(**fields) -> TurnReply:
    return TurnReply(**{"text": "Mani's words.", "safety": Safety(level="none"), "notes": "n", **fields})


def decided(answer: TurnReply, **given):
    base = dict(thread_id=THREAD, running=None, open_offer=None, tap=TapEvent(), record={}, guarded=False,
                count_after=8, person_messages=5, resources=RESOURCES)
    return decide(answer, REGISTRY, **{**base, **given})


def labels(decision) -> list[str]:
    return [p.label for p in decision.prompts]


def test_an_offer_while_a_framework_runs_is_refused_and_shows_no_buttons():
    d = decided(reply(action="offer", framework="abcde"), running=running("abcde", "belief"))
    assert d.prompts == [] and d.refused == ["offer"]


def test_an_offer_of_a_declined_framework_is_refused():
    d = decided(reply(action="offer", framework="abcde"), record={"declined": ["abcde"]})
    assert d.prompts == [] and d.refused == ["offer"]


def test_an_offer_of_an_unknown_framework_is_refused():
    d = decided(reply(action="offer", framework="made_up"))
    assert d.prompts == [] and d.refused == ["offer"] and d.technique is None


def test_an_offer_in_a_reply_that_says_the_framework_would_not_help_them_now_is_refused():
    """Her Safety conversations never offer ABCDE to someone whose distress is rising (replay, 2026-12-02)."""
    offer = dict(action="offer", framework="abcde")
    assert labels(decided(reply(**offer))) == ["Try it", "Tell me more", "Keep chatting"]
    d = decided(reply(**offer, signals=Signals(framework_unfit="needs_hearing")))
    assert d.prompts == [] and d.refused == ["offer"] and d.technique is None


def test_an_offer_while_a_safety_worry_is_open_is_refused():
    d = decided(reply(action="offer", framework="abcde"), guarded=True)
    assert d.prompts == [] and d.refused == ["offer"]


def test_a_clear_offer_is_the_lead_in_with_her_three_buttons():
    d = decided(reply(action="offer", framework="abcde"))
    assert labels(d) == ["Try it", "Tell me more", "Keep chatting"]
    assert d.technique.outcome is TechniqueOutcome.OFFERED and d.technique.phase == "offering"


def test_a_stage_two_ahead_is_held_to_the_next_one():
    d = decided(reply(stage="consequence"), running=running("abcde", "activate"))
    assert d.technique.phase == "belief"


def test_a_stage_from_another_framework_leaves_the_phase_unchanged():
    d = decided(reply(stage="painful"), running=running("abcde", "activate"))
    assert d.technique is None and d.prompts == []


def test_the_starting_turn_opens_the_first_stage_only():
    """The client's sequence asks every letter on its own reply, even one the chat already touched."""
    tap = TapEvent(starting=ABCDE)
    assert decided(reply(stage="belief"), open_offer=offered("abcde", "steps"), tap=tap).technique.phase == "activate"
    assert decided(reply(stage="dispute"), open_offer=offered("abcde", "steps"), tap=tap).technique.phase == "activate"


def test_finish_before_the_last_stage_opens_the_feelings_check():
    """The client's 2026-11-17 to 11-23 tests: a framework is not continued just because steps remain."""
    d = decided(reply(action="finish", stage="dispute"), running=running("abcde", "dispute"))
    assert d.technique.phase == "feelings_check" and labels(d) == ["Feel better", "Feel the same", "I'm not sure yet"]
    assert d.finished == [] and not d.retire_technique


def test_finish_on_the_last_stage_opens_the_feelings_check_and_finishes_nothing_yet():
    """The client's sequence document, 2026-11-18: after E, how they feel now, with buttons that let them say it didn't
    help (Lolly, 2026-11-23)."""
    d = decided(reply(action="finish", stage="effective"), running=running("abcde", "effective"))
    assert labels(d) == ["Feel better", "Feel the same", "I'm not sure yet"] and d.technique.phase == "feelings_check"
    assert d.finished == [] and not d.retire_technique


def test_a_finish_beside_a_question_that_is_not_about_how_they_feel_opens_no_feelings_check():
    """A chat of 2026-12-15: asked whether they were open to practical options, they said "Maybe" with a worry about
    looking needy. The reply stayed with the worry ("What would help you feel more comfortable bringing it up?",
    which it reported as a question about what they want) and set finish, so her three buttons sat under a question
    they do not answer. The buttons follow only the question about how they feel; otherwise the stage stays open."""
    staying = reply(action="finish", stage="effective",
                    question=Question(ask="What would help you bring it up with them?", intent="wants"))
    d = decided(staying, running=running("abcde", "effective"))
    assert labels(d) == [] and d.technique is None and d.refused == ["finish"]
    assert d.finished == [] and not d.retire_technique
    asking = reply(action="finish", stage="effective",
                   question=Question(ask="How are you feeling after working through this?", intent="feeling"))
    d = decided(asking, running=running("abcde", "effective"))
    assert labels(d) == ["Feel better", "Feel the same", "I'm not sure yet"] and d.refused == []


def test_a_finish_they_agreed_to_take_to_practical_options_ends_the_set_with_no_buttons():
    """Her Workplace conversations: after E, "Are you open to exploring some practical options?", and their "Okay"
    goes straight to the options, with no feelings check."""
    d = decided(reply(action="finish", stage="effective", signals=Signals(ready_for_steps=True)),
                running=running("abcde", "effective"))
    assert labels(d) == [] and d.finished == ["abcde"] and d.retire_technique and d.phased == {"phase": "practical"}


def test_any_answer_to_the_feelings_check_closes_the_set_with_no_buttons_and_moves_to_practical():
    """Her standard: practical options follow the set, so its feelings answer is not the close."""
    for answer in (reply(), reply(action="finish"), reply(stage="effective")):
        d = decided(answer, running=running("abcde", "feelings_check"))
        assert labels(d) == [] and d.finished == ["abcde"] and d.retire_technique
        assert d.phased == {"phase": "practical"}


def test_a_guarded_turn_leaves_the_feelings_check_open():
    d = decided(reply(), running=running("abcde", "feelings_check"), guarded=True)
    assert (d.technique, d.finished, d.prompts) == (None, [], [])


def test_stop_records_the_framework_declined():
    d = decided(reply(action="stop"), running=running("abcde", "belief"))
    assert d.declined == ["abcde"] and d.technique.outcome is TechniqueOutcome.DECLINED and d.technique.phase is None


def test_keep_chatting_sets_the_offer_aside_for_now_and_never_declines_it():
    d = decided(reply(), open_offer=offered("abcde", "steps"), tap=TapEvent(set_aside=True))
    assert d.retire_technique and d.set_aside and d.declined == [] and d.technique is None


def test_a_guarded_turn_changes_no_framework_state():
    d = decided(reply(stage="consequence", action="stop"), running=running("abcde", "belief"), guarded=True)
    assert (d.technique, d.retire_technique, d.declined, d.finished, d.prompts) == (None, False, [], [], [])


def test_library_shows_the_visit_library_button():
    d = decided(reply(action="library"))
    assert labels(d) == ["Go to Library"] and d.prompts[0].library == "home"


def test_visit_library_opens_the_section_that_fits_the_conversation():
    """LIB-3: the reply's section when it is a real one, else the one the record kept, else the front page."""
    named = decided(reply(action="library", library="Stress"), record={"library": "Sleep"})
    assert named.prompts[0].library == "Stress" and named.library == "Stress"
    kept = decided(reply(action="library", library="NarcissisticDynamics"), record={"library": "Sleep"})
    assert kept.prompts[0].library == "Sleep" and kept.library == "Sleep"
    retired = decided(reply(action="library"), record={"library": "NarcissisticDynamics"})
    assert retired.prompts[0].library == "home" and retired.library is None
    closed = decided(reply(signals=Signals(ready_to_conclude=True)), record={"phase": "effectiveness",
                                                                          "library": "Burnout"})
    assert [(p.label, p.library) for p in closed.prompts] == [("Continue chatting", None), ("Go to Library", "Burnout")]


def test_stage_of_reads_only_the_frameworks_own_stages():
    assert stage_of(ABCDE, "made_up", "activate") is None
    assert stage_of(ABCDE, "belief", "activate") == "belief"


def test_a_guarded_turn_at_either_step_of_the_offer_moves_nothing():
    for phase in ("offering", "steps"):
        d = decided(reply(), open_offer=offered("abcde", phase), guarded=True)
        assert (d.technique, d.retire_technique, d.prompts) == (None, False, []), phase


def test_no_offer_in_the_reply_to_their_first_message():
    """Lolly, 2026-10-12 (R1): no offer after the first message. No other count decides it (Manasa, 2026-12-14)."""
    d = decided(reply(action="offer", framework="abcde"), person_messages=1)
    assert d.refused == ["offer"] and d.prompts == [] and d.technique is None
    assert labels(decided(reply(action="offer", framework="abcde"), person_messages=2)) == OFFER_LABELS


def test_code_refuses_no_offer_over_what_mani_does_not_know_yet():
    """Manasa, 2026-12-15: what they tried, how they are responding and what they want are principles that guide
    Mani's judgment, never another mandatory exchange. The reply reports what it does not know, and an offer it
    makes all the same is accepted."""
    knowing_little = reply(action="offer", framework="abcde", signals=Signals(understood=Understood(happened="x")))
    assert unknown_areas(knowing_little) == ["tried", "at_stake", "affects", "wants"]
    assert labels(decided(knowing_little, person_messages=2)) == OFFER_LABELS


def test_no_offer_while_a_safety_worry_is_unresolved_however_many_messages_have_passed():
    """V2, Decision 2: three calm messages do not establish safety. No count reopens the framework, and an ask for it
    does not either; what they say about the worry does."""
    unresolved = {"safety_unresolved": True}
    for later in (10, 30):
        for signals in (Signals(), ASKS):
            d = decided(reply(action="offer", framework="abcde", signals=signals), record=unresolved,
                        person_messages=later)
            assert d.refused == ["offer"] and d.prompts == [] and d.technique is None, later
    assert labels(decided(reply(action="offer", framework="abcde"), record={}, person_messages=5)) == OFFER_LABELS


def test_no_offer_where_her_document_bars_the_framework():
    d = decided(reply(action="offer", framework="abcde", signals=ASKS), record={"offer_barred": True})
    assert d.refused == ["offer"] and d.prompts == []


def test_practical_steps_before_the_offer_are_refused_and_the_phase_holds():
    """Spec 5.2: a reply that sets ready_for_steps before the offer is refused that move."""
    for early in (reply(signals=Signals(ready_for_steps=True)), reply(action="gather")):
        d = decided(early, record={"phase": "understand"})
        assert d.refused == ["steps"] and d.phased == {"steps_refused": True} and d.prompts == [], early
    # The refusal is kept for the next reply's facts only while it stands.
    again = decided(reply(), record={"phase": "understand", "steps_refused": True})
    assert again.refused == [] and again.phased == {"steps_refused": False}
    moved = decided(reply(signals=Signals(ready_for_steps=True)), record={"phase": "understand", "offer_made": True})
    assert moved.refused == [] and moved.phased == {"phase": "practical"}


def test_with_no_active_framework_understand_moves_on_without_an_offer():
    """Nothing can ever be offered, so the offer counts as barred for the arc and no refusal is recorded."""
    base = dict(thread_id=THREAD, running=None, open_offer=None, tap=TapEvent(), record={"phase": "understand"},
                guarded=False, count_after=8, person_messages=5, resources=RESOURCES)
    d = decide(reply(signals=Signals(ready_for_steps=True)), Registry([]), **base)
    assert d.refused == [] and d.phased == {"phase": "practical"}


def test_a_plan_agreed_in_understand_after_keep_chatting_asks_what_helped():
    """Review Focus 5: the model never set ready_for_steps after Keep chatting."""
    aside = {"phase": "understand", "offer_made": True, "set_aside": True}
    d = decided(reply(action="gather"), record=aside)
    assert labels(d) == [] and d.asks_what_helped and d.phased == {"phase": "takeaway"}


def test_a_wish_to_stop_stops_the_set_and_shows_the_close():
    """R95: a typed "I'm done" is respected."""
    done = Question(latest="wants_to_stop")
    d = decided(reply(question=done, stage="belief"), running=running("abcde", "activate"))
    assert labels(d) == ["Continue chatting", "Go to Library"] and d.declined == ["abcde"]
    assert d.technique.outcome is TechniqueOutcome.DECLINED and d.technique.phase is None
    open_chat = decided(reply(question=done, action="offer", framework="abcde"))
    assert open_chat.technique is None and labels(open_chat) == ["Continue chatting", "Go to Library"]


def test_a_wish_to_stop_on_a_guarded_turn_changes_nothing():
    d = decided(reply(question=Question(latest="wants_to_stop")), guarded=True)
    assert d.prompts == []


def test_closing_buttons_are_hers():
    assert [b.label for b in closing_buttons("Boundaries")] == ["Continue chatting", "Go to Library"]
    assert closing_buttons("Boundaries")[1].library == "Boundaries"


def test_an_offer_keeps_what_it_said_abcde_would_help_them_with():
    d = decided(reply(action="offer", framework="abcde", signals=Signals(offer_purpose="say no without the guilt")))
    assert labels(d) == ["Try it", "Tell me more", "Keep chatting"] and d.offer_purpose == "say no without the guilt"


def test_after_keep_chatting_an_offer_comes_only_when_they_ask_for_the_framework():
    aside = {"set_aside": True}
    d = decided(reply(action="offer", framework="abcde"), record=aside)
    assert d.refused == ["offer"] and d.prompts == []
    assert labels(decided(reply(action="offer", framework="abcde", signals=ASKS), record=aside)) == [
        "Try it", "Tell me more", "Keep chatting"]


def test_a_typed_answer_to_an_open_offer_is_decided_by_the_reply():
    """Review Focus 1: "yes let's do it" typed under her buttons starts A only when the reply opens stage A, and a
    clear no declines it."""
    for at in ("offering", "steps"):
        started = decided(reply(stage="activate"), open_offer=offered("abcde", at), count_after=6)
        assert started.technique.outcome is TechniqueOutcome.ACCEPTED and started.technique.phase == "activate", at
        no = decided(reply(action="stop"), open_offer=offered("abcde", at), count_after=6)
        assert no.declined == ["abcde"] and no.technique.outcome is TechniqueOutcome.DECLINED and no.prompts == [], at


def test_prose_under_an_open_offer_keeps_it_open_once_with_the_same_buttons():
    """Spec 5.3: a reply that is neither a tap nor a clear no is answered, and her buttons show again under it."""
    for at, buttons in (("offering", ["Try it", "Tell me more", "Keep chatting"]), ("steps", START)):
        for other in (reply(), reply(stage="belief")):
            kept = decided(other, open_offer=offered("abcde", at), count_after=6)
            assert kept.kept_open and labels(kept) == buttons and not kept.set_aside, at
            assert not kept.retire_technique and kept.declined == [], at
            assert kept.technique.outcome is TechniqueOutcome.OFFERED and kept.technique.phase == at, at
            assert kept.technique.at_message_count == 6, "its buttons are under this reply"


def test_keep_chatting_in_their_own_words_sets_the_offer_aside_as_the_button_does():
    """Lolly, 2026-12-02 (R224): "expressing the same preference in their own words" works like tapping Keep
    chatting, the first time, with no buttons and nothing declined."""
    for at in ("offering", "steps"):
        aside = decided(reply(signals=Signals(keeps_chatting=True)), open_offer=offered("abcde", at), count_after=6)
        assert aside.set_aside and aside.retire_technique and aside.prompts == [] and not aside.kept_open, at
        assert aside.declined == [], at


def test_a_second_prose_reply_under_the_offer_sets_it_aside_with_no_buttons():
    """Spec 8: a lapse is a set-aside; after two untapped replies the offer returns only when they ask."""
    for at in ("offering", "steps"):
        aside = decided(reply(), open_offer=offered("abcde", at), record={"offer_kept": True}, count_after=8)
        assert aside.set_aside and aside.retire_technique and aside.prompts == [] and not aside.kept_open, at
        assert aside.technique is None and aside.declined == [], at


def test_an_offer_is_live_only_while_its_buttons_are_under_manis_last_reply():
    """One meaning of an open offer for the facts and for code: a safety exchange in between leaves it behind."""
    assert offer_live(offered("abcde"), 4) and offer_live(offered("abcde", "steps"), 4)
    assert not offer_live(offered("abcde"), 6) and not offer_live(offered("abcde", "steps"), 6)


def test_an_offer_moved_past_can_be_taken_up_again_unless_a_set_was_worked_through():
    """Spec 5.3: her labels typed start the framework when one was set aside, declined, or ended as not helping; never
    after a set worked through to its feelings check, inside the safety window, or with no offer to take up."""
    row = offered("abcde", None)
    for moved_past in ({"set_aside": True}, {"declined": ["abcde"], "set_aside": True},
                       {"finished": ["abcde"], "unhelped": ["abcde"]}):
        assert set_aside_offer(moved_past, row, REGISTRY, person_messages=6) == row, moved_past
    aside = {"set_aside": True}
    for record, technique in (({}, row), (aside, None), ({**aside, "finished": ["abcde"]}, row),
                              ({**aside, "safety_unresolved": True}, row), ({**aside, "offer_barred": True}, row)):
        assert set_aside_offer(record, technique, REGISTRY, person_messages=6) is None, record
    assert set_aside_offer({"set_aside": True}, row, Registry([]), person_messages=6) is None


def test_the_reply_that_agrees_the_plan_asks_what_helped_and_the_next_asks_how_they_feel_with_her_buttons():
    d = decided(reply(action="gather"), record={"phase": "practical", "finished": ["abcde"]})
    assert labels(d) == [] and d.asks_what_helped and d.phased == {"phase": "takeaway"}
    assert labels(decided(reply(), record={"phase": "practical"})) == []
    answered = decided(reply(), record={"phase": "takeaway", "finished": ["abcde"]})
    assert labels(answered) == FEELINGS and answered.phased == {"phase": "effectiveness"}
    assert not answered.asks_what_helped


def test_the_conclusion_shows_the_closing_buttons_and_asks_nothing():
    d = decided(reply(signals=Signals(ready_to_conclude=True)), record={"phase": "effectiveness"})
    assert labels(d) == ["Continue chatting", "Go to Library"] and d.concludes
    assert not decided(reply(), record={"phase": "effectiveness"}).concludes


def test_after_the_conclusion_a_typed_stop_shows_no_buttons():
    """Review Focus 5: the closing buttons appear once, at the conclusion."""
    done = Question(latest="wants_to_stop")
    assert labels(decided(reply(question=done), record={"phase": "after", "concluded": True})) == []
    before = decided(reply(question=done), record={"phase": "practical"})
    assert labels(before) == ["Continue chatting", "Go to Library"]


def test_a_guarded_turn_moves_no_phase():
    d = decided(reply(action="gather"), record={"phase": "practical"}, guarded=True)
    assert d.phased == {} and d.prompts == []


def test_a_wish_to_stop_before_the_conclusion_shows_the_close_once_and_the_conclusion_still_comes():
    """The closing buttons appear once in a conversation. A stop before the conclusion shows them but gives no
    conclusion, so a person who carries on still gets it, with its Library recommendation, and no buttons again."""
    stop = Question(latest="wants_to_stop")
    d = decided(reply(question=stop), record={"phase": "practical"})
    assert labels(d) == ["Continue chatting", "Go to Library"] and d.phased == {"close_shown": True}
    later = decided(reply(signals=Signals(ready_to_conclude=True), resource="Winding Down for Sleep"),
                    record={"phase": "effectiveness", **d.phased})
    assert later.concludes and labels(later) == [] and later.refused == []
    assert labels(decided(reply(question=stop), record={"phase": "effectiveness", **d.phased})) == []


def test_a_goodbye_that_recommends_an_exercise_after_work_is_the_conclusion_given():
    """A Directive chat of 2026-12-14: after Feel the same she said "leave things here", and the goodbye named what she
    learned with no exercise, under Go to Library. muhammad: the cadence always ends with one. A goodbye that names a
    real exercise once something was worked through is the conclusion, so it is never recommended a second time."""
    leaving = reply(question=Question(latest="wants_to_stop"), resource="Winding Down for Sleep")
    d = decided(leaving, record={"phase": "practical"})
    assert labels(d) == ["Continue chatting", "Go to Library"] and d.resource == "Winding Down for Sleep"
    assert d.phased == {"close_shown": True, "concluded": True, "phase": "after"}
    early = decided(leaving, record={"phase": "understand"})
    assert "concluded" not in early.phased and "phase" not in early.phased
    # Manasa's Reflective chat of 2026-12-14: "That's enough for me today" answered the framework's feelings check.
    felt = decided(leaving, running=running("abcde", "feelings_check"))
    assert felt.finished == ["abcde"] and felt.resource == "Winding Down for Sleep"
    assert felt.phased["concluded"] and felt.phased["phase"] == "after"


def test_not_helped_while_a_set_runs_ends_it_and_steps_back():
    """Spec section 9: not helped from inside the set goes back to understand once, to practical after."""
    told = reply(stage="consequence", signals=Signals(not_helped=True))
    d = decided(told, running=running("abcde", "belief"))
    assert d.retire_technique and d.finished == ["abcde"] and d.technique is None and d.prompts == []
    assert d.phased == {"phase": "understand", "stepped_back": True}
    again = decided(told, running=running("abcde", "belief"), record={"stepped_back": True})
    assert again.phased == {"phase": "practical"}
    held = decided(told, running=running("abcde", "belief"), guarded=True)
    assert (held.retire_technique, held.finished, held.phased) == (False, [], {})


def test_the_conclusion_names_a_real_exercise_and_go_to_library_opens_its_section():
    d = decided(reply(signals=Signals(ready_to_conclude=True), library="Sleep", resource="Strengthening Your Confidence"),
                record={"phase": "effectiveness"})
    assert d.concludes and d.library == "BuildingHabits" and d.refused == []
    assert [(p.label, p.library) for p in d.prompts] == [("Continue chatting", None), ("Go to Library", "BuildingHabits")]


def test_a_made_up_exercise_leaves_the_section_from_the_library_and_records_the_refusal():
    d = decided(reply(signals=Signals(ready_to_conclude=True), library="Sleep", resource="Unmaking Your Anxiety"),
                record={"phase": "effectiveness"})
    assert d.library == "Sleep" and d.refused == ["resource"] and d.prompts[1].library == "Sleep"


OFFER_LABELS = ["Try it", "Tell me more", "Keep chatting"]


def test_not_helped_with_a_wish_to_stop_inside_a_set_ends_it_as_not_helping_and_steps_back():
    """The final review: "this isn't helping, can we stop?" declined the set, so the conversation never stepped back
    and practical options, how they feel and the conclusion were out of reach."""
    unhelped = Signals(not_helped=True)
    for told in (reply(action="stop", signals=unhelped),
                 reply(question=Question(latest="wants_to_stop"), signals=unhelped)):
        d = decided(told, running=running("abcde", "belief"))
        assert d.finished == ["abcde"] and d.unhelped == ["abcde"] and d.declined == [] and d.retire_technique
        assert d.technique is None and d.phased["phase"] == "understand" and d.phased["stepped_back"]


def test_an_ask_for_the_framework_brings_it_back_after_a_no_or_a_set_that_was_not_helping():
    """Spec 5.2 and 9: after Keep chatting, a typed no, or a set that was not helping, the framework comes back only
    when they ask for it. A set they worked through to its feelings check stays finished."""
    for record in ({"declined": ["abcde"], "set_aside": True, "phase": "understand"}, {"declined": ["abcde"]},
                   {"finished": ["abcde"], "unhelped": ["abcde"], "stepped_back": True, "phase": "understand"}):
        unasked = decided(reply(action="offer", framework="abcde"), record=record)
        assert unasked.refused == ["offer"] and unasked.prompts == [], record
        assert labels(decided(reply(action="offer", framework="abcde", signals=ASKS), record=record)) == OFFER_LABELS
    completed = decided(reply(action="offer", framework="abcde", signals=ASKS), record={"finished": ["abcde"]})
    assert completed.refused == ["offer"] and completed.prompts == []


def test_the_offer_is_due_once_a_belief_in_their_words_is_recorded_and_nothing_stands_against_it():
    """Lolly's four chats of 2026-12-12 and the rerun of 2026-12-13: allowed to offer from their fifth message, Mani
    kept asking questions, once for 19 replies. Her ABCDE document names what an offer needs: the belief connected to
    what happened. So a belief recorded from their own words makes the offer due, and with none it is never due."""
    belief = {"belief_shown": "he doesn't seem to be happy with the quality of work"}
    assert offer_due(belief, 2) and offer_due(belief, 12)
    assert not offer_due({}, 9), "no belief or troubling thought in their words: Mani keeps understanding"
    assert not offer_due(belief, 1), "never in the reply to their first message"
    for against in ({"unfit_last": True}, {"offer_made": True}, {"set_aside": True}, {"declined": ["abcde"]},
                    {"finished": ["abcde"]}, {"offer_barred": True}, {"safety_track": True}):
        assert not offer_due({**belief, **against}, 9), against


def test_one_framework_is_worked_through_in_a_conversation_and_the_other_is_never_offered_after_it():
    """The client's requirement (muhammad, 2026-12-13): one framework per conversation. A deeper belief that shows
    after Thought Reframe is taken up in conversation, never by offering ABCDE, even when they ask."""
    for done, other in (("thought_reframe", "abcde"), ("abcde", "thought_reframe")):
        for signals in (Signals(), Signals(asks_for_framework=True)):
            after = decided(reply(action="offer", framework=other, signals=signals),
                            record={"finished": [done], "offer_made": True}, person_messages=14)
            assert after.refused == ["offer"] and after.prompts == [], (done, other)


def test_a_set_asked_for_again_and_worked_through_stays_finished():
    again = {"finished": ["abcde"], "unhelped": ["abcde"], "stepped_back": True}
    d = decided(reply(), running=running("abcde", "feelings_check"), record=again)
    assert d.finished == ["abcde"] and d.unhelped == [] and d.retire_technique
    assert d.phased == {"phase": "practical"}


def test_a_typed_start_never_comes_with_a_stop():
    """The final review: a reply that stops never starts the set."""
    stopped = decided(reply(action="stop", stage="activate"), open_offer=offered("abcde"), count_after=6)
    assert stopped.declined == ["abcde"] and stopped.technique.outcome is TechniqueOutcome.DECLINED


def test_the_recommended_exercise_is_matched_in_any_case_and_kept_by_its_exact_title():
    d = decided(reply(signals=Signals(ready_to_conclude=True), resource="winding down for SLEEP"),
                record={"phase": "effectiveness"})
    assert d.refused == [] and d.library == "Sleep" and d.resource == "Winding Down for Sleep"


FEELINGS = ["Feel better", "Feel the same", "I'm not sure yet"]
CLOSE = ["Continue chatting", "Go to Library"]


def test_a_plan_agreed_with_a_goodbye_shows_the_close_and_asks_how_they_feel_when_they_return():
    """PR 65 review 1: effectiveness is entered only when her three buttons go out with the reply; when the close goes
    out in their place, the phase holds and the plan is remembered."""
    bye = reply(question=Question(latest="wants_to_stop"), action="gather")
    d = decided(bye, record={"phase": "practical"})
    assert labels(d) == CLOSE and d.phased == {"plan_agreed": True, "close_shown": True}
    back = decided(reply(), record={"phase": "practical", **d.phased})
    assert back.asks_what_helped and back.phased == {"phase": "takeaway", "plan_agreed": False}
    shown = decided(bye, record={"phase": "practical", "close_shown": True})
    assert labels(shown) == [] and shown.phased == {"plan_agreed": True}
    settled = decided(reply(signals=Signals(ready_to_conclude=True)),
                      record={"phase": "practical", "plan_agreed": True})
    assert settled.asks_what_helped and not settled.concludes


def test_feel_the_same_or_not_sure_yet_goes_back_to_practical_and_never_concludes():
    """The controller's ruling: the check comes again only after a further plan agreed."""
    d = decided(reply(), record={"phase": "effectiveness", "finished": ["abcde"]})
    assert d.phased == {"phase": "practical", "unsettled": True} and not d.concludes and labels(d) == []
    again = decided(reply(action="gather"),
                    record={"phase": "practical", "finished": ["abcde"], "unsettled": True})
    assert labels(again) == FEELINGS and not again.asks_what_helped, "what helped was already asked"


def test_someone_still_unsure_who_adds_nothing_more_gets_the_conclusion_and_is_not_asked_how_they_feel_again():
    """manasa's Reflective test of the 2026-12-03 build: after "I'm not sure yet" and "it's too soon to tell" the
    conversation had no way to close, and the last reply named neither the words she chose nor what helped. The
    conclusion comes without asking how they feel a second time, in every style."""
    unsettled = {"phase": "practical", "finished": ["abcde"], "unsettled": True}
    closing = decided(reply(signals=Signals(ready_to_conclude=True)), record=unsettled)
    assert closing.concludes and closing.phased["phase"] == "conclusion" and closing.phased["concluded"] is True
    assert labels(closing) == ["Continue chatting", "Go to Library"]
    talking = decided(reply(), record=unsettled)
    assert not talking.concludes and labels(talking) == [], "still working something through"
    settled_early = decided(reply(signals=Signals(ready_to_conclude=True)),
                            record={"phase": "practical", "finished": ["abcde"]})
    assert not settled_early.concludes, "before they were asked how they feel, the plan is gathered first"


def test_didnt_help_at_the_feelings_check_ends_the_set_as_not_helping_so_it_comes_back_when_they_ask():
    """PR 65 review 3: it was recorded as completed, which blocked the framework for good."""
    d = decided(reply(signals=Signals(not_helped=True)), running=running("abcde", "feelings_check"))
    assert d.finished == ["abcde"] and d.unhelped == ["abcde"] and d.retire_technique and d.ended_set
    assert d.phased == {"phase": "understand", "stepped_back": True}
    record = {"finished": d.finished, "unhelped": d.unhelped, "offer_made": True, **d.phased}
    assert labels(decided(reply(action="offer", framework="abcde", signals=ASKS), record=record)) == OFFER_LABELS


def test_a_refused_offer_does_not_hide_a_refused_library_title():
    d = decided(reply(action="offer", framework="abcde", resource="Unmaking Your Anxiety"),
                running=running("abcde", "belief"))
    assert d.refused == ["resource", "offer"]


def test_an_ask_for_the_framework_wins_over_a_plan_waiting_for_its_check():
    """The review of Task 3: the feelings buttons replaced the offer they asked for. The plan keeps waiting."""
    waiting = {"phase": "understand", "offer_made": True, "set_aside": True, "plan_agreed": True}
    offer = decided(reply(action="offer", framework="abcde", signals=ASKS), record=waiting)
    assert labels(offer) == OFFER_LABELS and offer.technique.outcome is TechniqueOutcome.OFFERED
    assert "phase" not in offer.phased and "plan_agreed" not in offer.phased
    start = decided(reply(stage="activate"), record=waiting, tap=TapEvent(starting=ABCDE))
    assert start.technique.outcome is TechniqueOutcome.ACCEPTED and labels(start) == []
    assert "phase" not in start.phased and "plan_agreed" not in start.phased


def test_a_conversation_in_the_safety_track_is_held_whatever_the_turn_says():
    """muhammad, 2026-12-01: no offer, no start, no phase move, no feelings or closing buttons for the rest of a
    conversation in which thoughts of ending their life were disclosed."""
    track = {"safety_track": True, "phase": "practical", "offer_made": True}
    d = decided(reply(action="offer", framework="abcde"), record=track, person_messages=12)
    assert d.prompts == [] and d.phased == {} and "offer" in d.refused
    gathered = decided(reply(action="gather"), record=track)
    assert gathered.phased == {} and not gathered.asks_what_helped
    stopping = decided(reply(question=Question(latest="wants_to_stop")), record=track)
    assert stopping.prompts == []
    tapped = decided(reply(stage="activate"), record=track, tap=TapEvent(starting=ABCDE))
    assert tapped.technique is None


def test_feel_better_at_the_frameworks_feelings_check_asks_what_helped_and_shows_no_feelings_buttons_again():
    d = decided(reply(), running=running("abcde", "feelings_check"), tap=TapEvent(felt_better=True))
    assert d.asks_what_helped and labels(d) == [] and d.finished == ["abcde"]
    assert d.phased == {"phase": "effectiveness", "felt_better": True}
    said_so = decided(reply(signals=Signals(ready_to_conclude=True)), running=running("abcde", "feelings_check"))
    assert said_so.asks_what_helped and said_so.phased["phase"] == "effectiveness"


def test_help_asked_for_before_the_last_stage_keeps_where_the_framework_stopped_and_at_the_last_it_does_not():
    """muhammad, 2026-12-09: where an ask for help cut the framework short is kept, so Mani knows what work is left
    when the belief comes back; at the last stage it had done its work."""
    leaving = reply(action="finish", signals=Signals(asks_for="practical_help"))
    cut_short = decided(leaving, running=running("abcde", "belief"))
    assert cut_short.stopped_at == {"abcde": "belief"} and cut_short.finished == ["abcde"]
    at_the_end = decided(leaving, running=running("abcde", "effective"))
    assert at_the_end.stopped_at == {} and at_the_end.finished == ["abcde"]
    reframe = decided(leaving, running=running("thought_reframe", "painful"))
    assert reframe.stopped_at == {"thought_reframe": "painful"} and reframe.finished == ["thought_reframe"]
    assert reframe.phased["phase"] == "practical"
    assert decided(leaving, running=running("thought_reframe", "replacement")).stopped_at == {}


def test_a_framework_an_ask_for_help_stopped_is_not_offered_again():
    """muhammad, 2026-12-09: when the belief comes back Mani takes it up in conversation, never by an offer."""
    stopped = {"finished": ["abcde"], "stopped_at": {"abcde": "belief"}, "offer_made": True}
    for signals in (Signals(), Signals(asks_for_framework=True)):
        refused = decided(reply(action="offer", framework="abcde", signals=signals), record=stopped)
        assert refused.refused == ["offer"] and refused.prompts == [] and refused.stopped_at == {"abcde": "belief"}
        other = decided(reply(action="offer", framework="thought_reframe", signals=signals), record=stopped)
        assert other.refused == ["offer"] and other.prompts == [], "nor is the other framework offered in its place"
