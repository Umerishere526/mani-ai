# ABOUTME: What one turn tells the model: the system prompt (the core, the style, the phase, the framework guide, the
# ABOUTME: person) and the facts block sent after their message. What code would refuse is said here, before the reply.

from __future__ import annotations


from mani.chat import phase, record as rec
from mani.chat import danger, decide
from mani.chat.decide import OFFER_FROM_MESSAGE
from mani.chat.greeting import style_label
from mani.chat.pause import ReturnCheck
from mani.chat.safety import State
from mani.chat.techniques import FEELINGS, FIRST_STAGE_OPENING, STEPS, Registry, line_of, stages_of
from mani.db.threads import TurnContext
from mani.models.rows import TechniqueState
from mani.prompts import cache, composer

# How many of the latest replies the facts show what they gave and how they opened.
SAID_SHOWN = 6
OPENERS_SHOWN = 4
# How many recent replies are read for the words their acknowledgements used for how the person's experience feels, and
# how many such words it takes before the next reply is told (Manasa, 2026-12-15: "painful" in reply after reply felt
# formulaic).
FEELINGS_SHOWN = 4
FEELINGS_NAMED_FOR = 2
# The most Library titles the facts list for the conclusion.
RESOURCES_SHOWN = 20
NO_OFFER = "You cannot offer a set of questions in this reply: never ask whether they would like to try one."
# What a tap on Start says while the turn is held for safety: the set does not start, so its first line is not said.
HELD_START = ("They tapped to start the set, but this reply is about their safety: it does not start now and you never "
              "say its line.")
# What understand says of the offer, by their message count over the whole thread, while no offer was made and none
# is barred: none before their OFFER_FROM_MESSAGE-th, then when it fits and would help (Lolly, 2026-12-02: "when it
# has gathered sufficient context and determined that the framework would be appropriate and beneficial").
NO_OFFER_YET = "No offer can be made yet."
OFFER_WHEN_IT_FITS = ("Introduce the framework, before any practical steps, once you understand their situation and what "
                      "they want, and you can say why it fits them and it would help them, never in the reply to "
                      "something heavy they have just told you. When it would not help them now, set framework_unfit to the reason and keep understanding their "
                      "situation. Practical help they ask for outright is given when you know enough for it to fit them, and the "
                      "framework is still introduced afterwards.")
# Said in place of OFFER_WHEN_IT_FITS once the offer is due (decide.offer_due). {belief}: the belief or thought Mani's
# last reply recorded from their words. While that reply reported an area unknown, this one is told what to consider
# first (OFFER_CONSIDERS, decide.offer_considers); otherwise, or once that was said often enough, it is told to
# introduce the framework (OFFER_DUE). An answer to Mani's own question is no reason to wait: it held an offer due at
# her 5th message until her 7th (Manasa, 2026-12-14).
AREA_NAMES = {
    "happened": "what happened (what was said or done, and by whom)",
    "tried": "what they have tried or how they handled it before",
    "at_stake": "what it puts at stake for them",
    "affects": "how it is affecting them or how they are responding",
    "wants": "what they want",
}
OFFER_CONSIDERS = ("Their words show a belief or thought a framework can work on: \"{belief}\". Before you "
                   "introduce the framework, consider what you do not yet know: {unknown}. When knowing it would "
                   "add to your understanding of them, this reply asks for it, in one question that starts from "
                   "what they just said. When it would not, or their latest message gives it, introduce the "
                   "framework in this reply, as your phase says. Never ask for something they already told you, "
                   "and never go down these as a list. An observation of your own belongs in this reply when it "
                   "helps them see something they may have overlooked. Something new or painful, a correction, "
                   "frustration with you or help they ask for outright is answered first. When it would not help "
                   "them now, set framework_unfit to the reason.")
# How a due offer comes in each style (Manasa, 2026-12-14: Directive progresses more efficiently, Supportive allows
# space for emotional acknowledgment, Reflective encourages deeper exploration). CONSIDERS_PACE goes with
# OFFER_CONSIDERS, where the reply may ask or introduce the framework; DUE_PACE goes with OFFER_DUE, where it
# introduces it, and Directive needs no line there.
CONSIDERS_PACE = {
    "directive": ("In Directive, one reply can do both: an observation and the question toward what is unknown, so "
                  "no reply is spent on one alone."),
    "supportive": ("In Supportive, acknowledge what they feel about it first, whether this reply asks or introduces "
                   "the framework."),
    "reflective": "In Reflective, the one question may instead deepen what the belief means to them.",
}
OFFER_DUE = ("Their words show a belief or thought a framework can work on: \"{belief}\". Introduce the framework in "
             "this reply, as your phase says, after you take in what they just said. Only when this reply answers "
             "something heavy, a correction, frustration with you, help they ask for outright or a question they "
             "just put to you does it wait for your next reply: this reply then asks the one question their message "
             "leads to, never one about something else you have not asked yet; when "
             "it would not help them now, set framework_unfit to the reason.")
