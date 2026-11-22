# ABOUTME: What one turn tells the model: the system prompt with the framework guide, and the facts block that says,
# ABOUTME: before the reply is written, what code would refuse, so the reply never offers what the app will not show.

import datetime as dt
import time
import uuid

from mani.chat.facts import facts, framework_guide, system_prompt
from mani.db.threads import TurnContext
from mani.models.rows import Prompt, Thread
from mani.prompts.cache import Config
from scripts.seed import PROMPTS_DIR, parse_prompt
from tests.unit.frameworks import REGISTRY, offered, running

NOW = dt.datetime(2026, 11, 17, tzinfo=dt.UTC)
MANI = parse_prompt(PROMPTS_DIR / "mani.md")
CONFIG = Config(
    prompts={"mani": Prompt(id=uuid.uuid4(), name="mani", content=MANI["content"])},
    registry=REGISTRY, loaded_at=time.monotonic(),
)


def ctx(safety: str = "clear") -> TurnContext:
    thread = Thread(id=uuid.uuid4(), user_id=uuid.uuid4(), created_at=NOW, last_message_at=NOW, safety=safety)
    return TurnContext(thread=thread, profile=None, technique=None)


def facts_for(context: TurnContext, **given) -> str:
    base = dict(record={}, style="supportive", running=None, open_offer=None, event=None, wants_title=False,
                return_check=None, answering_return=None, end_check_asked=False, holding=False, person_messages=5)
    return facts(context, CONFIG, **{**base, **given})


def test_no_offer_is_allowed_while_a_safety_worry_is_open():
    assert "You cannot offer a set of questions in this reply" in facts_for(ctx(safety="unsure"))


def test_an_offer_is_allowed_in_a_clear_conversation_with_nothing_open():
    assert "You cannot offer" not in facts_for(ctx())


def test_no_offer_is_allowed_once_its_start_buttons_show_or_after_a_framework_was_finished():
    """At the lead-in the same set may be offered again to keep its buttons (test_the_open_offer_line_says_how_to_answer_
    the_lead_in); once its start buttons show, no offer is allowed."""
    assert "You cannot offer" in facts_for(ctx(), open_offer=offered("abcde", "steps"))
    assert "You cannot offer" in facts_for(ctx(), record={"finished": ["abcde"]})


def test_a_running_framework_names_the_next_stage_line_and_the_one_step_rule():
    text = facts_for(ctx(), style="directive", running=running("abcde", "activate"))
    assert '"B is for Belief."' in text and "Never move further than that." in text
    assert "You cannot offer" in text


def test_a_held_turn_never_invites_a_move_a_start_or_an_offer_that_code_would_refuse():
    """A turn held for safety changes no framework state, so its facts never tell the model it may: Mani would say
    the next letter's line while the stored stage stays where it was."""
    moving = facts_for(ctx(safety="unsure"), running=running("abcde", "activate"), holding=True)
    assert "B is for Belief" not in moving and "Stay on this stage" in moving
    starting = facts_for(ctx(safety="unsure"), open_offer=offered("abcde"), holding=True)
    assert "A clear yes in their words starts it" not in starting
    owed = facts_for(ctx(), holding=True)
    assert "You cannot offer" in owed, "a clear thread still owes the question about a pause"


def test_the_notes_from_the_last_turn_are_handed_back():
    assert "Your notes from your last turn: boss, pushover" in facts_for(ctx(), record={"notes": "boss, pushover"})


def test_a_walk_through_turn_is_not_told_the_five_steps_follow_its_reply():
    """Show me how: the reply is the walk-through, so the lead-in's line (answer briefly, the steps follow) would
    contradict it. No offer is allowed while it stands open."""
    told = facts_for(ctx(), open_offer=offered("abcde"), event="Walk them through it.", walking_through=True)
    assert "five steps follow your reply" not in told and "Walk them through it." in told
    assert "You cannot offer" in told


def test_the_route_from_the_last_turn_is_handed_back():
    route = {"goal": "stop replaying the call", "feeling": "shame",
             "underneath": "afraid of becoming her dad", "keeps_going": None, "helps": "she apologises",
             "needs": "a way to see it differently", "doesnt_fit": ["does the bare minimum", "handed it in half done"],
             "where": "stuck", "why": "same guilt twice", "next": "angle",
             "tried": [{"angle": "where it started", "landed": "nowhere"}, {"angle": "her side", "landed": "opened"}],
             "related": True}
    told = facts_for(ctx(), record={"route": route})
    assert ("Your route from your last turn: goal: stop replaying the call; helps: she apologises; "
            "doesn't fit: does the bare minimum; handed it in half done; "
            "where: stuck (same guilt twice); tried: where it started (nowhere), her side (opened); related: yes; "
            "next: angle.") in told
    assert "afraid of becoming her dad" not in told and "shame" not in told


def test_a_route_without_helps_or_what_doesnt_fit_still_reads():
    route = {"goal": None, "where": "moving", "why": "w", "tried": [], "next": "listen"}
    told = facts_for(ctx(), record={"route": route})
    assert "helps: not yet" in told and "doesn't fit: nothing yet" in told


