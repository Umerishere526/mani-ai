# ABOUTME: Checks the seeded frameworks carry what the turn reads from them: the letters in order, each letter's line,
# ABOUTME: the steps in every style, and when each stage counts as answered. No database needed.

import pytest

from mani.chat.enforce import forbidden_words
from mani.chat.facts import framework_guide
from mani.chat import greeting
from mani.chat.techniques import Registry
from mani.models.rows import Framework
from scripts.seed import FRAMEWORKS_DIR, PROMPTS_DIR, missing_for_activation, parse_framework

STYLES = ("directive", "supportive", "reflective")


@pytest.fixture(scope="module")
def abcde() -> dict:
    return parse_framework(FRAMEWORKS_DIR / "abcde.md")


def as_framework(parsed: dict) -> Framework:
    return Framework(
        id=parsed["id"], name=parsed["name"], summary=parsed["summary"], body="b",
        phases=parsed["phases"], activation=parsed["activation"], stages=parsed["stages"],
    )


def test_abcde_and_thought_reframe_are_the_frameworks_seeded():
    """Lolly, 2026-12-12: MANI considers Thought Reframe when ABCDE is unsuitable. The other four wait in paused/."""
    seeded = sorted(p.stem for p in FRAMEWORKS_DIR.glob("*.md"))
    assert seeded == ["abcde", "thought_reframe"]


@pytest.mark.parametrize("path", sorted(FRAMEWORKS_DIR.glob("*.md")), ids=lambda p: p.stem)
def test_every_seeded_framework_is_complete_and_free_of_the_forbidden_words(path):
    """A framework moved back from paused/ must carry all a turn reads, and nothing the model reads from it (the guide
    and the steps) may use a word the client's Behavioral Framework forbids."""
    parsed = parse_framework(path)
    assert missing_for_activation(parsed) == []
    framework = as_framework(parsed)
    read = [framework_guide(Registry([framework])),
            *(greeting.explanation(framework, style, None) for style in STYLES)]
    assert forbidden_words("\n".join(read)) == []


def test_abcde_runs_a_to_e(abcde):
    assert abcde["phases"] == ["offering", "activate", "belief", "consequence", "dispute", "effective"]


def test_each_letter_line_reaches_the_guide_in_order(abcde):
    """The client asked for each letter to be named as it is reached, so the person knows which step they are on;
    the model says the line, and the guide is where it reads it."""
    guide = framework_guide(Registry([as_framework(abcde)]))
    lines = ["A is for Activating Event.", "B is for Belief.", "C is for Consequences.", "D is for Dispute.",
             "E is for Effective New Belief."]
    positions = [guide.index(line) for line in lines]
    assert positions == sorted(positions)


STEPS = """ABCDE is a five-step framework:
A: Activating Event. {a}
B: Belief. Recognize what you told yourself about it.
C: Consequences. {c}
D: Dispute. {d}
E: Effective New Belief. {e}"""
EXPLAINED = {
    "directive": (
        "Let me explain how it works and why I think it could be helpful for you.",
        STEPS.format(a="Identify what happened.", c="Understand how that belief affected your feelings and behavior.",
                     d="Challenge the accuracy of that belief.", e="Establish a more realistic way of thinking."),
        "I'll guide you through each step.",
    ),
    "reflective": (
        "Let me explain how it works so you can see how it might help.",
        STEPS.format(a="Explore what happened.", c="Consider how that belief affected your feelings and behavior.",
                     d="Examine the evidence for your belief and consider other perspectives.",
                     e="Develop a more realistic perspective that feels meaningful to you."),
        "We can explore each step together.",
    ),
    "supportive": (
        "That's okay. Let me explain how it could help.",
        STEPS.format(a="Understand what happened.", c="Understand how that belief affected your feelings and behavior.",
                     d="Gently challenge beliefs that may be unfair to you.",
                     e="Develop a kinder and more realistic way of seeing yourself."),
        "We'll take it one step at a time. You don't need to have all the answers.",
    ),
}


def test_the_explanation_is_hers_in_every_style(abcde):
    """Her three Tell me more texts, word for word (mani-personal-threshold-chat), around the goal line."""
    for style, (opening, steps, closing) in EXPLAINED.items():
        framework = as_framework(abcde)
        assert greeting.explanation(framework, style, None) == f"{opening}\n\n{steps}\n\n{closing}", style
        assert greeting.explanation(framework, style, "see it clearly") == (
            f"{opening}\n\n{steps}\n\nThe goal is to help you see it clearly.\n\n{closing}"), style