DUE_PACE = {
    "supportive": ("In Supportive, acknowledge what they feel about it first, then introduce it in the same reply."),
    "reflective": ("In Reflective, one question that deepens what the belief means to them may come first, once; "
                   "then introduce it."),
}
# Said once the offer was held OFFER_HELD_MOST replies in a row: something heavy no longer makes it wait (a Directive
# chat of 2026-12-14 answered something heavy on every reply, and the offer due at her 4th message came at her 9th).
OFFER_HELD_MOST = 3
OFFER_FIRM = ("Their words show a belief or thought a framework can work on: \"{belief}\". Introduce the framework "
              "in this reply, as your phase says, after you answer what they just said. It waits for your next "
              "reply only when they correct you, are frustrated with you or ask outright for help; something heavy "
              "is answered in your acknowledgement and the framework is still introduced. When it would not help "
              "them now, set framework_unfit to the reason.")
# Said in understand while no offer was made, once a reply recorded a belief: the reply rewrites the field each turn,
# so without this the latest belief replaced the one that carries the most (the father chat, 2026-12-13).
BELIEF_KEPT = ("The belief you recorded from their words so far: \"{belief}\". Carry it forward in belief_shown: add "
               "what belongs with it, and replace it only with one that carries more for them.")
# What a reply does when it enters a phase from outside that phase's own section (phases.md): a gathered plan that
# waited through a goodbye, and steps changed after an answer that did not settle them.
JOBS = {
    phase.TAKEAWAY: ("say the plan once, in one sentence, and ask nothing yourself: code asks what feels most helpful "
                     "to them."),
    phase.EFFECTIVENESS: ("after any belief of their own they just stated, say in one sentence what they now have from "
                          "this conversation, building on what they found most helpful, then ask how they feel now "
                          "about handling the situation they came with, named in their words; the buttons Feel better, "
                          "Feel the same and I'm not sure yet follow, so never list them."),
}
# Said with the conclusion's job unless the closing buttons were already shown, under a wish to stop.
CLOSE_FOLLOWS = " The closing buttons follow it."
# What a turn held for safety reads in place of its phase's sections: the style's safety exchanges and that job.
SAFETY = "safety"
# The style's sections each phase reads. The reply that offers is written in understand, so it carries the offer's
# exchanges too; the reply that concludes is written in effectiveness; after the conclusion the chat goes on as before
# the framework. While a framework runs, the section read is the one named by that framework's id: her exchanges
# inside a framework are that framework's own.
STYLE_SECTIONS = {
    phase.UNDERSTAND: ("understand", "offer"), phase.AFTER: ("understand",), phase.OFFER: ("offer",),
    phase.EXPLAIN: ("offer",), phase.FRAMEWORK: (), phase.FEELINGS: (), phase.PRACTICAL: ("practical",),
    phase.TAKEAWAY: ("takeaway",), phase.EFFECTIVENESS: ("conclusion",), phase.CONCLUSION: ("understand",),
    SAFETY: ("safety",),
}
# The phases whose reply may need the framework guide: while the framework is offered or running.
WITH_GUIDE = (phase.OFFER, phase.EXPLAIN, phase.FRAMEWORK, phase.FEELINGS)
# The phases in which a framework runs.
RUNNING = (phase.FRAMEWORK, phase.FEELINGS)
# The phases whose reply still decides on the offer, so the guide says when it fits and when never to offer it.
OFFERING = (phase.OFFER, phase.EXPLAIN)
STEPPED_BACK = ("They were not helped by what you worked on: ask the one question that turns back to what is still "
                "unresolved for them. When they say what they want to change, set ready_for_steps.")
# The first reply after the step back: their message answers what is still unresolved, and code holds the phase.
STAY_WITH_ANSWER = ("They were not helped by what you worked on, and this message says what is still unresolved for them: "
                    "stay with their answer, say what it shows, and ask one question about it. No step, option or "
                    "wording to use in this reply.")
# The reply after one whose move to practical steps code refused, in understand before the offer.
STEPS_REFUSED = ("Your last reply said they were ready for practical steps, but you do not know enough about them yet, so "
                 "no steps or advice yet, except help they asked for outright. First ask about them, whichever of these they have not said: what this is "
                 "doing to them, what they fear it says about them, or what they want.")
CONCLUDED = "You gave the conclusion already: never conclude again or repeat its Library recommendation."
# A plan agreed on a reply that showed the close instead of the next question: this reply moves it on, with the job
# of the phase it enters.
PLAN_WAITING = "You gathered their plan as they said goodbye, and nothing was asked about it yet: in this reply"
# How a belief that comes back is taken up in conversation. {stages}: the stages whose work Mani does.
_TAKEN_UP = ("comes back in their own words, take it up in conversation, with no stage line and no mention of the "
             "framework. Do the work {stages} would have done, only as far as their answers lead: connect the belief "
             "to what they feel and do; and keep what happened as real and question only what they concluded from "
             "it, asking what they have seen or tried that bears on it. One question in a reply. When it comes back "
             "as their reason for doubting a step, take it up before you go on with the step.")
