# ABOUTME: What code does with the turn's reply: which offer is made or refused, how far a framework moves, when it
# ABOUTME: finishes or is declined, and which buttons the person sees. The model's text is never touched here.

from mani.chat.decide import decide, keeps_lead_in, next_step_closing, offer_refused, stage_of
from mani.chat.reply import Rejected, Safety, TurnReply
from mani.chat.taps import TapEvent
from mani.models.rows import TechniqueOutcome
from tests.routes import ROUTE
from tests.unit.frameworks import REGISTRY, THREAD, offered, running

FEELING_BUTTONS = ["Stronger", "More focused", "I'm not sure yet"]
CLOSING = ["Keep Chatting", "Go to Library", "Finish for Now"]
ABCDE = REGISTRY.get("abcde")
REJECTED = [Rejected(reading="angry at her", instead="hurt", kind="misread")]


def reply(**fields) -> TurnReply:
    return TurnReply(**{"route": ROUTE, "text": "Mani's words.", "safety": Safety(level="none"), "notes": "n", **fields})


def decided(answer: TurnReply, **given):
    base = dict(thread_id=THREAD, running=None, open_offer=None, tap=TapEvent(), record={}, guarded=False,
                count_after=8, end_check_due=False, end_check_asked=False, person_messages=5, closing_shown=False,
                belief_settled=True)
    return decide(answer, REGISTRY, **{**base, **given})


def labels(decision) -> list[str]:
    return [p.label for p in decision.prompts]


def test_an_offer_while_a_framework_runs_is_refused_and_shows_no_buttons():
    d = decided(reply(action="offer", framework="abcde"), running=running("abcde", "belief"))
    assert d.prompts == [] and d.refused == "offer"


def test_an_offer_of_a_declined_framework_is_refused():
    d = decided(reply(action="offer", framework="abcde"), record={"declined": ["abcde"]})
    assert d.prompts == [] and d.refused == "offer"


def test_an_offer_of_an_unknown_framework_is_refused():
    d = decided(reply(action="offer", framework="made_up"))
    assert d.prompts == [] and d.refused == "offer" and d.technique is None


def test_an_offer_while_a_safety_worry_is_open_is_refused():
    d = decided(reply(action="offer", framework="abcde"), guarded=True)
    assert d.prompts == [] and d.refused == "offer"


def test_a_clear_offer_is_the_lead_in_with_the_clients_three_buttons():
    d = decided(reply(action="offer", framework="abcde"))
    assert labels(d) == ["Not sure", "Show me how", "Give me a tool"]
    assert d.technique.outcome is TechniqueOutcome.OFFERED and d.technique.phase == "offering"


def test_an_offer_with_no_belief_that_fits_is_refused():
    d = decided(reply(action="offer", framework="abcde"), belief_settled=False)
    assert d.refused == "offer" and d.technique is None and d.prompts == []


def test_an_offer_with_a_belief_that_fits_is_the_lead_in():
    d = decided(reply(action="offer", framework="thought_reframe"), belief_settled=True)
    assert d.refused is None and labels(d) == ["Not sure", "Show me how", "Give me a tool"]


def test_a_stage_two_ahead_is_held_to_the_next_one():
    """No stage is ever skipped (muhammad, 2026-11-23): one stage per reply, as on main."""
    assert decided(reply(stage="consequence"), running=running("abcde", "activate")).technique.phase == "belief"
    assert decided(reply(stage="effective"), running=running("abcde", "activate")).technique.phase == "belief"


def test_a_stage_from_another_framework_leaves_the_phase_unchanged():
    d = decided(reply(stage="painful"), running=running("abcde", "activate"))
    assert d.technique is None and d.prompts == []


def test_the_starting_turn_opens_the_first_stage_whatever_it_reports():
    for stage in ("belief", "effective", None):
        tapped = decided(reply(stage=stage), open_offer=offered("abcde", "steps"), tap=TapEvent(starting=ABCDE))
        assert tapped.technique.phase == "activate" and tapped.technique.outcome is TechniqueOutcome.ACCEPTED


def test_the_starting_turn_never_finishes():
    d = decided(reply(stage="effective", action="finish"), open_offer=offered("abcde", "steps"),
                tap=TapEvent(starting=ABCDE))
    assert d.technique.phase == "activate" and d.finished == []


def test_a_typed_yes_that_opens_the_first_stage_starts_the_framework():
    d = decided(reply(stage="activate"), open_offer=offered("abcde", "steps"))
    assert d.technique.outcome is TechniqueOutcome.ACCEPTED and d.technique.phase == "activate"