def test_rejected_readings_are_the_last_fact():
    record = {"rejected": [{"reading": "angry at her", "instead": "hurt"}, {"reading": "about money", "instead": None}],
              "route": {"goal": None, "where": "moving", "why": "w", "tried": [], "next": "listen"}}
    told = facts_for(ctx(), record=record, event="They tapped Not sure.")
    assert told.rstrip().endswith(
        'Readings they rejected earlier in this conversation: "angry at her" (they said instead: hurt); '
        '"about money". Don\'t bring these back yourself, and build on what they said instead. If they come back to '
        "one in their own words, follow them. Never mention these corrections to them.")


def test_no_rejected_readings_no_line():
    assert "Readings they rejected" not in facts_for(ctx(), record={})


def test_a_stored_route_with_happened_still_reads():
    """A thread stored while the picture kept the story reads on without it (2026-11-20)."""
    route = {"goal": None, "happened": "the whole story", "feeling": "f", "where": "moving", "why": "w", "tried": [],
             "next": "listen"}
    told = facts_for(ctx(), record={"route": route})
    assert "Your route" in told and "the whole story" not in told and "happened:" not in told


def test_a_route_with_no_related_reads_as_not_yet():
    """A route stored before `related` existed reads on as not yet related."""
    route = {"goal": None, "where": "moving", "why": "w", "tried": [], "next": "listen"}
    assert "related: not yet; next: listen." in facts_for(ctx(), record={"route": route})


def test_a_record_with_no_route_hands_back_no_route_line():
    """A conversation stored before the route existed reads on: its next turn simply has no route line."""
    assert "Your route" not in facts_for(ctx(), record={"notes": "boss"})


def test_a_settled_answer_to_the_check_after_a_framework_leads_to_how_they_feel():
    """The final review, 2026-11-18: the line said to close the set, while code opens the feelings check."""
    told = facts_for(ctx(), end_check_asked=True)
    assert "ask how they feel now" in told and "close the set now" not in told


def test_the_guide_lists_every_stage_line_of_every_active_framework():
    guide = framework_guide(REGISTRY)
    for line in ("A is for Activating Event.", "E is for Effective New Belief.", "Step 1 is Identify the Thought."):
        assert line in guide


def test_the_guide_shows_each_stage_s_client_questions_as_examples():
    """The client's questions reached the model only as a purpose before (2026-11-19): it now sees them as the kind of
    question to write from this person's chat."""
    guide = framework_guide(REGISTRY)
    assert "If a friend told you this about themselves, what would you say to them?" in guide
    assert "only for what the chat doesn't already hold" in guide


def test_a_stage_without_example_questions_still_renders():
    guide = framework_guide(REGISTRY)
    painful = next(line for line in guide.splitlines() if line.startswith("- `painful`."))
    assert "Purpose:" in painful and "Example questions" not in painful


def test_the_guide_says_when_never_to_offer_each_framework():
    """The lines that protect the person (abuse, a fact that is never reframed, an OCD loop) are the one part of a
    framework the model must know before it offers, not after."""
    guide = framework_guide(REGISTRY)
    assert "Never offer it when:" in guide
    assert "In OCD this checking is the compulsion" in guide
    assert "The event itself is never questioned or reinterpreted as harmless" in guide


def test_the_system_prompt_is_mani_then_the_guide_and_the_summary_only_when_due():
    prompt = system_prompt(CONFIG, ctx(), summary_due=False)
    assert prompt.startswith(MANI["content"][:200]) and "A is for Activating Event." in prompt


def test_the_open_offer_line_says_how_to_answer_the_lead_in():
    """At the lead-in a clear yes starts the set, a clear no declines it, and a reply still deciding offers it again so
    its buttons stay (the client, 2026-11-20); the five steps no longer follow."""
    lead_in = facts_for(ctx(), open_offer=offered("abcde"))
    assert "five steps" not in lead_in and "A clear yes in their words starts it" in lead_in
    assert "set action to offer with framework abcde" in lead_in and "the offer lapses" in lead_in
    assert "You cannot offer" not in lead_in
    steps = facts_for(ctx(), open_offer=offered("abcde", "steps"))
    assert "A clear yes in their words starts it" in steps and "action to stop" in steps
    assert "first stage they haven't answered" in steps


def test_the_last_stage_asks_how_they_feel_and_the_close_offers_a_next_step_only_when_it_helps():
    """The client, 2026-11-20: after the set, a next step only when useful; otherwise it ends naturally."""
    last = facts_for(ctx(), running=running("abcde", "effective"))
    assert "ask how they feel now" in last and "set action to finish" in last
    check_in = facts_for(ctx(), running=running("abcde", "feelings_check"))
    assert "how they feel" in check_in and "practical next step only if it would help" in check_in
    assert "ask nothing" not in check_in and "is for" not in check_in


def test_a_held_feelings_check_is_about_their_safety_and_promises_no_close():
    """The final review, 2026-11-18: held for safety, the check's line still said to ask nothing and that code closes."""
    held = facts_for(ctx(safety="unsure"), running=running("abcde", "feelings_check"), holding=True)
    assert "ask nothing" not in held and "code closes the set" not in held and "safety" in held
    assert "say nothing about the set or a next step" in held


def test_no_offer_is_allowed_before_their_third_message():
    assert "You cannot offer" in facts_for(ctx(), person_messages=2)
    assert "You cannot offer" not in facts_for(ctx(), person_messages=3)