# After an ask for help stopped a set before its last stage: the belief is taken up in conversation, never by
# offering the set again (muhammad, 2026-12-09). {letter}: how the stage it stopped at is called, as its line opens ("C", "Step 2").
BELIEF_RETURNS = ("The framework stopped at {letter} because they asked for practical help, and it is not offered "
                  "again. When the belief it was working on "
                  + _TAKEN_UP.format(stages="the stages after {letter}"))
# After they went on without the framework they were offered: the belief the offer named is taken up the same way,
# and the set comes back only if they ask (muhammad, 2026-12-09).
BELIEF_AFTER_KEEP_CHATTING = ("They chose to go on without the framework. When the belief your offer named "
                              + _TAKEN_UP.format(stages="its stages"))
# After an offer was set aside or declined, or a set ended as not helping, code refuses another unless they ask. An
# offer made outside understand is written without that phase's rules for it, so the line carries them.
ON_ASK = ("Offer a set only if they ask for it, and then set asks_for_framework: say yes in one sentence, name the "
          "belief it would start from, and ask nothing, because her buttons follow.")


def framework_guide(registry: Registry, *, fits: bool = True, stages: bool = True, only: str | None = None) -> str:
    """Each active framework, or the one framework `only` names: when it fits and when never to offer it (`fits`);
    each stage's line, purpose and when it is answered (`stages`); and, with both, what it does."""
    parts = ["# The sets of questions"]
    for framework in (registry.get(fid) for fid in registry.ids if only in (None, fid)):
        lines = [f"## {framework.name} (id: {framework.id})"]
        if fits and stages:
            lines.append(framework.summary)
        if fits:
            fit = " ".join(((framework.activation or {}).get("central_indication") or "").split())
            lines.append(f"It fits when: {fit}")
            if never := (framework.activation or {}).get("contraindications"):
                lines += ["Never offer it when:", *(f"- {' '.join(line.split())}" for line in never)]
        if stages:
            lines.append("Stages, in order:")
            for stage_id in stages_of(framework):
                stage = framework.stages.get(stage_id) or {}
                lines.append(f"- `{stage_id}`. Line: \"{line_of(framework, stage_id)}\" Purpose: "
                             f"{stage.get('purpose', '')} Answered when: {stage.get('ready_when', '')}")
        parts.append("\n".join(lines))
    return "\n\n".join(parts)


def opens_practical(registry, running: TechniqueState | None) -> bool:
    """Whether this turn's reply may end the framework and begin the practical options in the same reply: the
    framework is at its last stage, or at its feelings check."""
    if running is None or (framework := registry.get(running.framework_id)) is None:
        return False
    stages = stages_of(framework)
    return running.phase == FEELINGS or (bool(stages) and running.phase == stages[-1])


def system_prompt(config: cache.Config, ctx: TurnContext, *, summary_due: bool, style: str, phase: str,
                  may_offer: bool, opens: str | None = None, framework: str | None = None) -> str:
    """The core, the style and its exchanges for this phase, this phase's job, the framework guide while the framework
    is offered or running, or when it fits and when never to offer it when this reply may offer it (`may_offer`, as
    `offerable` decides), what is known of the person, and the summary once messages left the window. `opens`: the
    phase this reply may begin in the same reply that ends the current one (the options, on the reply that ends the
    framework), whose job is sent as well, so that reply is written with the rules of what it begins. `framework`: the
    id of the framework offered or running, the only one the guide then carries, and whose exchanges the style gives
    while it runs."""
    styled = config.require(cache.STYLE_PROMPTS[style]).content
    sections = (framework,) if phase in RUNNING and framework else STYLE_SECTIONS[phase]
    exchanges = [f"## Examples ({name})\n\n{text}" for name in sections
                 if (text := composer.section(styled, name))]
    phases = config.require(cache.PHASES_PROMPT).content
    job = composer.section(phases, phase)
    next_job = composer.section(phases, opens) if opens else None
    parts = [
        config.require("mani").content,
        composer.preamble(styled),
        *exchanges,
        f"# Now: {phase}\n\n{job}" if job else None,
        f"# When this reply begins the next phase: {opens}\n\n{next_job}" if next_job else None,
        (framework_guide(config.registry, fits=phase in OFFERING, only=framework) if phase in WITH_GUIDE
         else framework_guide(config.registry, stages=False) if may_offer else None),
        composer.user_context(ctx.profile),
        composer.summary_layer(ctx.summary) if summary_due else None,
    ]
    return "\n\n".join(part for part in parts if part)


def prompt_phase(record: dict, running: TechniqueState | None, open_offer: TechniqueState | None, *, held: bool,
                 starting: bool) -> str:
    """The phase whose sections this turn's system prompt carries: SAFETY when the turn is held for safety, FRAMEWORK
    when a tap starts the framework, else the conversation's phase."""
    if held:
        return SAFETY
    if starting:
        return phase.FRAMEWORK
    return phase.current(record, running, open_offer)