def test_when_a_stage_counts_as_answered_keeps_the_clients_reading(abcde):
    """Lolly, 2026-10-22: A counts only what happened as the event. E is the new belief alone (2026-11-18)."""
    stages = abcde["stages"]
    assert "rather than as their interpretation of it" in stages["activate"]["ready_when"]
    assert "is not the new belief" in stages["effective"]["ready_when"], (
        "muhammad, 2026-11-18: E ends on the new belief, as the client's sequence document does")
    assert "path" not in stages["effective"]["ready_when"]


def test_d_challenges_the_conclusion_never_the_experience_and_e_follows_the_style(abcde):
    """Her Framework and progression (MTA 69-72) and her style table for Dispute and the Effective New Belief: D keeps
    a fear their experience supports, and E is offered, invited or developed with them."""
    dispute, effective = abcde["stages"]["dispute"], abcde["stages"]["effective"]
    assert "fear their experience supports" in dispute["purpose"]
    # muhammad, 2026-12-08: what happened is never questioned; what they concluded may be examined, their reading of
    # the other person included (a chat disputed only "no company in 2027" and left "he does not care" out).
    assert "What happened is never questioned; challenge only what they concluded from it" in dispute["purpose"]
    assert "their reading of what the other person thinks or cares about" in dispute["purpose"]
    assert "weighed the challenge" in dispute["ready_when"]
    # A Reflective chat of 2026-12-06: "Could keeping your plans have meant respecting your own time, rather than
    # being a bad daughter?" asked her to agree with the new view; her own Reflective D names it and asks about what
    # they have done. "Your brother is responsible for calling you selfish" said her rule in words nobody uses: her
    # threshold chat says "Their behavior is their responsibility."
    reflective = (PROMPTS_DIR / "style_reflective.md").read_text()
    assert "never ask for their agreement" in reflective
    assert "behavior is their responsibility" in dispute["purpose"]
    # Each style's way at E is said once, in its own style file.
    for style in ("directive", "reflective", "supportive"):
        assert "At E," in (PROMPTS_DIR / f"style_{style}.md").read_text(), style


def phases_section(name: str) -> str:
    """One phase's section of phases.md, as the prompt carries it."""
    from mani.prompts import composer
    from scripts.seed import parse_prompt
    return composer.section(parse_prompt(PROMPTS_DIR / "phases.md")["content"], name)


def test_e_answers_what_still_holds_and_a_doubt_about_themselves_gets_a_smaller_belief(abcde):
    """manasa's Reflective test of 2026-12-10 ("E was not sufficiently developed"): she accepted half of the offered
    belief and said what still held, and the next reply left E; the belief she ended with only came four replies
    later. Her threshold chats treat two doubts differently: a real risk from someone else is acknowledged and E goes
    on (workplace); a doubt about themselves is answered and a smaller belief offered, with no need to believe it
    fully yet (personal). Each style file shows her smaller belief. Lolly, 2026-12-11: E never pressures or prolongs,
    and being unsure is a legitimate place to go on from."""
    effective = abcde["stages"]["effective"]
    assert "E lasts as long as it needs" not in effective["purpose"]
    assert "once" not in effective["ready_when"], "a count is a gate (muhammad, 2026-12-10)"
    assert "they are still unsure after their doubt was answered" in effective["ready_when"]
    assert "keep the part they accept and answer what still holds with something they told you" in effective["purpose"]
    assert "offer a smaller belief they can hold today" in effective["purpose"]
    assert "say the risk is real and that they do not have to accept the belief, and go on" in effective["purpose"]
    assert "Never offer the same belief again in new words" in effective["purpose"]
    assert "believing it or not" not in effective["ready_when"]
    assert "An answer that accepts part and says what still holds is not yet the end of E" in effective["ready_when"]
    for style in ("directive", "reflective", "supportive"):
        assert '"My relationship history does not determine my worth."' in (
            PROMPTS_DIR / f"style_{style}.md").read_text(), style


def test_the_new_belief_is_never_their_old_belief_or_their_own_sentence_said_back(abcde):
    """muhammad's Reflective run of 2026-12-10: on a part she accepted, E offered "I don't actually know what she
    thinks of me, but I still feel I have to keep proving myself", the old belief inside the new one, and when panic
    stayed it explored the panic and offered no belief. Her beliefs keep what is true and refuse the conclusion ("...
    but that doesn't mean I'm incapable of having one") or open another way ("There may be other ways to respect my
    own limits...")."""
    purpose = abcde["stages"]["effective"]["purpose"]
    assert "keeps what is true in their situation" in purpose
    assert "does not have to mean what the old belief concluded, or that another way is open to them" in purpose
    assert "The old belief, the feeling it brings, or their own sentence said back is never the new belief" in purpose
    assert "put the two together" not in purpose