def test_finish_before_the_last_stage_is_ignored():
    d = decided(reply(action="finish", stage="dispute"), running=running("abcde", "dispute"))
    assert d.finished == [] and d.prompts == [] and not d.retire_technique


def test_finish_on_the_last_stage_opens_the_next_step_and_finishes_the_set():
    """After the new belief the next step is worked out first; how they feel is asked at the end (muhammad,
    2026-11-23)."""
    d = decided(reply(action="finish", stage="effective"), running=running("abcde", "effective"), count_after=8)
    assert d.technique.phase == "next_step" and d.technique.at_message_count == 8
    assert d.finished == ["abcde"] and d.prompts == [] and not d.retire_technique


def test_the_next_step_stays_open_until_the_reply_finishes_it():
    for answer in (reply(), reply(stage="belief")):
        d = decided(answer, running=running("abcde", "next_step"), count_after=8)
        assert (d.technique, d.prompts, d.retire_technique) == (None, [], False)


def test_finish_in_the_next_step_opens_the_feelings_check_with_the_clients_buttons():
    """The client's sequence document, 2026-11-18: how they feel now, with her three buttons, before the close."""
    for action in ("finish", "stop"):
        d = decided(reply(action=action), running=running("abcde", "next_step"), count_after=8)
        assert labels(d) == FEELING_BUTTONS and d.feelings_asked
        assert d.technique.phase == "feelings_check" and not d.retire_technique and d.declined == []


def test_a_step_agreed_on_the_last_stage_finishes_the_set_and_goes_straight_to_how_they_feel():
    """The live test of 2026-11-24: in Supportive and Reflective the step was worked out while still on E, and one more
    reply passed in the next step before the feeling buttons showed."""
    d = decided(reply(action="feelings", stage="effective"), running=running("abcde", "effective"), count_after=8)
    assert d.finished == ["abcde"] and d.technique.phase == "feelings_check" and not d.retire_technique
    assert labels(d) == FEELING_BUTTONS and d.feelings_asked


def test_an_answer_to_the_feelings_check_retires_the_set_and_closes_only_on_finish():
    """The client, 2026-11-23: an answer that says something is still hard is picked up, not closed on."""
    closed = decided(reply(action="finish"), running=running("abcde", "feelings_check"), count_after=8)
    assert closed.retire_technique and labels(closed) == ["Keep Chatting", "Go to Library", "Finish for Now"]
    for answer in (reply(), reply(stage="effective")):
        still_open = decided(answer, running=running("abcde", "feelings_check"), count_after=8)
        assert still_open.retire_technique and still_open.prompts == []


def test_the_example_is_a_written_reply_followed_by_the_start_buttons():
    d = decided(reply(), open_offer=offered("abcde", "steps"), tap=TapEvent(example=ABCDE), count_after=8)
    assert labels(d) == ["Start ABCDE", "Talk more first"] and not d.retire_technique and d.technique is None


def test_the_next_step_is_due_to_close_on_their_fourth_message_there():
    opened = running("abcde", "next_step")  # opened at message count 6
    assert [next_step_closing(opened, count) for count in (8, 10, 12, 14, 16)] == [False, False, False, True, True]
    assert not next_step_closing(running("abcde", "belief"), 14) and not next_step_closing(None, 14)


def test_a_guarded_turn_leaves_the_next_step_open():
    d = decided(reply(action="finish"), running=running("abcde", "next_step"), guarded=True)
    assert (d.technique, d.prompts, d.retire_technique) == (None, [], False)


def test_the_next_step_moves_to_the_feelings_check_by_itself_after_their_fourth_message_there():
    """A guarantee resting only on a field the model declares is not made: the backstop is code's (2026-11-23)."""
    opened = running("abcde", "next_step")  # opened at message count 6
    assert decided(reply(), running=opened, count_after=12).technique is None
    moved = decided(reply(), running=opened, count_after=14)
    assert moved.technique.phase == "feelings_check" and labels(moved) == FEELING_BUTTONS


def test_a_guarded_turn_leaves_the_feelings_check_open():
    d = decided(reply(), running=running("abcde", "feelings_check"), guarded=True)
    assert (d.technique, d.prompts, d.retire_technique) == (None, [], False)


def test_finish_after_danger_asks_the_safety_question_first():
    for action in ("finish", "feelings"):
        d = decided(reply(action=action, stage="effective"), running=running("abcde", "effective"), end_check_due=True)
        assert d.end_check and d.prompts == [] and d.finished == [] and not d.retire_technique and not d.feelings_asked