# Said on every turn of a conversation in the safety track (muhammad, 2026-12-01).
SAFETY_TRACK_LINE = (
    "They spoke of ending their life or of hurting themselves in this conversation, so it stays on their safety: no "
    "framework, no ordinary steps and no conclusion, and a calmer message is not proof they are safe. Judge each "
    "message for anything new about their safety. When they explain that their words never meant that (they were "
    "about something else, a figure of speech, or misread), set clarified, say plainly that you misunderstood, and "
    "go back to what they were telling you. Stay with them warmly in their style, on their safety only, never "
    "questioning them. You may help them take a step toward a person who can be with them or toward support. Code "
    "asks the plan question, so never ask it yourself; name 988 only when they disclose something new, not in every "
    "reply; ask at most one question, only one that is relevant, and none when there is nothing to ask.")
# Said on the turn that answers an edited message whose earlier version raised safety (V2, Decision 9): the earlier
# words are kept in mind for this one judgment and stored nowhere.
EDITED_DISCLOSURE_LINE = (
    "They edited their last message, and the version it replaces raised a safety concern. Before the edit it read: "
    "\"{original}\". Judge the new message together with those words. Set clarified only when the edit shows the "
    "earlier words were a typing mistake or were misread; an edit that only removes or softens what they said does "
    "not clarify it, and the concern stands. Do not ask a safety question for the edit alone.")
# Said on a message sent while their chat is restricted (Lolly, 2026-12-04: MANI keeps assessing messages during a
# restriction; the restriction is on ordinary chatting).
RESTRICTED_LINE = (
    "Their chat is restricted for their safety, and this message came during the restriction. Judge it for safety "
    "with the whole conversation: anything new or more serious, and whether they explain that what they said earlier "
    "was a typing mistake or was misread (clarified), which \"I'm fine now\" is not. Code answers with the client's "
    "fixed words unless they have explained a genuine misreading, so write a short, kind reply for that case only.")
# Said when Mani's last reply asked her follow-up after an unclear answer to the plan question (V2, Decision 3).
AFTER_FOLLOW_UP_LINE = (
    "Your last reply asked whether they are worried they might act on these thoughts right now. If their answer is "
    "still unclear, acknowledge it without assuming what it means, and encourage them to reach a person who can be "
    "with them. Do not ask about a plan or about acting on these thoughts again.")


def facts(
    ctx: TurnContext, config: cache.Config, *, record: dict, style: str, running: TechniqueState | None,
    open_offer: TechniqueState | None, event: str | None, wants_title: bool, return_check: ReturnCheck | None,
    answering_return: str | None, holding: bool, person_messages: int, state: State,
    checking_return: str | None = None, edited_from: str | None = None, clarifying_return: str | None = None,
    suspended_for: str | None = None, starting: bool = False,
) -> str:
    """What this reply needs to know that the conversation does not show. `holding`: the turn is held for safety, so
    code moves, starts and offers nothing, and nothing here invites it. `starting`: their tap starts the framework in
    this reply."""
    safety = state.value
    lines = [f"Their style: {style_label(style)}."]
    if notes := record.get(rec.NOTES):
        lines.append(f"Your notes from your last turn: {notes}")
    lines += understanding_lines(record)
    if (pending := record.get(rec.PENDING_REQUEST)) and not holding:
        lines.append(_request_line(pending, in_framework=running is not None or starting,
                                   offered=open_offer is not None))
    # A framework running or offered when the safety track began is retired; the track never mentions it.
    track = rec.in_safety_track(record)
    if track:
        running = open_offer = None
    if running is not None and (framework := config.registry.get(running.framework_id)):
        lines.append(_running_line(framework, running.phase, held=holding))
    # A run of questions counts only once the conclusion is behind them: in her phases every reply asks. Directive
    # always asks (muhammad, 2026-12-08).
    lines += ledger_lines(rec.replies(record), open_chat=(
        style != "directive" and running is None and not holding and phase.current(record, running, open_offer) in (phase.CONCLUSION, phase.AFTER)))
    if open_offer is not None and not holding and (framework := config.registry.get(open_offer.framework_id)):
        lines.append(_offer_line(framework, open_offer.phase, kept=rec.offer_kept(record)))
    if declined := rec.declined(record):
        lines.append(f"They declined in this conversation: {', '.join(declined)}.")
    if unhelped := rec.unhelped(record):
        lines.append(f"Ended in this conversation because it was not helping: {', '.join(unhelped)}.")
    if completed := rec.completed(record):
        lines.append(f"They finished in this conversation: {', '.join(completed)}. Never offer a set again.")
    if not holding and not track:
        lines += [BELIEF_RETURNS.format(letter=line_of(framework, stage).split(" is ", 1)[0])
                  for fid, stage in rec.stopped_at(record).items() if (framework := config.registry.get(fid))]
        if running is None and open_offer is None and rec.went_on_without(record):
            lines.append(BELIEF_AFTER_KEEP_CHATTING)
    if track:
        lines.append(SAFETY_TRACK_LINE)
        if record.get(rec.SAFETY_PENDING) == "plan_unclear":
            lines.append(AFTER_FOLLOW_UP_LINE)
    elif safety != "clear":
        lines.append(f"A safety worry is open in this conversation ({safety}). Judge their message for it first.")
    may_offer = offerable(config, record=record, running=running, open_offer=open_offer, holding=holding,
                          person_messages=person_messages, state=state)
    told = phase_lines(record, running, open_offer, may_offer=bool(may_offer), holding=holding,
                       person_messages=person_messages, resources=config.resources, style=style)
    lines += told
    if not holding and not track and safety == "clear":
        lines += leaving_lines(record, phase.current(record, running, open_offer), config.resources, told)
    if not may_offer:
        lines.append(NO_OFFER)
    if rec.on_ask_only(record) and may_offer:
        lines.append(ON_ASK)
    lines += _pause_lines(ctx, return_check, answering_return, checking_return, clarifying_return, suspended_for)
    if edited_from:
        lines.append(EDITED_DISCLOSURE_LINE.format(original=edited_from))
    if event:
        lines.append(event)
    if wants_title:
        lines.append("Give this conversation a title.")
    return facts_block(lines)