def test_an_accepted_belief_ends_e_even_when_the_feeling_stays(abcde):
    """Lolly, 2026-12-11: thinking, feeling and behavior do not change together. Once they accept the new belief E is
    complete; when the feeling remains MANI says feelings can take time to follow, offers no smaller belief, does not
    change or question the belief, does not return to the feeling unless they want to, and asks permission to bring
    practical options for what they still feel. A part of the old belief they still hold is another case (manasa,
    2026-12-11), and a shift in the central belief is enough: connected beliefs need not all be resolved."""
    effective = abcde["stages"]["effective"]
    purpose = effective["purpose"]
    assert "When they accept the belief, E is done, even when the feeling is still there" in purpose
    assert "feelings can take time to follow a change in thinking" in purpose
    assert "never offer a smaller belief, change or question the belief they accepted" in purpose
    assert "or go back into the feeling unless they show they want or need to" in purpose
    assert "or the feeling stays after they accept the belief" not in purpose
    assert 'A "feeling that" they must do something is part of the old belief' in purpose
    assert "the belief at the center of what D worked on" in purpose
    assert "a connected belief they do not raise here is left" in purpose
    assert "They accept a belief" in effective["ready_when"]
    assert "Never ask them to choose between their thoughts" in phases_section("framework")


def test_a_question_is_clear_from_the_start_and_its_purpose_is_never_limited():
    """muhammad's investor-meeting chat (2026-12-10): "What would hearing either of those things mean for you at
    work?" came right after he said what each answer would do to him, because what is at stake was not counted as
    heard. Lolly, 2026-12-11: questions serve different purposes (gathering, self-awareness, challenging, clarifying,
    moving forward), so no list limits what a question may ask about. Her threshold chats ask plainly ("How has this
    changed the way you feel about your job?") and never hedge with "if anything". Her lead-ins ("Before we work on a strategy,
    ...") hold back something the person expects."""
    core = (PROMPTS_DIR / "mani.md").read_text()
    assert "so they know from the start what you are asking and about which part of what they told you" in core
    assert 'Ask it plainly, with no hedge such as "if anything" or "if at all"' in core
    assert "anchored to their situation" not in core
    assert "Never ask what an outcome they fear would mean to them" not in core
    assert "When your question holds back something they are expecting next, you may begin it with a few words" in core
    assert "Never as an apology" in core
    assert "taken as heard once they have said what the outcome they fear would do to them" in phases_section("understand")


def test_not_sure_inside_the_framework_is_met_with_judgment_and_never_the_same_question():
    """Lolly, 2026-12-11: uncertainty sometimes needs clarification, sometimes encouragement, and sometimes leaving
    the person with what they have recognized, so no single response is automatic. A possibility is built only from
    what they told MANI, as her specification does at D and E (section 17); with no event or belief to go on with,
    the framework is not the way in. The smaller question for "I don't know" holds outside the framework."""
    running = phases_section("framework")
    assert "judge what would help: a clearer or smaller question, encouragement, a possibility built only from" in running
    assert "or leaving them with what they have recognized" in running
    assert "Never ask the same thing again" in running
    assert "never a feeling, consequence or evidence they did not give" in running
    assert "When the stage has what it can get, go on to the next stage with what you have" in running
    assert "At its first two stages, where there is nothing to go on with" in running
    assert 'Outside the framework, "I don\'t know" or a short answer is never by itself a reason to ask nothing: ask a smaller question' in (
        PROMPTS_DIR / "mani.md").read_text()


def test_the_closing_replies_never_say_their_answer_or_the_last_reply_again():
    """manasa's Reflective test of 2026-12-10 ("repetitive toward the end"): the reply after her most-helpful answer
    said the answer back, and the conclusion said it a third time. Her own closing replies add one short sentence in
    new words, and her Reflective workplace conclusion starts with what to practice."""
    assert "Never say their answer back" in phases_section("takeaway")
    assert "when you would only repeat them, say nothing before the question" in phases_section("takeaway")
    closing = phases_section("effectiveness")
    # A Directive chat (2026-12-11): the reply before the conclusion was a question alone, and the conclusion still
    # left out what they learned.
    assert "left out only when your last reply said it" in closing
    # The run of 2026-12-10 reinforced the pause she had not picked and left out the one-on-one she had.
    assert "the step they chose, named by the moment it is for, never a step they did not choose" in closing
    assert "when they chose no step, nothing is added in its place" in closing