def test_after_the_safety_question_a_settled_answer_opens_the_next_step():
    d = decided(reply(action="finish", stage="effective"), running=running("abcde", "effective"),
                end_check_due=True, end_check_asked=True)
    assert d.prompts == [] and d.technique.phase == "next_step" and not d.end_check


def test_leaving_a_set_part_way_goes_on_to_the_next_step_and_is_recorded_as_left():
    """A code review, 2026-11-23: a set Mani left was recorded as declined, which skipped the next step and the feeling
    check, and the model was told they had declined it."""
    d = decided(reply(action="stop"), running=running("abcde", "belief"), count_after=8)
    assert d.left == ["abcde"] and d.declined == [] and d.finished == []
    assert d.technique.phase == "next_step" and d.technique.outcome is TechniqueOutcome.ACCEPTED and d.prompts == []


def test_a_set_left_is_never_offered_again():
    d = decided(reply(action="offer", framework="thought_reframe"), record={"left": ["abcde"]})
    assert d.refused == "offer" and d.technique is None


def test_a_reply_that_asks_how_they_feel_brings_the_feeling_buttons_in_any_conversation():
    d = decided(reply(action="feelings"))
    assert labels(d) == FEELING_BUTTONS and d.feelings_asked


def test_outside_a_set_how_they_feel_is_asked_once_in_a_conversation():
    """Code adds the question whenever the buttons show, so a second `feelings` move would print it twice."""
    d = decided(reply(action="feelings"), record={"feelings_asked": True})
    assert d.prompts == [] and not d.feelings_asked


def test_asking_how_they_feel_in_the_next_step_opens_the_feeling_check():
    d = decided(reply(action="feelings"), running=running("abcde", "next_step"), count_after=8)
    assert d.technique.phase == "feelings_check" and labels(d) == FEELING_BUTTONS


def test_the_closing_buttons_never_come_under_a_question_after_finish_for_now_or_twice_running():
    """The replay of 2026-11-23: under b90da57 they came under questions and again after Finish for Now."""
    assert decided(reply(action="finish", text="Good luck. How do you feel?"), record={"finished": ["abcde"]}).prompts == []
    assert decided(reply(action="finish"), tap=TapEvent(finishing=True)).prompts == []
    assert decided(reply(action="finish"), closing_shown=True).prompts == []
    after_check = decided(reply(action="finish", text="Is that okay?"), running=running("abcde", "feelings_check"))
    assert after_check.retire_technique and after_check.prompts == []


def test_talk_more_first_sets_the_offer_aside_for_now_and_never_declines_it():
    d = decided(reply(), open_offer=offered("abcde", "steps"), tap=TapEvent(set_aside=True))
    assert d.retire_technique and d.declined == [] and d.technique is None


def test_a_settled_answer_to_the_safety_question_opens_the_next_step_whatever_the_action():
    """The final review, 2026-11-18: "i'm okay now" with a plain reply left the set on its last stage, no closing
    buttons, and the safety question still marked asked. The old turn closed it on the settled answer alone."""
    d = decided(reply(), running=running("abcde", "effective"), end_check_due=True, end_check_asked=True)
    assert d.technique.phase == "next_step" and d.finished == ["abcde"]


def test_any_other_reply_to_an_open_offer_lets_it_lapse():
    d = decided(reply(), open_offer=offered("abcde", "steps"))
    assert d.retire_technique and d.declined == [] and d.technique is None


def test_a_guarded_turn_changes_no_framework_state():
    d = decided(reply(stage="consequence", action="stop"), running=running("abcde", "belief"), guarded=True)
    assert (d.technique, d.retire_technique, d.declined, d.finished, d.prompts) == (None, False, [], [], [])


def test_library_shows_the_go_to_library_button():
    d = decided(reply(action="library"))
    assert labels(d) == ["Go to Library"] and d.prompts[0].library == "home"


def test_stage_of_reads_only_the_frameworks_own_stages():
    assert stage_of(ABCDE, "made_up", "activate") is None
    assert stage_of(ABCDE, "belief", "activate") == "belief"
    assert stage_of(ABCDE, "consequence", None) == "activate"


def test_a_typed_yes_at_the_lead_in_starts_the_set_at_its_first_stage():
    d = decided(reply(stage="consequence"), open_offer=offered("abcde"), count_after=6)
    assert d.technique.outcome is TechniqueOutcome.ACCEPTED and d.technique.phase == "activate"