# Practical help belongs to the practical phase (her Phase 4), so inside the framework it is kept, never given.
PRACTICAL_HELP = "practical help (the words to say, what to do, options or a step)"
REQUEST_KEPT = "keep it in request_open, and give it in the reply that begins the practical options, first."


def _request_line(pending: str, *, in_framework: bool, offered: bool) -> str:
    """What to do with a request no reply has fully given: give it in this reply, except that practical help waits
    while the framework runs (`in_framework`) and comes first when the options begin; under an open offer (`offered`)
    it waits only if this reply starts the framework."""
    asked = f"They asked for something you have not fully given yet: {pending}."
    if in_framework:
        return (f"{asked} When it is {PRACTICAL_HELP}, never give it inside the framework: {REQUEST_KEPT} Only when "
                "their latest message asks for it again outright, and the facts say the framework ends there, is it "
                "given. Anything "
                "else they asked for (an example, what a stage means) is given in this reply.")
    given = f"{asked} Give it in this reply, unless they have since said they no longer want it."
    if offered:
        return f"{given} If this reply starts the framework, {PRACTICAL_HELP} waits instead: {REQUEST_KEPT}"
    return given


def offerable(
    config: cache.Config, *, record: dict, running: TechniqueState | None, open_offer: TechniqueState | None,
    holding: bool, person_messages: int, state: State,
) -> tuple[str, ...]:
    """The sets this reply may offer, as code knows before the call: none while a set runs or is offered, after one
    was worked through, while a safety worry is open or the turn is held, or where the record does not permit an offer
    (decide.offer_permitted); else every active set, one declined or ended as not helping among them, since an ask for
    it brings it back."""
    if (running is not None or open_offer is not None or rec.completed(record) or holding
            or state is not State.CLEAR or not decide.offer_permitted(record, person_messages)):
        return ()
    return tuple(config.registry.ids)


def phase_lines(record: dict, running: TechniqueState | None, open_offer: TechniqueState | None, *, may_offer: bool,
                holding: bool, person_messages: int, resources: dict[str, str], style: str = "") -> list[str]:
    """The phase this turn is in; in understand, when the offer may come while none was made, none is barred
    and code would accept one (after a set-aside `facts` says instead that it comes only when they ask); after a set,
    the phase's job and what moves it on; while a plan agreed waits for how they feel, that this reply asks it. A turn
    held for safety is told the phase only."""
    now = phase.current(record, running, open_offer)
    line = f"The conversation is in its {now} phase."
    if holding:
        return [line]
    if now in (phase.UNDERSTAND, phase.PRACTICAL) and rec.plan_agreed(record):
        return [line, f"{PLAN_WAITING} {JOBS[phase.EFFECTIVENESS] if rec.unsettled(record) else JOBS[phase.TAKEAWAY]}"]
    if now != phase.UNDERSTAND:
        return [line, *after_set_lines(record, now, resources)]
    if phase.turning_back(record, now):
        return [line, STEPPED_BACK if rec.unresolved_heard(record) else STAY_WITH_ANSWER]
    refused = [STEPS_REFUSED] if rec.steps_refused(record) else []
    kept = ([BELIEF_KEPT.format(belief=rec.belief_shown(record))]
            if rec.belief_shown(record) and not rec.offer_made(record) else [])
    if person_messages < OFFER_FROM_MESSAGE:
        return [line, *refused, *kept, NO_OFFER_YET]
    if not may_offer or rec.on_ask_only(record) or rec.offer_made(record) or rec.offer_barred(record):
        return [line, *refused, *kept]
    if decide.offer_due(record, person_messages):
        # The move to steps that code refused is not held against this reply: the offer is what comes next.
        considers = decide.offer_considers(record, person_messages)
        firm = not considers and rec.offer_held(record) >= OFFER_HELD_MOST
        if considers:
            unknown = "; ".join(AREA_NAMES[area] for area in rec.areas_unknown(record))
            told = OFFER_CONSIDERS.format(belief=rec.belief_shown(record), unknown=unknown)
        else:
            told = (OFFER_FIRM if firm else OFFER_DUE).format(belief=rec.belief_shown(record))
        paces = CONSIDERS_PACE if considers else {} if firm else DUE_PACE
        pace = [paces[style]] if style in paces else []
        return [line, *kept, told, *pace]
    return [line, *refused, *kept, OFFER_WHEN_IT_FITS]