def test_c_s_link_opens_the_reply_that_moves_to_d_and_d_never_reads_their_fact_for_them(abcde):
    """A Directive chat (2026-12-08): "i slack off tasks... i lose focus" was never tied to the deadline they fear
    missing, and a perfect deadline record was told back as "a reason to worry". A Directive chat (2026-12-11): the
    link was said on entering C and again on entering D, and B restated the event A had just stated."""
    stages = abcde["stages"]
    consequence = stages["consequence"]["purpose"]
    # A Supportive chat of 2026-12-14: "which may give you fewer chances to see how he responds" could read as her
    # being the cause of being left out.
    assert "how what they did can keep it going, never said as their fault" in consequence
    assert "is said once in the whole framework" in consequence
    assert "as the first sentence of the reply that moves to D" in consequence
    assert "Once both are told, link the belief" not in consequence
    moving = phases_section("framework")
    assert "what they already told you for this stage in a few words, left out when an earlier reply said it" in moving
    # A Directive chat (2026-12-11): "my mother was the only person who ever believed I was good at this", said at B,
    # got an analytical line while the caring one was written where the person never saw it. The caring line is the
    # acknowledgement, which code shows after something heavy, so the moving reply is not asked for it a second time.
    assert "never the answer said back)" in moving and "something heavy" not in moving
    assert "is said as they gave it: never tell them it is a reason to worry" in stages["dispute"]["purpose"]


def test_no_stage_forbids_a_yes_or_no_check():
    """Her B asks "Do you believe that accommodating his demands is your only option?" (W-D 79-80)."""
    assert "yes or no" not in (FRAMEWORKS_DIR / "abcde.md").read_text()


def test_c_asks_only_the_side_not_yet_told_and_then_links_the_belief_to_what_they_felt_and_did(abcde):
    """Two Reflective test chats (2026-12-06): C listed what she felt and did and asked "besides anger, what else do
    you feel?" both times, because the stage told it to ask what else the belief affects. Her threshold chats ask
    only the side not yet told, then say the link: the belief, the feeling, what they did, and how that can feed the
    belief."""
    told = abcde["stages"]["consequence"]["purpose"]
    assert "what else the belief affects" not in told
    assert "Ask only about the side they have not told" in told
    assert "The link between the belief and what they felt and did" in told


def test_d_stays_for_one_further_question_when_they_say_nothing_challenges_the_belief(abcde):
    """A Supportive test chat (2026-12-09): asked what other response from work seemed possible, they said "other than
    the questions, i cant think of any", and the next reply moved to E, though they had said they were always the one
    who completes every task. Her ABCDE specification (section 17, D, no contrary evidence) stays on D: nothing comes
    to mind yet, has anything happened that does not fit the belief, or how does something they already said fit it,
    with no evidence invented; and (section 16) they do not have to disprove the belief."""
    dispute = abcde["stages"]["dispute"]
    assert "accept that nothing comes to mind yet and stay on D" in dispute["purpose"]
    assert "point to one thing they already told you and ask how it fits" in dispute["purpose"]
    assert "Never invent evidence" in dispute["purpose"]
    assert "they do not have to disprove the belief" in dispute["purpose"]
    assert "whatever their answer" not in dispute["ready_when"]


def test_d_keeps_what_they_found_against_the_belief_and_asks_what_they_have_seen_or_tried(abcde):
    """A Reflective test chat (2026-12-06): she found her manager had thanked a colleague for speaking up, said it felt
    different when it was about credit, and Mani answered that it "doesn't tell you how people would respond", taking
    her own evidence away. Her threshold chats keep what was found and end on it, with the doubt as a qualifier
    ("Stating what you can deliver gives him more concrete information, although he may still dismiss it"), and ask
    what they have seen or tried ("Have you tried telling him...?"), never how they feel about the idea."""
    dispute = abcde["stages"]["dispute"]
    assert "Never take away what they found that challenges it" in dispute["purpose"]
    reflective = (PROMPTS_DIR / "style_reflective.md").read_text()
    # A Reflective chat of 2026-12-14: D gave the manager's side ("may value your dependability without having
    # decided to keep you in your current role") before she had weighed anything. The evidence is asked for first.
    # Manasa, 2026-12-16: both asked in one question gave her two things to answer in one turn. It asks for one, and
    # which one is held by test_a_stage_question_asks_only_for_what_is_missing.
    assert "ask first what makes them think it or whether anything points another way" in reflective
    assert "comes only from what they bring" in reflective
    # In every style: their reading of the other person may be questioned, never replaced with Mani's own.
    assert "Never put your own reading of what the other person thinks or intends in its place." in dispute["purpose"]