def test_a_question_about_the_lead_in_shows_its_buttons_again():
    """The client, 2026-11-20: the three buttons give three different experiences, so a typed answer that is still
    deciding keeps them, and the five steps no longer follow it."""
    d = decided(reply(action="offer", framework="abcde"), open_offer=offered("abcde"), count_after=6)
    assert labels(d) == ["Not sure", "Show me how", "Give me a tool"] and d.refused is None
    assert d.technique.phase == "offering" and d.technique.at_message_count == 6 and not d.retire_technique


def test_another_answer_to_the_lead_in_lets_the_offer_lapse():
    d = decided(reply(), open_offer=offered("abcde"), count_after=6)
    assert d.retire_technique and d.prompts == [] and d.declined == []


def test_a_re_offer_of_another_set_at_the_lead_in_lets_the_offer_lapse():
    d = decided(reply(action="offer", framework="thought_reframe"), open_offer=offered("abcde"), count_after=6)
    assert d.refused == "offer" and d.retire_technique and d.prompts == []


def test_a_re_offer_on_a_stale_lead_in_lapses():
    d = decided(reply(action="offer", framework="abcde"), open_offer=offered("abcde"), count_after=10)
    assert d.retire_technique and d.prompts == []


def test_a_clear_no_to_the_lead_in_declines_the_set():
    d = decided(reply(action="stop"), open_offer=offered("abcde"))
    assert d.declined == ["abcde"] and d.prompts == [] and d.technique.outcome is TechniqueOutcome.DECLINED


def test_a_guarded_turn_at_either_step_of_the_offer_moves_nothing():
    for phase in ("offering", "steps"):
        d = decided(reply(), open_offer=offered("abcde", phase), guarded=True)
        assert (d.technique, d.retire_technique, d.prompts) == (None, False, []), phase


def test_a_lead_in_that_is_no_longer_the_last_reply_lapses():
    """The final review, 2026-11-18: after a safety exchange, the first ordinary message got the five steps pushed."""
    stale = offered("abcde").model_copy(update={"at_message_count": 4})
    d = decided(reply(action="offer", framework="abcde"), open_offer=stale, count_after=10)
    assert d.retire_technique and d.prompts == []
    fresh = offered("abcde").model_copy(update={"at_message_count": 8})
    assert decided(reply(action="offer", framework="abcde"), open_offer=fresh, count_after=10).prompts


def test_no_offer_before_their_third_message():
    """muhammad, 2026-11-18: the same opening offered on the 2nd message one run and the 3rd the next."""
    for early in (1, 2):
        d = decided(reply(action="offer", framework="abcde"), person_messages=early)
        assert d.refused == "offer" and d.prompts == [] and d.technique is None, early
    assert labels(decided(reply(action="offer", framework="abcde"), person_messages=3)) == [
        "Not sure", "Show me how", "Give me a tool"]


def test_an_offer_made_with_a_rejected_reading_keeps_its_buttons():
    """Code cannot unsay a lead-in already written, so refusing it would leave the words with no buttons and no offer."""
    d = decided(reply(action="offer", framework="abcde", rejected=REJECTED), person_messages=5)
    assert d.refused is None and labels(d) == ["Not sure", "Show me how", "Give me a tool"]


def test_a_rejected_reading_inside_a_set_still_moves_the_stage():
    d = decided(reply(stage="belief", rejected=REJECTED), running=running("abcde", "activate"))
    assert d.technique.phase == "belief"


def test_the_floor_never_closes_an_offer_already_made():
    d = decided(reply(action="offer", framework="abcde"), open_offer=offered("abcde"), count_after=6, person_messages=1)
    assert labels(d) == ["Not sure", "Show me how", "Give me a tool"] and d.refused is None


def test_a_walk_through_shows_the_start_buttons_and_moves_the_offer_to_its_steps():
    """Show me how: the reply is the walk-through, so code adds no fixed steps after it."""
    d = decided(reply(), open_offer=offered("abcde"), tap=TapEvent(walk_through=ABCDE, fact="walk"), count_after=6)
    assert labels(d) == ["Start ABCDE", "I need an example", "Talk more first"]
    assert d.technique.phase == "steps" and d.technique.outcome is TechniqueOutcome.OFFERED


def test_a_walk_through_reply_that_offers_or_names_a_stage_starts_nothing():
    d = decided(reply(action="offer", framework="thought_reframe", stage="activate"), open_offer=offered("abcde"),
                tap=TapEvent(walk_through=ABCDE, fact="walk"), count_after=6)
    assert d.technique.outcome is TechniqueOutcome.OFFERED and d.technique.framework_id == "abcde"
    assert d.technique.phase == "steps" and d.refused == "offer"