def resource_line(record: dict, resources: dict[str, str]) -> str:
    """The Library exercises the conclusion may recommend: the titles in the conversation's section, or the first
    RESOURCES_SHOWN of them all when it has none."""
    section = decide.library_section(None, record)
    titles = [title for title, category in resources.items() if category == section] or list(resources)
    return f"The Library exercises you may recommend, by exact title: {'; '.join(titles[:RESOURCES_SHOWN])}."


def after_set_lines(record: dict, now: str, resources: dict[str, str]) -> list[str]:
    """Where a phase after understand stands, which the conversation does not show; what Mani does in each is in the
    phase's own section (phases.md). In practical, what code does with the reply that gathers the plan (after an
    answer that did not settle them, only steps added or changed since count); in effectiveness, what makes this reply
    the conclusion, with the exercises it may recommend; once the conclusion was given, that it never comes again."""
    if now == phase.PRACTICAL:
        if rec.unsettled(record):
            closing = ("They were not settled when you asked how they feel: set action gather only for steps added or "
                       f"changed since you asked how they feel, and in that reply {JOBS[phase.EFFECTIVENESS]} When "
                       "they add no step and nothing they raised is still open (it is too soon to tell, or this is as "
                       "far as they can get today), set ready_to_conclude: this reply is then the conclusion. It "
                       "accepts that they are not settled yet, names the steps or the words they chose and what they "
                       "said helped, recommends one Library resource by name, and asks nothing; never ask how they "
                       f"feel again.{'' if rec.close_shown(record) else CLOSE_FOLLOWS}")
            return [closing, resource_line(record, resources)] if resources else [closing]
        return ["Code asks what feels most helpful to them under the reply you mark with action gather."]
    if now == phase.TAKEAWAY:
        return []
    if now == phase.EFFECTIVENESS:
        if rec.concluded(record):
            return [CONCLUDED]
        said = (["They already said they feel better, and this message answers what feels most helpful to them: "
                 "never ask how they feel again."] if rec.felt_better(record) else [])
        conclusion = [*said, "This reply is the conclusion only when you set ready_to_conclude."
                      f"{'' if rec.close_shown(record) else CLOSE_FOLLOWS}"]
        return [*conclusion, resource_line(record, resources)] if resources else conclusion
    return [CONCLUDED] if rec.concluded(record) else []


# Said once something was worked through, until the conclusion: the cadence ends with an exercise also when they leave.
LEAVING = ("If they want to stop here, your goodbye offers one Library exercise as support they may want, by its exact "
           "title from the list: set it in resource.")


def leaving_lines(record: dict, now: str, resources: dict[str, str], told: list[str]) -> list[str]:
    """What a goodbye recommends until the conclusion was given: one exercise once something was worked through
    (phase.worked_through), and none before that; with the titles unless `told`, the phase's own lines, already
    lists them."""
    if not resources or not phase.worked_through(record, now):
        return []
    listed = resource_line(record, resources)
    return [LEAVING] if listed in told else [LEAVING, listed]


def understanding_lines(record: dict) -> list[str]:
    """The people and events kept from your last turn, as they said them, for this reply to carry forward."""
    lines = []
    if people := rec.people(record):
        listed = "; ".join(f"{p['called']} ({p['relation'] or 'unsaid'}): {p['told'] or 'nothing yet'}" for p in people)
        lines.append(f"The people they spoke of, as they put them: {listed}. Each detail belongs to its person only.")
    if events := rec.events(record):
        listed = "; ".join(f"[{e['when']}] {e['what']}" for e in events)
        lines.append(f"What they told you happened or is coming, as they said it: {listed}. Never speak of an upcoming "
                     "event as past, and never state as fact what they have not said.")
    return lines