def test_a_stage_already_clear_asks_something_new_and_never_for_a_confirmation_or_a_choice():
    """A Directive chat of 2026-12-08 asked "Does that capture…" at A, B and C, asked for one example three times in
    the first phase, and asked the person to choose between two thoughts after she refused to rank. Her stages ask
    one new thing ("What needs to change most…", "Is this beginning to affect how you feel about your job overall?")."""
    from mani.prompts import composer
    from scripts.seed import PROMPTS_DIR, parse_prompt
    phases = parse_prompt(PROMPTS_DIR / "phases.md")["content"]
    understand, abcde = composer.section(phases, "understand"), composer.section(phases, "framework")
    assert "ask once for one recent example" in understand and "never ask them to single one thing out again" in understand
    assert "Never ask them to choose between their thoughts." in abcde and "ask which to look at" not in abcde
    assert "left out when their answer was only a yes or a no" in abcde
    guide = (PROMPTS_DIR.parent / "frameworks" / "abcde.md").read_text()
    assert "Never ask them to confirm what they already said." in guide
    assert "Never ask whether the connection fits." in guide
    assert "they've chosen the one" not in guide
    # B puts the belief as the question; two chats asked "How certain does that outcome feel to you?" there.
    assert "Put it to them as the question: whether that is what they believe" in guide
    # Two chats of 2026-12-14 put a belief at B that she corrected, and went on to C on Mani's own rewording.
    assert "When they correct it, say the corrected belief in their words and ask whether that is it" in guide
    assert "as first said or as said back after their correction" in guide
    # The whole belief, never only its last part (muhammad, 2026-12-08): the reasons they give and what they conclude.
    assert "say the whole of it back in their words" in guide and "never only its last part" in guide
    assert "Thoughts that belong together, one being the reason for another, are one belief" in abcde
    # C asks for one named thing beyond what they told: "How is this affecting how you feel?" drew "I'm stressed"
    # in three chats.
    assert "Never ask how they feel in general when they have told you." in guide
    assert "never ask how certain or how true it feels" in guide


def test_a_worry_about_an_employer_s_future_does_not_bar_the_framework():
    """A Directive chat of 2026-12-08 barred ABCDE on "i don't want the business to collapse": the exclusion's
    financial danger is the person's own (muhammad). The guide and the signal the model sets must say the same."""
    from mani.chat.reply import Signals
    from scripts.seed import PROMPTS_DIR
    guide = (PROMPTS_DIR.parent / "frameworks" / "abcde.md").read_text()
    assert "A worry about what may happen to an employer or a business is not this danger" in guide
    barred = Signals.model_fields["framework_barred"].description
    assert "to the person themselves" in barred and "business's future is not this" in barred


def test_asking_for_the_framework_is_not_a_reason_to_give_it():
    """muhammad, 2026-12-23: the framework is offered only when it fits the conversation, never just because they
    asked. Chats whose first message asked for it by name were walked through it in Mani's own words: the five steps
    listed, or an exercise of its own written out. Asked before the offer, Mani says in a sentence that it can come
    once it understands more, and lists nothing; her explanation of the steps is the offer's Tell me more."""
    core = (PROMPTS_DIR / "mani.md").read_text()
    asked = next(line for line in core.splitlines() if line.startswith("- When they ask outright for something"))
    assert "framework" not in asked
    assert "their asking is not the reason to offer it" in core
    assert "never list or explain its steps or give a version of your own, and go on understanding them." in core


def test_a_worry_about_their_response_is_met_with_what_to_do_and_no_further_script():
    """Her three workplace threshold chats give the words once, with the approaches; when the person then says "I
    still think he will tell me to just get it done", MANI describes what to do ("give him a concrete update on what
    you can complete and when") and writes no further sentence to say. muhammad's Directive chat of 2026-12-11 got a
    quoted sentence for each of two worries. Words they ask for outright are still given."""
    practical = phases_section("practical")
    assert "what to do if they do, said as what to do" in practical
    assert "write more words to say only when they ask" in practical
    assert "When they ask outright for something (an example, the words to say" in (PROMPTS_DIR / "mani.md").read_text()