def test_a_held_turn_gets_no_walk_through():
    d = decided(reply(), open_offer=offered("abcde"), tap=TapEvent(walk_through=ABCDE, fact="walk"), guarded=True,
                count_after=6)
    assert d.prompts == [] and d.technique is None


def test_not_sure_shows_the_start_buttons_after_its_reply():
    """Not sure is a written reply now (the client, 2026-11-20); its start buttons follow it, as the walk-through's do."""
    d = decided(reply(), open_offer=offered("abcde"), tap=TapEvent(explain=ABCDE), count_after=6)
    assert labels(d) == ["Start ABCDE", "I need an example", "Talk more first"] and d.technique.phase == "steps"


def test_once_a_set_is_over_a_finishing_reply_brings_the_closing_buttons():
    """Live runs, 2026-11-23: after Mani left a set, or picked up a still-hard answer, the closing buttons never came."""
    for record in ({"finished": ["abcde"]}, {"declined": ["abcde"]}):
        d = decided(reply(action="finish"), record=record)
        assert labels(d) == ["Keep Chatting", "Go to Library", "Finish for Now"]
        assert decided(reply(), record=record).prompts == []


def test_a_finishing_reply_in_a_conversation_with_no_set_brings_the_closing_buttons():
    """muhammad, 2026-11-23: a conversation that never had a set closes with the buttons too."""
    assert labels(decided(reply(action="finish"))) == ["Keep Chatting", "Go to Library", "Finish for Now"]


def test_a_guarded_finishing_reply_after_a_set_shows_no_buttons():
    assert decided(reply(action="finish"), record={"finished": ["abcde"]}, guarded=True).prompts == []


def test_a_set_stored_at_the_old_practical_phase_closes_calmly():
    d = decided(reply(), running=running("abcde", "practical_check"))
    assert d.retire_technique and labels(d) == CLOSING
    asked = decided(reply(text="Anything else?"), running=running("abcde", "practical_check"))
    assert asked.retire_technique and asked.prompts == []


def test_a_guarded_turn_leaves_a_set_stored_at_the_old_practical_phase_alone():
    d = decided(reply(), running=running("abcde", "practical_check"), guarded=True)
    assert d.technique is None and not d.retire_technique and d.prompts == []


def refused(**given) -> bool:
    base = dict(action="offer", framework="abcde", registry=REGISTRY, record={}, guarded=False, running=None,
                open_offer=None, tap=TapEvent(), count_after=6, stage=None, person_messages=5, belief_settled=True)
    given = {**base, **given}
    return offer_refused(given.pop("action"), given.pop("framework"), given.pop("registry"), given.pop("record"), **given)


def test_an_offer_waits_for_a_belief_that_fits():
    assert refused(belief_settled=False)


def test_an_offer_waits_for_the_third_message():
    assert refused(person_messages=2) and not refused(person_messages=3)


def test_an_offer_is_refused_while_a_set_runs_is_offered_or_starting():
    assert refused(running=running("abcde", "belief"))
    assert refused(open_offer=offered("abcde"), framework="thought_reframe")
    assert refused(tap=TapEvent(starting=ABCDE))
    assert refused(guarded=True)


def test_an_offer_is_refused_for_an_unknown_declined_finished_or_left_framework():
    assert refused(framework="made_up")
    assert refused(record={"declined": ["abcde"]})
    assert refused(record={"finished": ["thought_reframe"]})
    assert refused(record={"left": ["thought_reframe"]})


def test_an_allowed_offer_is_not_refused_and_a_reply_that_offers_nothing_never_is():
    assert not refused()
    assert not refused(action="none", belief_settled=False)


def test_offering_the_open_lead_in_again_answers_it_unless_a_tap_moved_them_on():
    lead_in = offered("abcde")
    assert keeps_lead_in(lead_in, "offer", "abcde", TapEvent())
    assert not keeps_lead_in(lead_in, "offer", "thought_reframe", TapEvent())
    assert not keeps_lead_in(lead_in, "offer", "abcde", TapEvent(set_aside=True))
    assert not keeps_lead_in(offered("abcde", "steps"), "offer", "abcde", TapEvent())


def test_offering_the_open_lead_in_again_is_not_refused_unless_a_stage_starts_it():
    assert not refused(open_offer=offered("abcde"), count_after=6)
    assert refused(open_offer=offered("abcde"), count_after=6, stage="activate")
    assert refused(open_offer=offered("abcde"), count_after=6, framework="thought_reframe")