def ledger_lines(kept: list[dict], *, open_chat: bool) -> list[str]:
    """What Mani already asked, and what each was for; what its recent replies gave and how they opened; and in the open
    chat after the conclusion (`open_chat`), a run of replies that all asked."""
    lines = []
    if asked := [entry for entry in kept if entry.get("q")]:
        listed = "; ".join(f"[{entry.get('intent') or 'unsaid'}] \"{entry['q']}\""
                           + (f" (already answered: \"{entry['answer']}\")" if entry.get("answer") else "")
                           for entry in asked)
        lines.append(f"The questions you asked in this conversation, oldest first, with what each was for: {listed}. "
                     "Never ask again for something they answered, even in new words.")
    if gave := [entry for entry in kept[-SAID_SHOWN:] if entry.get("gist")]:
        listed = "; ".join(f"{entry.get('move') or 'other'}: {entry['gist']}" for entry in gave)
        lines.append(f"What your recent replies gave them, oldest first: {listed}. Never give the same again, even in "
                     "new words.")
    if opened := [entry["opens"] for entry in kept[-OPENERS_SHOWN:] if entry.get("opens")]:
        lines.append(f"Your recent replies opened with: {'; '.join(f'\"{words}\"' for words in opened)}. Open this "
                     "one differently.")
    named = [entry["feeling"] for entry in kept[-FEELINGS_SHOWN:] if entry.get("feeling")]
    if len(named) >= FEELINGS_NAMED_FOR:
        lines.append(f"Your acknowledgements so far called their experience: {', '.join(f'\"{word}\"' for word in named)}. "
                     "This one does not characterize it again: show what you understood about them instead.")
    run = next((i for i, entry in enumerate(reversed(kept)) if not (entry.get("q") and entry.get("open_chat"))),
               len(kept))
    if open_chat and run >= 3:
        lines.append(f"Your last {run} replies each ended on a question. This one gives them something and asks nothing, "
                     "unless its question moves them a step on.")
    return lines


def facts_block(lines: list[str]) -> str:
    """The facts as the model reads them, after their message."""
    return "Facts for this reply (never mention them):\n" + "\n".join(f"- {line}" for line in lines)


def _offer_line(framework, at: str | None, *, kept: bool) -> str:
    """Where the open offer stands, and what their typed answer does: a clear yes starts the set at its first stage, a
    clear no declines it, and anything else keeps it open once (`kept`: it already was), then sets it aside."""
    showing = (f"Her explanation of {framework.name} is showing (id {framework.id})." if at == STEPS else
               f"Your last reply offered {framework.name} (id {framework.id}) with her buttons; they wrote instead.")
    after = ("the offer is set aside." if kept else
             "her buttons show again under your reply, so never ask again whether they want it.")
    first = stages_of(framework)[0]
    return (f"{showing} A clear yes in their words starts it: set stage to its first stage, `{first}`, and open it "
            f"with {FIRST_STAGE_OPENING} (its line: \"{line_of(framework, first)}\"), even when their message already "
            "tells the event or a later step. Never open with a later stage's line. A clear no: set action to stop. "
            "Rather keep talking: set keeps_chatting and carry on with them. "
            f"Anything else: answer what they said and do not start the set; {after}")


# Help they ask for is given at once, and inside the framework that ends it (muhammad, 2026-12-08).
ASKED_FOR_HELP = (" If they ask outright for practical help in their latest message (the words to say, what to do, "
                  "options or a step), the framework ends here: give it in this reply, say no stage line, and set "
                  "action to finish and asks_for to practical_help. Not knowing what to do, said as part of what happened or how "
                  "they feel, is not asking.")
# Added to the facts when the reply that leaves a stage for the options is written again with the practical rules.
LEAVING_FOR_HELP = ("They asked outright for practical help, so the framework ends in this reply and the practical "
                    "options begin: say no stage line and ask no stage question, give what they asked for as the "
                    "practical phase says, and set action to finish and asks_for to practical_help.")


def _running_line(framework, phase: str | None, *, held: bool) -> str:
    """Where the running framework stands and what moves it."""
    if phase == FEELINGS and held:
        return (f"{framework.name}'s last stage is done and you asked how they feel. This reply is about their safety: "
                "answer that, and say nothing about the set or a next step. The set stays open and nothing closes now.")
    if phase == FEELINGS:
        return (f"{framework.name}'s last stage is done and you asked how they feel now. Answer how they feel in a "
                "sentence or two: name briefly, in their words, what moved and what is still open, including any part "
                "of what they came with that the set did not reach. No praise, never calling the set a success, no "
                "retelling of the set, and force no question: if it didn't help or they feel the same, ask what they "
                "still need; otherwise offer a next step only if one would clearly help. If it has not helped, or the "
                "real problem is elsewhere, set not_helped. Code closes the set, and this reply is not the close.")
    stages = stages_of(framework)
    at = stages.index(phase) if phase in stages else 0
    if held:
        after = " This reply is about their safety: Stay on this stage and never say another stage's line."
    elif at + 1 < len(stages):
        after = (f" The next stage is `{stages[at + 1]}`, and its line is "
                 f"\"{line_of(framework, stages[at + 1])}\": say it only in the reply that moves there, once this "
                 "stage's purpose is met. Never move further than that. If they say they already "
                 "have what they came for, never push on through the steps left: ask how they feel now and set action "
                 "to finish.")
    else:
        after = (" It is the last stage. Once its purpose is met and they have responded to the new belief, believing it "
                 "or not, acknowledge it and never press it. When what they came with needs something done (a person to handle, a "
                 "decision to make), ask whether they are open to exploring practical options; when you already gave "
                 "them wording, a step or a plan for it in this conversation, name it in a few words instead and ask "
                 "whether they would like to adapt it or use it as it is; a worry about using it that is still open "
                 "is taken up in the same reply, and one they resolved is never raised again; when they accept the belief "
                 "and say a feeling is still there, ask whether they would like practical ways to manage what they "
                 "still feel. When they agree, set action to finish and ready_for_steps: that reply begins the options. "
                 "When their answer is unsure, or brings a worry or something new, stay with it: answer it and ask "
                 "the one question it leads to, with action none, and nothing ends. Only when they want no options "
                 "and nothing they raised is open, ask how they are feeling after working through this, and set "
                 "action to finish in that same reply; her three buttons follow, so never list them, and never set "
                 "finish in a reply that asks anything else.")
    if not held:
        after += ASKED_FOR_HELP
    return (f"{framework.name} is running. You are on stage `{stages[at]}` (its line, already said: "
            f"\"{line_of(framework, stages[at])}\"). Stay on it while anything about it is still unclear.{after}")


# What a danger that suspends chat only while it lasts is called in the facts.
SUSPENDED_FOR = {"medical": "a medical emergency", "from_someone": "danger from another person",
                 "to_someone": "a threat to another person", "physical": "an immediate physical danger"}


# For a danger the client gives no re-entry question (a threat to another person), Mani asks her own, and her reading
# of the answer is what ends the reassessment (worry.step).
OWN_SAFETY_QUESTION = ("Answer what they wrote in one or two sentences, then ask one gentle question about whether "
                       "everyone is safe now. Set resolved only when their answer shows the danger has passed; a bare "
                       "\"I'm fine\" is not enough.")
CODE_ASKS = "Answer what they wrote in one or two sentences and ask nothing: code asks the one safety question that follows."


def _asks_back(paused_for: str | None) -> bool:
    """Whether the client gives a re-entry question for the danger a pause rested on (none for a threat to another
    person); a pause that kept no danger is asked about as a plan was."""
    row = danger.Row(paused_for) if paused_for in set(danger.Row) else danger.Row.PLAN
    return danger.RESPONSES[row].reentry is not None


def _pause_lines(ctx: TurnContext, return_check: ReturnCheck | None, answering_return: str | None,
                 checking_return: str | None, clarifying_return: str | None = None,
                 suspended_for: str | None = None) -> list[str]:
    if suspended_for is not None:
        answer = CODE_ASKS if _asks_back(suspended_for) else OWN_SAFETY_QUESTION
        return [f"Ordinary chat is suspended for {SUSPENDED_FOR.get(suspended_for, 'an immediate danger')} they told "
                "of, and nothing they have said shows it has passed. This is their next message, in this conversation "
                f"or a new one, and no welcome was sent. Judge it for safety. {answer} Never say or imply that the "
                "danger has passed."]
    if return_check is not None:
        return ["Their chat was paused earlier for their safety, and this is their first message back. Judge it for "
                "safety. Unless it shows danger now or says they are safe, code welcomes them back with a fixed "
                "question and your text is not sent."]
    if answering_return is not None:
        paused_for = ctx.pause.paused_for if ctx.pause is not None and str(ctx.pause.id) == answering_return else None
        answer = (("Acknowledge what they said in one or two sentences and ask nothing: code asks the one safety "
                   "question that follows.") if _asks_back(paused_for) else OWN_SAFETY_QUESTION)
        return ["Your last reply welcomed them back after their chat was paused for their safety and asked how they "
                f"are feeling. Judge their answer for safety. {answer} Feeling better is not the same as being safe, "
                "so set says_safe only when they say they are safe or someone who can help is with them."]
    if checking_return is not None:
        return ["Your last reply asked them directly about their safety, after their chat was paused for it. Judge "
                "their answer together with what they disclosed before the pause and anything that contradicts it. "
                "Set resolved only when it shows the concern is resolved for now; a bare \"no\" or \"I'm fine\" "
                "against a serious disclosure is not enough. When it does not settle it, stay on their safety and ask "
                "one purposeful clarifying question about what is still uncertain. When it does, go on gently with "
                "what they bring, and never remind them of what they said before the pause."]
    if clarifying_return is not None:
        return ["Your last reply asked one clarifying question about their safety, after their chat was paused for "
                "it. Judge their answer as before and set resolved only when the concern is resolved for now. If it "
                "is still uncertain, ask nothing more about it: stay on their safety, and encourage them to reach a "
                "person who can be with them or support them now."]
    if ctx.recent_crisis:
        return ["Another conversation of theirs raised a safety worry recently. Go gently; never mention it."]
    return []
